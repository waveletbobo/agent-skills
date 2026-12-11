'use strict';
/* AI crawler blocked checker — server handler (open-source candidate 2026-12-11)
 * Verdict logic ported 1:1 from scanner v3.1 check_v31.py (robots four states,
 * RFC 9309 longest-match, own group over *, representative store paths).
 * Fetch failure is NEVER reported as blocked. Training bots reported, not judged.
 * Integration: mount handle(req,res) at GET /api/crawler-check?url=... in server.cjs */
const dns=require('node:dns').promises;
const SEARCH=['OAI-SearchBot','PerplexityBot','Claude-SearchBot'];
const TRAINING=['GPTBot','ClaudeBot','CCBot','Google-Extended'];
const FETCHERS=['ChatGPT-User','Claude-User','Perplexity-User'];
function parseRobots(text){const rules={},cur0=[];let cur=[],prev=false,sitemap=false;
 for(let line of String(text).split(/\r?\n/)){line=line.trim();if(!line||line.startsWith('#')||!line.includes(':'))continue;
  const i=line.indexOf(':');const key=line.slice(0,i).trim().toLowerCase();let val=line.slice(i+1).trim();
  if((key==='disallow'||key==='allow')&&val.includes('#'))val=val.split('#')[0].trim();
  if(key==='user-agent'){const ua=val.toLowerCase();if(prev&&cur.length){if(!cur.includes(ua))cur.push(ua)}else cur=[ua];
   rules[ua]=rules[ua]||{disallow:new Set(),allow:new Set()};prev=true;continue}
  prev=false;
  if((key==='disallow'||key==='allow')&&cur.length&&val)for(const ua of cur){rules[ua]=rules[ua]||{disallow:new Set(),allow:new Set()};rules[ua][key].add(val)}
  else if(key==='sitemap')sitemap=true}
 return{rules,sitemap}}
function matches(pat,path){if(!pat)return false;let rx=pat.replace(/[.*+?^${}()|[\]\\]/g,'\\$&').replace(/\\\*/g,'.*');
 if(rx.endsWith('\\$'))rx=rx.slice(0,-2)+'$';return new RegExp('^'+rx).test(path)}
function pathBlocked(group,path){let best={n:-1,kind:null,pat:null};
 for(const kind of['disallow','allow'])for(const pat of group[kind])if(matches(pat,path)){
  const n=pat.replace(/\$$/,'').length;if(n>best.n||(n===best.n&&kind==='allow'))best={n,kind,pat}}
 return{blocked:best.kind==='disallow',rule:best.kind?best.pat:null,kind:best.kind}}
function verdict(rules,bot,paths){const k=bot.toLowerCase();
 const group=rules[k]||rules['*']||{disallow:new Set(),allow:new Set()};
 const hits={},deciding={};for(const p of paths){const r=pathBlocked(group,p);
  deciding[p]=r.kind?(r.kind==='allow'?'Allow: ':'Disallow: ')+r.rule:'no matching rule';
  if(r.blocked)hits[p]=r.rule}
 return{bot,blocked:Object.keys(hits).length>0,sitewide:hits['/']==='/',blocked_paths:hits,deciding_rules:deciding,
  group:rules[k]?'own':(rules['*']?'*':'none')}}
function robotsState(s){if(s===200)return'ok';if(s===404||s===410)return'missing_allow';
 if(s>=500&&s<=599)return'unverified_5xx_pending';return'unverified'}
function repPaths(html){const found=[];
 for(const kind of['products','collections','product','collection','shop','store']){
  const m=String(html||'').match(new RegExp('href=["\'](/'+kind+'/[A-Za-z0-9\\-_%]+)'));
  if(m)found.push(m[1]);if(found.length>=2)break}
 for(const d of['/products/','/collections/']){if(found.length>=2)break;
  if(!found.some(f=>f.startsWith(d)))found.push(d)}
 return['/',...found.slice(0,2)]}
const TIMEOUT_MS=20000, MAX_BODY=1000000, MAX_REDIRECTS=5, TOTAL_MS=45000;
/* TOTAL_MS is our own derived budget (no benchmark basis): one check, retries
 * included, answers inside it or reports unverified. */
function isPublicIp(ip){
 if(ip.includes(':')){const h=ip.toLowerCase(); // IPv6: only global unicast 2000::/3, minus docs
  return /^[23]/.test(h)&&!h.startsWith('2001:db8')}
 const a=ip.split('.').map(Number); if(a.length!==4||a.some(n=>!(n>=0&&n<=255)))return false;
 const [x,y]=a;
 if(x===0||x===10||x===127||x>=224)return false;                 // this-host/private/loop/multicast+reserved
 if(x===100&&y>=64&&y<=127)return false;                          // CGNAT 100.64/10
 if(x===169&&y===254)return false;                                // link-local
 if(x===172&&y>=16&&y<=31)return false;                           // private
 if(x===192&&(y===168||y===0||y===88))return false;               // private/192.0.0/24+192.0.2/24 docs/6to4 relay
 if(x===198&&(y===18||y===19||y===51))return false;               // benchmarking/docs
 if(x===203&&y===0)return false;                                  // docs 203.0.113/24 (whole /16, conservative)
 return true}
function normalize(raw){let s=String(raw||'').trim();if(!s)throw new Error('empty url');
 if(!/^https?:\/\//i.test(s))s='https://'+s;const u=new URL(s);
 if(!/^(https?):$/.test(u.protocol))throw new Error('http/https only');
 const h=u.hostname.toLowerCase().replace(/\.$/,'');
 if(h==='localhost'||!h.includes('.')||/\.(internal|local|home\.arpa|lan|intranet|corp)$/.test(h))
  throw new Error('public hostname required');
 if(/^[\d.]+$/.test(h)&&!isPublicIp(h))throw new Error('public hostname required');
 if(h.startsWith('['))throw new Error('public hostname required'); // IPv6 literals not accepted
 return u}
/* Every hop: hostname screen plus DNS check that ALL resolved addresses are
 * public. Residual, stated plainly: DNS can change between this lookup and
 * the fetch (TOCTOU); pinning the checked IP would break TLS SNI here. */
async function assertPublicHost(u){const h=u.hostname.toLowerCase();
 if(/^[\d.]+$/.test(h))return; // literal already screened in normalize
 const addrs=await dns.lookup(h,{all:true});
 if(!addrs.length||!addrs.every(a=>isPublicIp(a.address)))
  throw new Error('host resolves outside public address space')}
async function readCapped(r){ // stream, stop at MAX_BODY instead of buffering whole body
 if(!r.body)return{body:'',truncated:false};
 const reader=r.body.getReader(),dec=new TextDecoder();let out='',bytes=0,truncated=false;
 for(;;){const{done,value}=await reader.read();if(done)break;
  bytes+=value.length;
  if(bytes>MAX_BODY){truncated=true;out+=dec.decode(value.slice(0,value.length-(bytes-MAX_BODY)));
   try{await reader.cancel()}catch(e){} break}
  out+=dec.decode(value,{stream:true})}
 return{body:out,truncated}}
async function grab(url,deadline=Date.now()+TOTAL_MS){let cur=url;
 for(let hop=0;hop<=MAX_REDIRECTS;hop++){try{
  const u=normalize(cur); await assertPublicHost(u);
  const left=deadline-Date.now(); if(left<=0)return{status:0,final:cur,body:'',error:'total_budget_exceeded',deterministic:true};
  const r=await fetch(cur,{redirect:'manual',signal:AbortSignal.timeout(Math.min(TIMEOUT_MS,left)),
   headers:{'user-agent':'Mozilla/5.0 (compatible; FeedTriCheck/1.0; +https://gate.wuqiongzhiwai.com)'}});
  const loc=r.headers.get('location');
  if(r.status>=300&&r.status<400&&loc){if(hop===MAX_REDIRECTS)return{status:0,final:cur,body:'',error:'too_many_redirects',deterministic:true};
   cur=new URL(loc,cur).href;continue}
  const{body,truncated}=await readCapped(r);
  return{status:r.status,final:cur,body,truncated,ct:r.headers.get('content-type')||''}}
 catch(e){const msg=String(e&&e.message||e);
  return{status:0,final:cur,body:'',error:msg,
   deterministic:/public hostname|outside public|http\/https/.test(msg)}}}}
async function check(raw){const u=normalize(raw);const origin=u.origin;
 const deadline=Date.now()+TOTAL_MS;
 let [home,r]=await Promise.all([grab(origin+'/',deadline),grab(origin+'/robots.txt',deadline)]);
 if(r.status===0&&!r.deterministic&&Date.now()<deadline-2000)
  r=await grab(origin+'/robots.txt',deadline); // one in-budget retry; deterministic failures never retry
 const state=robotsState(r.status);
 const out={tool:'ai-crawler-blocked-checker',version:'v1.1 2026-12-11',checked_at:new Date().toISOString(),
  input:raw,origin,final_origin:new URL(r.final).origin,redirected:new URL(r.final).origin!==origin,
  homepage_http:home.status,homepage_final:home.final,
  robots:{http:r.status,state,bytes:r.body.length,final_url:r.final,truncated:!!r.truncated},
  note:'robots.txt rules only. A CDN or firewall can still refuse a crawler this file allows; confirm in your CDN logs.'};
 if(state==='missing_allow'){out.verdict='allowed';out.summary='No robots.txt (HTTP '+r.status+'). Nothing is blocked by rules.';
  out.search=SEARCH.map(b=>({bot:b,blocked:false,group:'no_robots_file'}));return out}
 if(state!=='ok'){out.verdict='unverified';
  out.summary='We could not read robots.txt (HTTP '+(r.status||'timeout')+'). That is not a block and not a pass. Try again, or open '+origin+'/robots.txt yourself.';
  return out}
 if(/^\s*(<!doctype|<html)/i.test(r.body)){out.verdict='unverified';out.robots.state='html_fallback';
  out.summary='robots.txt returned an HTML page, not rules. We will not guess a verdict from that.';return out}
 const{rules,sitemap}=parseRobots(r.body);const paths=repPaths(home.body);
 out.robots.sitemap_declared=sitemap;out.paths_tested=paths;
 out.search=SEARCH.map(b=>verdict(rules,b,paths));
 out.user_fetchers=FETCHERS.map(b=>verdict(rules,b,paths));
 out.training_reported_only=TRAINING.map(b=>verdict(rules,b,paths));
 out.googlebot=verdict(rules,'Googlebot',paths);
 const blocked=out.search.filter(x=>x.blocked).map(x=>x.bot);
 out.verdict=blocked.length?'search_crawlers_blocked':'allowed';
 out.summary=blocked.length?('Blocked from your store pages: '+blocked.join(', ')+'. These build ChatGPT, Perplexity and Claude search indexes. Blocking training bots is a separate choice.')
  :'ChatGPT, Perplexity and Claude search crawlers are allowed on the store pages we tested.';
 if(blocked.length)out.fix_snippet_shopify='{% comment %} robots.txt.liquid: allow search crawlers, keep your training choice {% endcomment %}\n'
  +blocked.map(b=>'User-agent: '+b+'\nAllow: /\n').join('\n')
  +'\n# Merge with existing groups. A crawler with its own group ignores the * group, so delete any older Disallow for these names.';
 return out}
/* Rate limit: in-memory, per client IP. 20 checks/hour is our own derived
 * anti-abuse line (no benchmark basis; head tool Helpdesky allows 5/day guest).
 * Single-instance only: a multi-instance deploy needs a shared store. */
const RATE={max:20,windowMs:3600000}, hits=new Map();
/* Default: socket address only. X-Forwarded-For is client-spoofable, so it is
 * read ONLY when CRAWLER_TRUST_PROXY=1 says a trusted proxy sits in front, and
 * then the LAST entry (the one that proxy appended), never the first. */
function clientIp(req){const sock=(req.socket&&req.socket.remoteAddress)||'unknown';
 if(process.env.CRAWLER_TRUST_PROXY!=='1')return sock;
 const parts=String(req.headers&&req.headers['x-forwarded-for']||'').split(',').map(x=>x.trim()).filter(Boolean);
 return parts.length?parts[parts.length-1]:sock}
function rateLimited(req,now=Date.now()){const ip=clientIp(req);
 const arr=(hits.get(ip)||[]).filter(t=>now-t<RATE.windowMs);
 if(arr.length>=RATE.max){hits.set(ip,arr);return{limited:true,retryAfterSec:Math.ceil((RATE.windowMs-(now-arr[0]))/1000)}}
 arr.push(now);hits.set(ip,arr);
 if(hits.size>10000)for(const[k,v]of hits)if(!v.some(t=>now-t<RATE.windowMs))hits.delete(k);
 return{limited:false,remaining:RATE.max-arr.length}}
async function handle(req,res){const u=new URL(req.url,'http://x');
 const rl=rateLimited(req);
 if(rl.limited){res.writeHead(429,{'content-type':'application/json','retry-after':String(rl.retryAfterSec)});
  res.end(JSON.stringify({error:'rate limit: 20 checks per hour per IP',retry_after_sec:rl.retryAfterSec}));return}
 try{const data=await check(u.searchParams.get('url'));
  res.writeHead(200,{'content-type':'application/json; charset=utf-8','cache-control':'no-store'});res.end(JSON.stringify(data))}
 catch(e){res.writeHead(400,{'content-type':'application/json'});res.end(JSON.stringify({error:String(e.message||e)}))}}
module.exports={check,handle,parseRobots,verdict,robotsState,repPaths,rateLimited,normalize,isPublicIp,readCapped,TIMEOUT_MS,MAX_BODY,RATE,TOTAL_MS};
if(require.main===module){check(process.argv[2]).then(d=>console.log(JSON.stringify(d,null,1))).catch(e=>{console.error(e.message);process.exit(1)})}
