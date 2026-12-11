#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SEO + AEO Audit Skill Pack v2 — 中文 SEO/AEO/智能体购物体检
用法：
  python3 seo_aeo_audit.py <URL 或本地 HTML 文件> [--out-dir 输出目录] [--name 报告名]
输出：Markdown + HTML 报告 + JSON 结构化结果（评分、严重/警告/建议分级、每条问题附修复方法）
检查项：38 项 / 6 组（基础 SEO、内容结构、性能、结构化数据、AEO 可引用性、智能体购物）
仅用 Python 标准库，零依赖。
"""
import argparse
import html as html_lib
import json
import os
import re
import sys
import time
import urllib.request
import urllib.error
from html.parser import HTMLParser
from urllib.parse import urlparse


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self._in_title = False
        self.meta = {}
        self.og = {}
        self.canonical = ""
        self.lang = ""
        self.headings = []
        self._cur_heading = None
        self._heading_buf = []
        self.images = []
        self.links = []
        self.jsonld = []
        self._in_jsonld = False
        self._jsonld_buf = []
        self.text_chunks = []
        self._skip_depth = 0
        self.script_count = 0
        self.table_count = 0
        self.list_count = 0
        self.time_tags = 0
        self.has_form = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            name = a.get("name") or a.get("property") or ""
            content = a.get("content", "")
            if name.startswith("og:") or name.startswith("twitter:"):
                self.og[name] = content
            elif name:
                self.meta[name.lower()] = content
        elif tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href", "")
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._cur_heading = int(tag[1])
            self._heading_buf = []
        elif tag == "img":
            self.images.append((a.get("src", ""), a.get("alt")))
        elif tag == "a":
            if a.get("href"):
                self.links.append(a["href"])
        elif tag == "table":
            self.table_count += 1
        elif tag in ("ul", "ol"):
            self.list_count += 1
        elif tag == "time":
            self.time_tags += 1
        elif tag == "form":
            self.has_form = True
        elif tag == "script":
            self.script_count += 1
            if a.get("type") == "application/ld+json":
                self._in_jsonld = True
                self._jsonld_buf = []
            else:
                self._skip_depth += 1
        elif tag == "style":
            self._skip_depth += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6") and self._cur_heading:
            self.headings.append((self._cur_heading, "".join(self._heading_buf).strip()))
            self._cur_heading = None
        elif tag == "script":
            if self._in_jsonld:
                self.jsonld.append("".join(self._jsonld_buf))
                self._in_jsonld = False
            elif self._skip_depth > 0:
                self._skip_depth -= 1
        elif tag == "style" and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif self._in_jsonld:
            self._jsonld_buf.append(data)
        elif self._cur_heading:
            self._heading_buf.append(data)
        elif self._skip_depth == 0:
            t = data.strip()
            if t:
                self.text_chunks.append(t)


def fetch(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (SEO-AEO-Audit/2.0)"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        charset = r.headers.get_content_charset() or "utf-8"
        try:
            raw = r.read()
        except Exception as e:  # 分块传输中断时用已读到的部分
            raw = getattr(e, "partial", b"") or b""
        body = raw.decode(charset, errors="replace")
        return body, r.status, round((time.time() - t0) * 1000)


def fetch_optional(url, timeout=8):
    """抓 robots.txt/llms.txt，区分三种结果，绝不把取不到冒充不存在或放行。

    返回 (状态, 正文或原因)：
    - ("ok", 正文)：2xx 取到且不是 HTML 兜底页
    - ("missing", "HTTP 404")：只有 404/410 才算确证无此文件
    - ("unverified", 原因)：401/403/429/5xx/超时/连接错误/HTML 兜底页等，
      只证明这次取不到，相关检查记未测、不计分、不算通过也不算失败
    """
    try:
        body, status, _ = fetch(url, timeout=timeout)
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            return "missing", f"HTTP {e.code}"
        return "unverified", f"HTTP {e.code}"
    except (TimeoutError, ConnectionError) as e:
        return "unverified", f"超时/连接错误（{type(e).__name__}）"
    except urllib.error.URLError as e:
        reason = getattr(e, "reason", e)
        if isinstance(reason, TimeoutError):
            return "unverified", "超时"
        return "unverified", f"连接错误（{type(reason).__name__}）"
    except Exception as e:
        return "unverified", f"抓取错误（{type(e).__name__}）"
    if status in (404, 410):
        return "missing", f"HTTP {status}"
    if not 200 <= status < 300:
        return "unverified", f"HTTP {status}"
    if body.lstrip()[:1] == "<":  # SPA/错误兜底页不是 robots.txt/llms.txt，内容异常
        return "unverified", "返回的是 HTML 页面，不是文本文件"
    return "ok", body


def parse_robots(text):
    """按 robots.txt 组语义解析，返回 {小写爬虫名或 '*': [(allow|disallow, 路径), ...]}。

    规则：连续多条 User-agent 属同一组；'#' 后是注释；字段名与爬虫名不分大小写；
    同一爬虫出现多组时合并；Sitemap 等非组记录忽略；畸形行（无冒号、组外规则、
    空路径的 Disallow/Allow）忽略，不猜结论。
    """
    groups = {}
    agents = []       # 当前组爬虫名（小写）
    group_has_rules = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        field, value = line.split(":", 1)
        field, value = field.strip().lower(), value.strip()
        if field == "user-agent":
            if group_has_rules:      # 规则之后再出现 User-agent = 新的一组
                agents, group_has_rules = [], False
            if value:
                agents.append(value.lower())
                groups.setdefault(value.lower(), [])
        elif field in ("allow", "disallow"):
            if not agents:
                continue             # 组外规则无归属，忽略
            group_has_rules = True
            if not value:
                continue             # 空 Disallow = 无限制；空 Allow 无意义
            for a in agents:
                groups[a].append((field, value))
        elif field in ("crawl-delay", "request-rate", "visit-time"):
            if agents:
                group_has_rules = True
        # sitemap / host / 未知字段：不属任何组，不影响分组
    return groups


def _robots_pattern_matches(pattern, path):
    """robots 路径模式匹配：'*' 通配、结尾 '$' 锚定，其余按前缀。"""
    anchored = pattern.endswith("$")
    if anchored:
        pattern = pattern[:-1]
    regex = ".*".join(re.escape(part) for part in pattern.split("*"))
    return re.match(regex + ("\\Z" if anchored else ""), path) is not None


def _robots_normalize(pattern):
    return pattern if pattern.startswith(("/", "*")) else "/" + pattern


def _robots_specificity(pattern):
    """特异性按模式长度算（RFC 9309 最长匹配口径），结尾 '$' 锚不计长。"""
    return len(pattern[:-1] if pattern.endswith("$") else pattern)


def _robots_full_coverage(pattern):
    """模式是否覆盖全站每一个路径：'/'、'/*'、'*'、'/*$' 这类。

    '$' 锚定且无通配的（如 '/$' 只指首页本身）、子路径（如 '/blog/'）、
    带具体片段的（如 '/*.php'）都不算全覆盖——它们最多是例外。
    """
    anchored = pattern.endswith("$")
    core = pattern[:-1] if anchored else pattern
    if anchored and "*" not in core:
        return False
    if core == "/":
        return True
    if core and set(core) == {"*"}:
        return True
    return core.startswith("/") and len(core) > 1 and set(core[1:]) == {"*"}


def _robots_winner(rules, path):
    """某路径的胜出规则：匹配里取特异性最高的，等长时 Allow 胜。"""
    best = None  # (特异性, allow 优先, 字段, 模式)
    for field, pat in rules:
        if _robots_pattern_matches(pat, path):
            cand = (_robots_specificity(pat), 1 if field == "allow" else 0, field, pat)
            if best is None or cand[:2] > best[:2]:
                best = cand
    return best


def _allow_exception_effective(rules, pattern):
    """这条非全覆盖 Allow 是否真放行了至少一条路径。

    拿模式的几条代表路径（通配处换不同填充）逐条算胜出规则，
    任一条 Allow 胜才算真例外；被更长 Disallow 全压住的 Allow 不进例外清单，
    免得报告把没生效的放行写成已放行。
    """
    core = pattern[:-1] if pattern.endswith("$") else pattern
    for fill in ("x", "y9", "", "zz"):
        path = core.replace("*", fill)
        if not path.startswith("/"):
            path = "/" + path
        winner = _robots_winner(rules, path)
        if winner is not None and winner[2] == "allow":
            return True
    return False


def crawler_block_status(groups, crawler):
    """该爬虫的全站屏蔽状态，返回 (是否全站屏蔽, 真生效的 Allow 例外清单)。

    具体组优先于 '*' 通配组；无具体组时通配组生效，所以只有
    'User-agent: * / Disallow: /' 时每个 AI 爬虫都算被屏蔽。

    全覆盖语义（不是只看根路径谁胜）：组里存在覆盖全站的 Disallow
    （'/'、'/*'、'*'、'/*$' 类），且没有同等全覆盖、特异性不低于它的
    Allow（等长 Allow 胜，RFC 9309 口径），就算全站屏蔽。'$' 锚定与
    子路径 Allow（如 'Allow: /$' 只放行首页、'Allow: /blog/'）不算
    全覆盖，救不回全站，只进例外清单如实写进报告。反过来只有子路径
    或仅首页屏蔽（如 'Disallow: /private/'、'Disallow: /$'）不算全站；
    'Disallow: /' + 'Allow: /'、'Disallow: /' + 'Allow: /*' 明确放行不误判；
    'Disallow: /*' + 'Allow: /' 里 Allow 特异性更低，按最长匹配仍是屏蔽。
    """
    raw = groups.get(crawler.lower())
    if raw is None:
        raw = groups.get("*", [])
    rules = [(field, _robots_normalize(pat)) for field, pat in raw]
    full_disallow = [_robots_specificity(p) for f, p in rules
                     if f == "disallow" and _robots_full_coverage(p)]
    if not full_disallow:
        return False, []
    full_allow = [_robots_specificity(p) for f, p in rules
                  if f == "allow" and _robots_full_coverage(p)]
    if full_allow and max(full_allow) >= max(full_disallow):
        return False, []
    exceptions = []
    for field, pat in rules:
        if (field == "allow" and not _robots_full_coverage(pat)
                and pat not in exceptions and _allow_exception_effective(rules, pat)):
            exceptions.append(pat)
    return True, exceptions


def crawler_fully_blocked(groups, crawler):
    return crawler_block_status(groups, crawler)[0]


def _blocked_note(blocked):
    """blocked = [(爬虫名, 例外清单), ...]。有例外就写清例外，不说过头。"""
    names = ", ".join(c for c, _ in blocked)
    tail = "（具体组优先于通配组；无具体组时通配组生效）"
    if not any(exc for _, exc in blocked):
        return f"被全站屏蔽：{names}{tail}"
    distinct = {tuple(exc) for _, exc in blocked}
    if len(distinct) == 1:
        exc = blocked[0][1]
        return (f"全站 Disallow：{names}；Allow 例外：{', '.join(exc)}，"
                f"例外之外的路径都被屏蔽{tail}")
    detail = "；".join(f"{c} 例外：{', '.join(exc) or '无'}" for c, exc in blocked)
    return f"全站 Disallow：{names}；{detail}；例外之外的路径都被屏蔽{tail}"


AI_CRAWLERS = ["GPTBot", "ClaudeBot", "Claude-Web", "PerplexityBot", "Google-Extended",
               "CCBot", "Bytespider", "Amazonbot", "Applebot-Extended", "Meta-ExternalAgent"]

SEVERITY = {4: "严重", 3: "警告", 2: "警告", 1: "建议", 0: "建议"}


def audit(target):
    is_url = target.startswith("http://") or target.startswith("https://")
    resp_ms = None
    if is_url:
        html_text, status, resp_ms = fetch(target)
        base = "{0.scheme}://{0.netloc}".format(urlparse(target))
        robots_state, robots = fetch_optional(base + "/robots.txt")
        llms_state, llms = fetch_optional(base + "/llms.txt")
    else:
        with open(target, encoding="utf-8") as f:
            html_text = f.read()
        status, robots, llms = None, None, None
        robots_state = llms_state = None

    p = PageParser()
    p.feed(html_text)
    text = " ".join(p.text_chunks)
    word_count = len(re.findall(r"[一-鿿]|[A-Za-z0-9]+", text))
    low = text.lower()
    links_low = " ".join(p.links).lower()

    schemas = []
    product_price = False
    aggregate_rating = False
    for block in p.jsonld:
        try:
            data = json.loads(block)
            stack = [data]
            while stack:
                it = stack.pop()
                if isinstance(it, dict):
                    if "@type" in it:
                        schemas.append(str(it["@type"]))
                    if "aggregateRating" in it:
                        aggregate_rating = True
                    offers = it.get("offers")
                    if isinstance(offers, dict) and ("price" in offers or "priceSpecification" in offers):
                        product_price = True
                    stack.extend(it.values())
                elif isinstance(it, list):
                    stack.extend(it)
        except Exception:
            pass

    checks = []

    def add(group, name, ok, note, weight, fix):
        checks.append({"group": group, "name": name, "ok": (None if ok is None else bool(ok)), "note": note,
                       "weight": weight, "severity": SEVERITY.get(weight, "建议"), "fix": fix})

    # ---------- 基础 SEO（8） ----------
    t = p.title.strip()
    add("基础 SEO", "标题存在", len(t) > 0, f"标题：{t[:60] or '（缺失）'}", 4,
        "在 <head> 加 <title>，写清页面主题+品牌词。")
    add("基础 SEO", "标题长度 10–60 字符", 10 <= len(t) <= 60, f"当前 {len(t)} 字符", 2,
        "标题控制在 10–60 字符，核心词放前半段。")
    desc = p.meta.get("description", "")
    add("基础 SEO", "Meta 描述存在", len(desc) > 0, f"{desc[:60] or '（缺失）'}", 4,
        "加 <meta name=\"description\">，一句话说清页面能解决什么问题。")
    add("基础 SEO", "Meta 描述长度 50–160 字符", 50 <= len(desc) <= 160, f"当前 {len(desc)} 字符", 2,
        "描述扩到 50–160 字符，含一个具体数字或结果承诺。")
    add("基础 SEO", "Canonical 链接", bool(p.canonical), p.canonical or "未设置，重复内容风险", 3,
        "加 <link rel=\"canonical\" href=\"本页绝对URL\">，避免参数页重复收录。")
    add("基础 SEO", "lang 语言声明", bool(p.lang), p.lang or "未声明", 2,
        "<html> 标签加 lang 属性（如 zh-CN / en）。")
    add("基础 SEO", "Meta robots 未误屏蔽", "noindex" not in p.meta.get("robots", "").lower(),
        p.meta.get("robots", "（未设置，默认可索引）"), 3,
        "确认 meta robots 没有 noindex；要收录的页面删掉 noindex。")
    add("基础 SEO", "viewport 移动端声明", "width=device-width" in p.meta.get("viewport", ""),
        p.meta.get("viewport", "未设置"), 2,
        "加 <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">。")

    # ---------- 内容结构（7） ----------
    h1s = [h for lv, h in p.headings if lv == 1]
    add("内容结构", "H1 恰好 1 个", len(h1s) == 1, f"当前 {len(h1s)} 个", 4,
        "全页只留 1 个 H1 写核心主题，其余标题降为 H2/H3。")
    add("内容结构", "H2 数量 ≥2", len([1 for lv, _ in p.headings if lv == 2]) >= 2,
        f"当前 {len([1 for lv, _ in p.headings if lv == 2])} 个", 2,
        "按小节拆 H2，让搜索与 AI 都能按段定位内容。")
    levels = [lv for lv, _ in p.headings]
    skip = any(levels[i + 1] - levels[i] > 1 for i in range(len(levels) - 1))
    add("内容结构", "标题层级无跳级", not skip, "存在 H1→H3 式跳级" if skip else "层级连续", 2,
        "标题按 H1→H2→H3 顺序，不跳级。")
    add("内容结构", "正文词数 ≥300", word_count >= 300, f"当前约 {word_count} 词/字", 3,
        "正文至少 300 词/字：补用途、步骤、常见问题三段。")
    imgs_no_alt = [s for s, alt in p.images if alt is None or alt.strip() == ""]
    add("内容结构", "图片 alt 覆盖率 ≥80%", (len(p.images) == 0) or (len(imgs_no_alt) / len(p.images) <= 0.2),
        f"{len(p.images)} 张图，{len(imgs_no_alt)} 张缺 alt", 2,
        "给每张图补 alt 描述（写清图里是什么，不要堆关键词）。")
    internal = [l for l in p.links if l.startswith("/") or (is_url and urlparse(l).netloc in ("", urlparse(target).netloc))]
    add("内容结构", "内链数量 ≥3", len(internal) >= 3, f"当前 {len(internal)} 条", 2,
        "正文里加至少 3 条站内相关页链接，锚文本写清去向。")
    add("内容结构", "含列表或表格（结构化表达）", (p.list_count + p.table_count) >= 1,
        f"列表 {p.list_count} 个、表格 {p.table_count} 个", 1,
        "把关键信息做成列表或表格，AI 摘录和用户扫读都受益。")

    # ---------- 性能（4） ----------
    add("性能", "响应时间 < 1500ms", None if resp_ms is None else resp_ms < 1500,
        "本地模式不判" if resp_ms is None else f"实测 {resp_ms} ms", 2,
        "开 CDN 缓存、压缩图片、减少首屏请求；目标首字节 <800ms。")
    add("性能", "页面体积 < 500KB", len(html_text.encode("utf-8")) < 500_000,
        f"当前 {len(html_text.encode('utf-8')) // 1024} KB（HTML 本体）", 1,
        "HTML 本体压到 500KB 内：删内联大段脚本、图片走外链压缩。")
    add("性能", "图片数量 ≤30", len(p.images) <= 30, f"当前 {len(p.images)} 张", 1,
        "单页图片控制在 30 张内，首屏外的图加 loading=\"lazy\"。")
    add("性能", "脚本数量 ≤20", p.script_count <= 20, f"当前 {p.script_count} 个 script 标签", 1,
        "合并/延迟加载非首屏脚本，删掉不用的第三方标签。")

    # ---------- 结构化数据（4） ----------
    add("结构化数据", "JSON-LD 存在", len(schemas) > 0, f"类型：{', '.join(schemas) or '无'}", 4,
        "加一段 JSON-LD（Product/Article/FAQPage 按页面类型选），把关键字段写全。")
    add("结构化数据", "含富结果类型（FAQ/HowTo/Product/Article）",
        any(s in ("FAQPage", "HowTo", "Product", "Article", "BlogPosting", "WebPage") for s in schemas),
        f"当前：{schemas or '无'}", 2,
        "商品页用 Product、教程页用 HowTo、问答页用 FAQPage。")
    add("结构化数据", "Open Graph 标题+描述齐全", bool(p.og.get("og:title")) and bool(p.og.get("og:description")),
        f"og:title={'有' if p.og.get('og:title') else '无'}，og:description={'有' if p.og.get('og:description') else '无'}", 2,
        "补 og:title 与 og:description，分享到社交/聊天时才有像样卡片。")
    add("结构化数据", "OG 图片存在", bool(p.og.get("og:image")), p.og.get("og:image", "无")[:60], 1,
        "补 og:image（1200×630），用产品实拍图不要用 logo。")

    # ---------- AEO 可引用性（8） ----------
    if is_url:
        if robots_state == "ok":
            add("AEO 可引用性", "robots.txt 可访问", True, "已获取", 2,
                "在站点根目录放 robots.txt，至少声明 Sitemap 地址。")
            groups = parse_robots(robots)
            blocked = [(c, exc) for c in AI_CRAWLERS
                       for is_blocked, exc in [crawler_block_status(groups, c)] if is_blocked]
            add("AEO 可引用性", "AI 爬虫未被全站屏蔽", len(blocked) == 0,
                _blocked_note(blocked) if blocked
                else "GPTBot/ClaudeBot 等没有生效的全站屏蔽（已按具体组优先于通配组、全覆盖 Allow 特异性判读）", 4,
                "robots.txt 里不要对 GPTBot/ClaudeBot/PerplexityBot 全站 Disallow，也别只留通配组 Disallow: /；只 Allow 首页（/$）或某个目录救不回内页，否则 AI 搜不到你。")
            mentioned = [c for c in AI_CRAWLERS if c.lower() in groups]
            add("AEO 可引用性", "robots.txt 显式声明 AI 爬虫策略", len(mentioned) > 0,
                f"已声明：{', '.join(mentioned) or '无'}", 2,
                "在 robots.txt 里显式写出对各 AI 爬虫的放行/限制，态度明确才好被引用。")
        elif robots_state == "missing":
            add("AEO 可引用性", "robots.txt 可访问", False, f"确证无此文件（{robots}）", 2,
                "在站点根目录放 robots.txt，至少声明 Sitemap 地址。")
            add("AEO 可引用性", "AI 爬虫未被全站屏蔽", True,
                f"无 robots.txt（{robots}），按协议默认放行", 4,
                "补 robots.txt 并显式放行 AI 爬虫，别靠默认。")
            add("AEO 可引用性", "robots.txt 显式声明 AI 爬虫策略", False, "无 robots.txt", 2,
                "在 robots.txt 里显式写出对各 AI 爬虫的放行/限制。")
        else:  # unverified：403/429/5xx/超时等只证明取不到，三项全记未测
            for _n, _w in [("robots.txt 可访问", 2), ("AI 爬虫未被全站屏蔽", 4),
                           ("robots.txt 显式声明 AI 爬虫策略", 2)]:
                add("AEO 可引用性", _n, None,
                    f"robots.txt 取不到（{robots}），未核实：不计分、不算通过也不算失败", _w,
                    "先确认 robots.txt 能被公开抓取（别对抓取工具返回 403/429），再重跑本项。")
        if llms_state == "ok":
            add("AEO 可引用性", "llms.txt 存在（AI 摘要入口）", len(llms.strip()) > 0,
                f"{len(llms)} 字符" if llms.strip() else "文件为空", 3,
                "根目录加 llms.txt：站点一句话介绍+核心页面链接清单，给 AI 当目录。")
        elif llms_state == "missing":
            add("AEO 可引用性", "llms.txt 存在（AI 摘要入口）", False,
                f"确证无此文件（{llms}）", 3,
                "根目录加 llms.txt：站点一句话介绍+核心页面链接清单，给 AI 当目录。")
        else:
            add("AEO 可引用性", "llms.txt 存在（AI 摘要入口）", None,
                f"llms.txt 取不到（{llms}），未核实：不计分、不算通过也不算失败", 3,
                "先确认 llms.txt 能被公开抓取，再重跑本项。")
    else:
        for _n,_w in [("robots.txt 可访问",2),("AI 爬虫未被全站屏蔽",4),
                      ("robots.txt 显式声明 AI 爬虫策略",2),("llms.txt 存在（AI 摘要入口）",3)]:
            add("AEO 可引用性", _n, None, "本地模式未测（不计分、不算通过）", _w,
                "对线上 URL 运行自动补查 robots.txt / llms.txt。")
    faq_like = len(re.findall(r"[？?]", text))
    add("AEO 可引用性", "含问答式表述（利于 AI 摘录）", faq_like >= 3, f"问句 {faq_like} 处", 1,
        "加「常见问题」小节，问题句+一句直答，AI 最爱摘这种。")
    numbers = len(re.findall(r"\d+(?:\.\d+)?\s*(?:%|元|美元|天|分钟|秒|倍|万|亿)?", text))
    add("AEO 可引用性", "含可引用具体数字", numbers >= 5, f"数字 {numbers} 处", 1,
        "把模糊表述换成具体数字（价格/时长/数量），数字才会被引用。")
    first_para = p.text_chunks[0] if p.text_chunks else ""
    add("AEO 可引用性", "首段直接给出结论/定义", len(first_para) >= 20, f"首段 {len(first_para)} 字符", 2,
        "首段先给结论再展开，别让 AI 和用户猜这页讲什么。")
    add("AEO 可引用性", "含发布/更新时间标记", p.time_tags >= 1 or bool(re.search(r"20\d\d[-/年]\d{1,2}[-/月]\d{1,2}", text)),
        f"time 标签 {p.time_tags} 个", 1,
        "页面标明发布/更新日期，读者和抓取工具都能判断内容新旧。")

    # ---------- 智能体购物五项+2（7） ----------
    checkout_link = any(k in links_low for k in ("checkout", "cart", "buy", "order", "结账", "购物车", "购买"))
    login_wall = any(k in low for k in ("登录后购买", "请先登录", "sign in to buy", "login to checkout", "必须登录"))
    add("智能体购物", "游客结账：有结账入口且无强制登录字样", checkout_link and not login_wall,
        f"结账入口={'有' if checkout_link else '未检出'}，强制登录字样={'有' if login_wall else '无'}", 4,
        "开放游客结账并把结账入口做成普通链接，强制注册会把买家和代购工具一起挡在付款前。")
    return_signal = any(k in (low + links_low) for k in ("退货", "退款", "return policy", "returns", "refund", "退换"))
    add("智能体购物", "退货政策可见", return_signal,
        "已检出退货/退款表述" if return_signal else "未检出退货政策表述", 4,
        "把退货期限和条件写在商品页显眼处，买家比价时先看得到退货条件才敢下单。")
    review_signal = aggregate_rating or any(k in low for k in ("评价", "reviews", "★", "stars", "评分"))
    add("智能体购物", "评价可见", review_signal,
        f"结构化评分={'有' if aggregate_rating else '无'}，评价字样={'有' if review_signal else '无'}", 3,
        "展示真实评价并写进 aggregateRating，页面和结构化数据两边都读得到评分。")
    add("智能体购物", "结构化数据含价格（Product offers）", product_price,
        "已检出 offers.price" if product_price else "JSON-LD 里没有机器可读价格", 3,
        "Product JSON-LD 里写 offers.price+priceCurrency，让智能体能核价。")
    price_text = bool(re.search(r"(¥|\$|€|£|USD|CNY)\s*\d|\d+\s*(元|美元|USD)", text))
    add("智能体购物", "页面有可核价格文本", price_text,
        "已检出价格文本" if price_text else "未检出价格文本", 3,
        "价格直接写在页面正文里，不要只放在图片或脚本渲染后才出现的位置。")
    add("智能体购物", "HTTPS（智能体信任）", None if not is_url else target.startswith("https://"),
        "本地模式不判" if not is_url else ("是" if target.startswith("https://") else "否"), 3,
        "全站 HTTPS，非 HTTPS 页面浏览器会标不安全，结账环节尤其不能留。")
    add("智能体购物", "HTTP 状态 200", None if status is None else status == 200, f"状态：{status}", 3,
        "保证页面返回 200，跳转链别超过 1 跳。")

    checked = [c for c in checks if c["ok"] is not None]
    untested = [c for c in checks if c["ok"] is None]
    total_w = sum(c["weight"] for c in checked) or 1
    got_w = sum(c["weight"] for c in checked if c["ok"])
    score = round(got_w / total_w * 100)
    passed = sum(1 for c in checked if c["ok"])
    fails = [c for c in checked if not c["ok"]]

    # ---------- Markdown 报告 ----------
    md = []
    md.append("# SEO/AEO/智能体购物体检报告")
    md.append("")
    md.append(f"- 目标：{target}")
    md.append(f"- 总分：**{score} / 100**（已测 {len(checked)}/{len(checks)} 项，通过 {passed}，未测 {len(untested)} 项不计分、不算通过）")
    md.append(f"- 未通过：严重 {sum(1 for c in fails if c['severity']=='严重')} 项 / "
              f"警告 {sum(1 for c in fails if c['severity']=='警告')} 项 / "
              f"建议 {sum(1 for c in fails if c['severity']=='建议')} 项")
    md.append("")
    groups = []
    for c in checks:
        if c["group"] not in groups:
            groups.append(c["group"])
    for g in groups:
        md.append(f"## {g}")
        md.append("")
        for c in [x for x in checks if x["group"] == g]:
            md.append(f"- {'⏭️未测' if c['ok'] is None else ('✅' if c['ok'] else '❌')} [{c['severity']}] {c['name']} — {c['note']}")
        md.append("")
    md.append("## 修复清单（按严重度排序，每条给改法）")
    md.append("")
    order = {"严重": 0, "警告": 1, "建议": 2}
    for c in sorted(fails, key=lambda x: (order[x["severity"]], -x["weight"])):
        md.append(f"- **[{c['severity']}] {c['name']}**：{c['note']}")
        md.append(f"  - 改法：{c['fix']}")
    if not fails:
        md.append("- 无未通过项。")
    md.append("")
    md.append("---")
    md.append("本报告由「SEO + AEO Audit Skill Pack v2」生成。分数只按已测项加权，未测项不计分、不算通过；"
              "智能体购物一组 7 项＝购物信号 5 项（游客结账、退货、评价、结构化价格、页面价格）+ HTTPS + HTTP 状态。")
    md_text = "\n".join(md)

    # ---------- HTML 报告 ----------
    def esc(s):
        return html_lib.escape(str(s))
    rows = []
    for g in groups:
        rows.append(f'<h2>{esc(g)}</h2><table><tr><th>状态</th><th>分级</th><th>检查项</th><th>实测</th><th>修复方法</th></tr>')
        for c in [x for x in checks if x["group"] == g]:
            st = "⏭️ 未测" if c["ok"] is None else ("✅ 通过" if c["ok"] else "❌ 未通过")
            cls = "skip" if c["ok"] is None else ("ok" if c["ok"] else ("crit" if c["severity"] == "严重" else "warn"))
            rows.append(f'<tr class="{cls}"><td>{st}</td><td>{esc(c["severity"])}</td><td>{esc(c["name"])}</td>'
                        f'<td>{esc(c["note"])}</td><td>{esc(c["fix"]) if not c["ok"] else "—"}</td></tr>')
        rows.append("</table>")
    html_text_out = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>SEO/AEO 体检报告 - {esc(target)}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:960px;margin:24px auto;padding:0 16px;color:#1a1a1a}}
table{{border-collapse:collapse;width:100%;margin-bottom:20px}}th,td{{border:1px solid #ddd;padding:6px 8px;text-align:left;font-size:14px}}
tr.crit{{background:#fdecec}}tr.warn{{background:#fff7e0}}tr.skip{{background:#f0f0f0;color:#666}}.score{{font-size:42px;font-weight:700}}</style></head>
<body><h1>SEO/AEO/智能体购物体检报告</h1>
<p>目标：{esc(target)}</p><p class="score">{score} / 100</p>
<p>已测 {len(checked)}/{len(checks)} 项，通过 {passed}，未测 {len(untested)} 项不计分 · 严重 {sum(1 for c in fails if c['severity']=='严重')} / 警告 {sum(1 for c in fails if c['severity']=='警告')} / 建议 {sum(1 for c in fails if c['severity']=='建议')}</p>
{''.join(rows)}
<hr><p>由「SEO + AEO Audit Skill Pack v2」生成。检查项为公开规则自查，不含排名承诺。</p>
</body></html>"""

    data = {"target": target, "score": score, "score_basis": "已测项加权，未测不计分不算通过",
            "total": len(checks), "checked": len(checked), "passed": passed,
            "failed": len(fails), "untested": len(untested),
            "checks": [{"group": c["group"], "name": c["name"],
                        "status": "untested" if c["ok"] is None else ("pass" if c["ok"] else "fail"),
                        "severity": c["severity"], "note": c["note"], "fix": c["fix"]} for c in checks]}
    return md_text, html_text_out, data


def main():
    ap = argparse.ArgumentParser(description="中文 SEO/AEO/智能体购物体检 v2")
    ap.add_argument("target", help="URL 或本地 HTML 文件路径")
    ap.add_argument("--out-dir", default=".", help="报告输出目录（默认当前目录）")
    ap.add_argument("--name", default="seo-aeo-report", help="报告文件名（不含扩展名）")
    args = ap.parse_args()
    if "/" in args.name or "\\" in args.name or args.name in ("", ".", ".."):
        print("报告名不能带路径分隔符。未出分。", file=sys.stderr); sys.exit(2)
    try:
        md_text, html_text, data = audit(args.target)
    except FileNotFoundError:
        print(f"找不到文件：{args.target}。未出分，检查路径或改传 https:// 开头的网址。", file=sys.stderr); sys.exit(2)
    except IsADirectoryError:
        print(f"这是目录不是 HTML 文件：{args.target}。未出分。", file=sys.stderr); sys.exit(2)
    except urllib.error.HTTPError as e:
        print(f"页面返回 HTTP {e.code}，没拿到正文。未出分，不把抓取失败算成页面问题。", file=sys.stderr); sys.exit(2)
    except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError) as e:
        print(f"抓取失败（{e}）。未出分，不把抓取失败算成页面问题；确认网址能在浏览器打开再重试。", file=sys.stderr); sys.exit(2)
    except (OSError, UnicodeError) as e:
        print(f"读取失败（{e}）。未出分。", file=sys.stderr); sys.exit(2)
    os.makedirs(args.out_dir, exist_ok=True)
    paths = {}
    for ext, content in (("md", md_text), ("html", html_text),
                         ("json", json.dumps(data, ensure_ascii=False, indent=2))):
        paths[ext] = os.path.join(args.out_dir, args.name + "." + ext)
        with open(paths[ext], "w", encoding="utf-8") as f:
            f.write(content)
    print(f"OK: 总分 {data['score']}/100（已测 {data['checked']}/{data['total']} 项，通过 {data['passed']}，"
          f"未通过 {data['failed']}，未测 {data['untested']} 不计分） -> {paths['md']} + {paths['html']} + {paths['json']}")

if __name__ == "__main__":
    main()
