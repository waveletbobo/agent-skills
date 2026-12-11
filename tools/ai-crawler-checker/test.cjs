'use strict';
// Offline tests: node test.cjs  (no network)
const {parseRobots,verdict,robotsState,repPaths,rateLimited,normalize,isPublicIp,readCapped,TIMEOUT_MS,MAX_BODY}=require('./crawler-check.cjs');
let n=0,fail=0;const t=(name,cond)=>{n++;if(!cond){fail++;console.log('FAIL',name)}else console.log('ok',name)};
// own group beats *
let r=parseRobots("User-agent: *\nDisallow: /products/\n\nUser-agent: OAI-SearchBot\nAllow: /\n").rules;
t("own group allow beats * block", verdict(r,"OAI-SearchBot",["/","/products/x"]).blocked===false);
t("* block caught for others", verdict(r,"PerplexityBot",["/","/products/x"]).blocked===true);
// homepage open, store locked (the case homepage-only checkers miss)
r=parseRobots("User-agent: OAI-SearchBot\nAllow: /$\nDisallow: /\n").rules;
const v=verdict(r,"OAI-SearchBot",["/","/products/","/collections/"]);
t("homepage open, store paths blocked", v.blocked && !v.blocked_paths["/"] && !!v.blocked_paths["/products/"]);
// longer allow wins
r=parseRobots("User-agent: *\nDisallow: /\nAllow: /products/\n").rules;
t("longer allow wins", verdict(r,"Claude-SearchBot",["/products/x"]).blocked===false);
// four states: failure is never a block
t("200 ok", robotsState(200)==="ok");
t("404 missing_allow", robotsState(404)==="missing_allow");
t("403 unverified", robotsState(403)==="unverified");
t("503 pending", robotsState(503)==="unverified_5xx_pending");
t("timeout(0) unverified", robotsState(0)==="unverified");
// timeout and rate limit
t("timeout 20s", TIMEOUT_MS===20000);
const req={headers:{},socket:{remoteAddress:'198.51.100.7'}};
let last; for(let i=0;i<20;i++) last=rateLimited(req,1000000+i);
t("20th check allowed", last.limited===false);
const over=rateLimited(req,1000100);
t("21st check limited with retry-after", over.limited===true && over.retryAfterSec>0);
// spoofed X-Forwarded-For must not change identity (no trusted proxy set)
let spoofLimited=0;
for(let i=0;i<40;i++){const q={headers:{'x-forwarded-for':'10.9.8.'+i},socket:{remoteAddress:'198.51.100.8'}};
 if(rateLimited(q,2000000+i).limited)spoofLimited++}
t("rotating spoofed XFF still limited (20 of 40)", spoofLimited===20);
t("window expiry frees IP", rateLimited(req,1000000+3600001).limited===false);
// SSRF hostname screen
const rejects=h=>{try{normalize(h);return false}catch(e){return true}};
t(".internal rejected", rejects("metadata.google.internal"));
t(".local rejected", rejects("svc.local"));
t("CGNAT literal rejected", rejects("100.64.1.1"));
t("benchmarking literal rejected", rejects("198.18.0.1"));
t("private literal rejected", rejects("192.168.1.1"));
t("public literal ok", isPublicIp("93.184.215.14")===true);
t("docs range not public", isPublicIp("203.0.113.9")===false);
// representative paths always 3, real link kept
t("single link filled to 3 paths", repPaths('<a href="/products/abc">x</a>').length===3);
t("no links uses standard paths", repPaths("").join(",")==="/,/products/,/collections/");
// deciding rule present when allowed too
r=parseRobots("User-agent: *\nDisallow: /cart\nAllow: /products/\n").rules;
const va=verdict(r,"OAI-SearchBot",["/","/products/x"]);
t("allowed verdict carries deciding rules", va.deciding_rules["/products/x"]==="Allow: /products/" && va.deciding_rules["/"]==="no matching rule");
// streaming cap: 2MB body stops at 1MB and flags truncated
(async()=>{const big=new Response("x".repeat(2000000));
 const capped=await readCapped(big);
 t("oversized body capped at MAX_BODY", capped.body.length===MAX_BODY && capped.truncated===true);
 const small=await readCapped(new Response("User-agent: *\nAllow: /\n"));
 t("small body untouched", small.truncated===false && small.body.includes("Allow"));
 console.log(fail? fail+"/"+n+" FAILED" : n+"/"+n+" PASS"); process.exit(fail?1:0)})();
