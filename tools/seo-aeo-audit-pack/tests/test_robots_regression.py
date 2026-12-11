#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""robots.txt 判读回归例（本地真 HTTP，零依赖）。

跑法：python3 tests/test_robots_regression.py
覆盖：通配全站屏蔽 / 通配屏蔽但具名组放行 / 多 User-agent 同组 / 具名爬虫屏蔽 /
Allow 明确放行 / 子路径屏蔽不算全站 / 注释与大小写 / 畸形 robots /
404 确证无文件 / 403 未核实 / 超时未核实 / llms.txt 403 未核实 /
只放行首页（Allow: /$）仍算全站屏蔽带例外 / 子路径例外带清单 / 重定向 /
空文件 / 全覆盖特异性（Disallow: /* 压过 Allow: /，Allow: /* 救回 Disallow: /）/
Disallow: /*$ / 各爬虫例外不同不混写。
取不到一律未测（untested），不算通过也不算失败。
"""
import http.server
import importlib.util
import pathlib
import threading
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("audit", ROOT / "scripts" / "seo_aeo_audit.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

PAGE = (ROOT / "examples" / "input" / "good-page.html").read_text(encoding="utf-8")
ROUTES = {}  # path -> (status, body, delay) 或 (status, body, delay, {响应头})


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        route = ROUTES.get(self.path, (404, "not found", 0))
        status, body, delay = route[:3]
        extra_headers = route[3] if len(route) > 3 else {}
        if delay:
            time.sleep(delay)
        data = body.encode("utf-8")
        try:
            self.send_response(status)
            for k, v in extra_headers.items():
                self.send_header(k, v)
            self.send_header("Content-Type", "text/html; charset=utf-8" if self.path == "/" else "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{server.server_address[1]}"

results = []


def run_case(name, robots, llms=(200, "# site\n- / page\n", 0), extra=None):
    ROUTES.clear()
    ROUTES["/"] = (200, PAGE, 0)
    if robots is not None:
        ROUTES["/robots.txt"] = robots
    if llms is not None:
        ROUTES["/llms.txt"] = llms
    if extra:
        ROUTES.update(extra)
    _, _, data = audit.audit(BASE + "/")
    checks = {c["name"]: c for c in data["checks"]}
    return data, checks


def expect(name, cond, detail):
    results.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}  {name}  -- {detail}")


BLOCK = "AI 爬虫未被全站屏蔽"

# 1 通配全站屏蔽：严重项必须 fail（修复前误报 pass）
d, c = run_case("wildcard", (200, "User-agent: *\nDisallow: /\n", 0))
expect("1 通配全站屏蔽=fail", c[BLOCK]["status"] == "fail" and "GPTBot" in c[BLOCK]["note"],
       f"{c[BLOCK]['status']} score={d['score']} checked={d['checked']}/{d['total']} note={c[BLOCK]['note'][:80]}")

# 2 通配屏蔽但 GPTBot 具体组放行：GPTBot 不计被屏蔽，其余仍 fail
d, c = run_case("specific-allow", (200, "User-agent: *\nDisallow: /\n\nUser-agent: GPTBot\nAllow: /\n", 0))
blocked_note = c[BLOCK]["note"]
expect("2 具名组放行优先", c[BLOCK]["status"] == "fail" and "GPTBot" not in blocked_note.split("（")[0]
       and "ClaudeBot" in blocked_note, f"{c[BLOCK]['status']} note={blocked_note[:110]}")

# 3 多 User-agent 同组屏蔽
d, c = run_case("multi-agent", (200, "User-agent: GPTBot\nUser-agent: ClaudeBot\nUser-agent: CCBot\nDisallow: /\n", 0))
expect("3 多User-agent同组", c[BLOCK]["status"] == "fail" and all(x in c[BLOCK]["note"] for x in ("GPTBot", "ClaudeBot", "CCBot"))
       and "PerplexityBot" not in c[BLOCK]["note"].split("（")[0], f"{c[BLOCK]['status']} note={c[BLOCK]['note'][:110]}")

# 4 具名爬虫屏蔽（通配放行）
d, c = run_case("named", (200, "User-agent: *\nAllow: /\n\nUser-agent: PerplexityBot\nDisallow: /\n", 0))
expect("4 具名爬虫屏蔽", c[BLOCK]["status"] == "fail" and "PerplexityBot" in c[BLOCK]["note"]
       and c["robots.txt 显式声明 AI 爬虫策略"]["status"] == "pass", f"{c[BLOCK]['status']} note={c[BLOCK]['note'][:110]}")

# 5 Allow 明确放行不误判 + 子路径屏蔽不算全站
d, c = run_case("allow", (200, "User-agent: *\nDisallow: /\nAllow: /\n", 0))
expect("5a Allow明确放行=pass", c[BLOCK]["status"] == "pass", f"{c[BLOCK]['status']} note={c[BLOCK]['note'][:80]}")
d, c = run_case("subpath", (200, "User-agent: *\nDisallow: /private/\nDisallow: /$\n", 0))
expect("5b 子路径/仅首页屏蔽不算全站", c[BLOCK]["status"] == "pass", f"{c[BLOCK]['status']} note={c[BLOCK]['note'][:80]}")

# 6 注释与大小写
d, c = run_case("case", (200, "# GPTBot mentioned in a comment only\nUSER-AGENT: gptbot # inline\ndIsAlLoW: / # block\n", 0))
expect("6 注释/大小写", c[BLOCK]["status"] == "fail" and "GPTBot" in c[BLOCK]["note"],
       f"{c[BLOCK]['status']} note={c[BLOCK]['note'][:110]}")

# 7 畸形 robots：无冒号行、组外规则、空 Disallow —— 不猜屏蔽
d, c = run_case("malformed", (200, "this is not robots\nDisallow: /\nUser-agent\nUser-agent: *\nDisallow:\nSitemap: /sitemap.xml\n", 0))
expect("7 畸形robots不误判屏蔽", c[BLOCK]["status"] == "pass" and c["robots.txt 可访问"]["status"] == "pass",
       f"{c[BLOCK]['status']} note={c[BLOCK]['note'][:80]}")

# 8 404 确证无文件：可访问 fail、默认放行 pass、策略 fail
d, c = run_case("404", None)
expect("8 404无文件", c["robots.txt 可访问"]["status"] == "fail" and c[BLOCK]["status"] == "pass"
       and "404" in c[BLOCK]["note"] and c["robots.txt 显式声明 AI 爬虫策略"]["status"] == "fail",
       f"access={c['robots.txt 可访问']['status']} block={c[BLOCK]['status']} note={c[BLOCK]['note']}")

# 9 403 未核实：三项全 untested，不计分（修复前严重项误报 pass）
d, c = run_case("403", (403, "forbidden", 0))
three = [c["robots.txt 可访问"], c[BLOCK], c["robots.txt 显式声明 AI 爬虫策略"]]
expect("9 403=untested三项", all(x["status"] == "untested" for x in three) and "403" in c[BLOCK]["note"]
       and d["untested"] >= 3 and d["checked"] == d["total"] - d["untested"],
       f"statuses={[x['status'] for x in three]} checked={d['checked']}/{d['total']} untested={d['untested']} score={d['score']}")

# 10 超时未核实（直测抓取层，短超时）+ 5xx/429 同口径
ROUTES.clear(); ROUTES["/robots.txt"] = (200, "User-agent: *\n", 2)
state, why = audit.fetch_optional(BASE + "/robots.txt", timeout=0.4)
expect("10a 超时=unverified", state == "unverified", f"{state} {why}")
for code in (401, 429, 500, 503):
    ROUTES["/robots.txt"] = (code, "x", 0)
    state, why = audit.fetch_optional(BASE + "/robots.txt")
    expect(f"10b HTTP{code}=unverified", state == "unverified" and str(code) in why, f"{state} {why}")
ROUTES["/robots.txt"] = (200, "<!DOCTYPE html><html>spa</html>", 0)
state, why = audit.fetch_optional(BASE + "/robots.txt")
expect("10c HTML兜底页=unverified", state == "unverified", f"{state} {why}")
ROUTES["/robots.txt"] = (410, "gone", 0)
state, why = audit.fetch_optional(BASE + "/robots.txt")
expect("10d 410=missing", state == "missing", f"{state} {why}")

# 11 llms.txt 403 未核实，不冒充不存在；404 才 fail
d, c = run_case("llms403", (200, "User-agent: *\nAllow: /\n", 0), llms=(403, "forbidden", 0))
expect("11a llms403=untested", c["llms.txt 存在（AI 摘要入口）"]["status"] == "untested",
       f"{c['llms.txt 存在（AI 摘要入口）']['status']} {c['llms.txt 存在（AI 摘要入口）']['note']}")
d, c = run_case("llms404", (200, "User-agent: *\nAllow: /\n", 0), llms=None)
expect("11b llms404=fail", c["llms.txt 存在（AI 摘要入口）"]["status"] == "fail",
       f"{c['llms.txt 存在（AI 摘要入口）']['status']} {c['llms.txt 存在（AI 摘要入口）']['note']}")

# 12 全放行正常站：38 项全测（本地 HTTP 唯一失败应为非 HTTPS）
d, c = run_case("ok", (200, "User-agent: *\nAllow: /\n\nUser-agent: GPTBot\nAllow: /\n", 0))
fails = [x["name"] for x in d["checks"] if x["status"] == "fail"]
expect("12 全放行38全测", d["checked"] == 38 and c[BLOCK]["status"] == "pass",
       f"checked={d['checked']}/{d['total']} passed={d['passed']} fails={fails} score={d['score']}")

# 13 只放行首页：Disallow: / + Allow: /$ —— 内页全屏蔽，必须 fail 且例外写清
# （修复前只看根路径胜出规则，误报 pass 95 分）
d, c = run_case("home-only", (200, "User-agent: *\nDisallow: /\nAllow: /$\n", 0))
expect("13 只放行首页/$=fail带例外", c[BLOCK]["status"] == "fail"
       and "Allow 例外：/$" in c[BLOCK]["note"] and "例外之外的路径都被屏蔽" in c[BLOCK]["note"]
       and "GPTBot" in c[BLOCK]["note"] and "Meta-ExternalAgent" in c[BLOCK]["note"],
       f"{c[BLOCK]['status']} score={d['score']} note={c[BLOCK]['note']}")

# 14 子路径例外：Disallow: / + Allow: /blog/ —— fail，note 必须提 /blog/ 例外不说过头
d, c = run_case("blog-exception", (200, "User-agent: *\nDisallow: /\nAllow: /blog/\n", 0))
expect("14 子路径例外=fail带清单", c[BLOCK]["status"] == "fail"
       and "Allow 例外：/blog/" in c[BLOCK]["note"] and "例外之外的路径都被屏蔽" in c[BLOCK]["note"],
       f"{c[BLOCK]['status']} score={d['score']} note={c[BLOCK]['note']}")

# 15 robots 302 重定向到全站屏蔽：跟随重定向判 fail
d, c = run_case("redirect", (302, "", 0, {"Location": "/robots-real.txt"}),
                extra={"/robots-real.txt": (200, "User-agent: *\nDisallow: /\n", 0)})
expect("15 重定向到Disallow:/=fail", c[BLOCK]["status"] == "fail" and "GPTBot" in c[BLOCK]["note"]
       and "Meta-ExternalAgent" in c[BLOCK]["note"] and c["robots.txt 可访问"]["status"] == "pass",
       f"{c[BLOCK]['status']} note={c[BLOCK]['note'][:110]}")

# 16 空 robots 200：可访问 pass、未屏蔽 pass、策略声明 fail
d, c = run_case("empty", (200, "", 0))
expect("16 空robots", c["robots.txt 可访问"]["status"] == "pass" and c[BLOCK]["status"] == "pass"
       and c["robots.txt 显式声明 AI 爬虫策略"]["status"] == "fail",
       f"access={c['robots.txt 可访问']['status']} block={c[BLOCK]['status']} "
       f"policy={c['robots.txt 显式声明 AI 爬虫策略']['status']}")

# 17 全覆盖特异性：Disallow: /* 比 Allow: / 长，按最长匹配仍屏蔽
d, c = run_case("spec-disallow", (200, "User-agent: *\nDisallow: /*\nAllow: /\n", 0))
expect("17 Disallow:/*压过Allow:/=fail", c[BLOCK]["status"] == "fail" and "GPTBot" in c[BLOCK]["note"],
       f"{c[BLOCK]['status']} note={c[BLOCK]['note'][:110]}")

# 18 全覆盖 Allow 救回：Disallow: / + Allow: /* = pass（真全放行不误判）
d, c = run_case("spec-allow", (200, "User-agent: *\nDisallow: /\nAllow: /*\n", 0))
expect("18 Allow:/*救回Disallow:/=pass", c[BLOCK]["status"] == "pass",
       f"{c[BLOCK]['status']} note={c[BLOCK]['note']}")

# 19 Disallow: /*$ 锚定但通配覆盖每条路径 = 全站屏蔽
d, c = run_case("anchored-star", (200, "User-agent: *\nDisallow: /*$\n", 0))
expect("19 Disallow:/*$=fail", c[BLOCK]["status"] == "fail" and "GPTBot" in c[BLOCK]["note"],
       f"{c[BLOCK]['status']} note={c[BLOCK]['note'][:110]}")

# 20 例外因组而异不混写：通配组有 /blog/ 例外，GPTBot 具名组全屏蔽无例外
d, c = run_case("mixed", (200, "User-agent: *\nDisallow: /\nAllow: /blog/\n\n"
                               "User-agent: GPTBot\nDisallow: /\n", 0))
expect("20 例外分爬虫写", c[BLOCK]["status"] == "fail"
       and "GPTBot 例外：无" in c[BLOCK]["note"] and "ClaudeBot 例外：/blog/" in c[BLOCK]["note"],
       f"{c[BLOCK]['status']} note={c[BLOCK]['note']}")

server.shutdown()
passed = sum(1 for _, ok, _ in results if ok)
print(f"\n{passed}/{len(results)} PASS")
raise SystemExit(0 if passed == len(results) else 1)
