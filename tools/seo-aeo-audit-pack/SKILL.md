---
name: seo-aeo-audit-pack
description: 查网页 SEO、AEO 可引用性和智能体购物信号时用。本地跑 38 项检查，出中文 MD、HTML 报告和 JSON 逐项结果，未测项明写不计分。
---

# SEO + AEO 体检技能包

给任意网页做一次 SEO、AEO（AI 搜索能不能读到、摘得走）和智能体购物体检。脚本在你自己电脑上跑，Python 标准库零依赖，不用装 App，不用连账号，报告留在本地。

## 查什么：6 组 38 项，项项有着落

- 基础 SEO（8）：标题存在与长度、Meta 描述存在与长度、canonical、lang、meta robots、viewport
- 内容结构（7）：H1 恰好 1 个、H2 不少于 2 个、标题不跳级、正文不少于 300 词/字、图片 alt 覆盖率、内链不少于 3 条、列表或表格
- 性能（4）：响应时间、页面体积、图片数量、脚本数量
- 结构化数据（4）：JSON-LD 存在、富结果类型、OG 标题与描述、OG 图片
- AEO 可引用性（8）：robots.txt 可访问、AI 爬虫没被全站屏蔽、robots.txt 写明 AI 爬虫策略、llms.txt、问答式表述、具体数字、首段给结论、时间标记
- 智能体购物（7）：购物信号 5 项（游客结账入口、退货政策可见、评价可见、结构化数据含价格、页面有价格文本）加 HTTPS 和 HTTP 状态 200

每项三种结果：通过、未通过、未测。本地文件模式测不了响应时间、robots.txt、llms.txt、HTTPS 等 7 项，报告就明写未测 7 项，不计分，也不算通过。网址模式正常取到页面、robots.txt 和 llms.txt 时 38 项全测；robots.txt 或 llms.txt 返回 403、429、5xx、超时这类「取不到」时，受影响的项记未测并写明状态，不计分、不算通过也不算失败——只有 404/410 才按确证无此文件判。robots.txt 按组语义判读：具名爬虫组优先于通配组，只有通配组 `Disallow: /` 时每个 AI 爬虫都算被全站屏蔽。全站屏蔽按全覆盖判，不只看首页：`Disallow: /` 之外只 `Allow: /$`（首页本身）或 `Allow: /blog/`，内页还是读不到，照样判全站屏蔽，报告里把放行的例外路径列出来；要有同等全覆盖的 Allow 才算放行。分数只按已测项加权。被查页面本身抓取失败直接报错退出，不给页面编一个低分。

未通过项按严重、警告、建议分级，每条写具体改法：改哪个标签、写什么值。改完重跑一遍，看分数和清单怎么变。

## 怎么用

```bash
# 查线上页面，自动补查 robots.txt、llms.txt 和响应时间；都取到时 38 项全测，取不到的项记未测
python3 scripts/seo_aeo_audit.py https://你的页面 --out-dir reports --name my-page

# 查本地 HTML 文件，已测 31 项，未测 7 项明写在报告里
python3 scripts/seo_aeo_audit.py page.html --out-dir reports --name local-page
```

一次出三份：`my-page.md` 看清单，`my-page.html` 浏览器打开转发给团队或客户，`my-page.json` 逐项结构化结果，给你自己的脚本或 AI 助手接着处理。需要 Python 3，网址模式需要能打开被查页面。

## 包里有什么

- `scripts/seo_aeo_audit.py` 体检脚本，一个文件，标准库零依赖
- `examples/input/sample-page.html` 故意埋了典型问题的示例页
- `examples/input/good-page.html` 按清单写齐的商品页示例
- `examples/output/` 两张示例页的真跑报告：埋问题页 25 分（已测 31 项，通过 8，未通过 23），写齐的商品页本地已测 31 项全过
- `tests/test_robots_regression.py` robots.txt 判读回归例（本地真 HTTP，零依赖）
- `LICENSE` MIT 许可副本

示例分是这两张自带页面的实跑结果，克隆或下载本仓后进 `tools/seo-aeo-audit-pack/` 照上面的命令重跑，数字对得上。robots.txt 判读的回归例在 `tests/test_robots_regression.py`，本地起真 HTTP 跑通配屏蔽、具名放行、只放行首页、子路径例外、重定向、空文件、403 未测等情形，2026-12-11 实跑 28/28 PASS，一条命令可复跑。

## 边界写在前面

这是公开规则自查：查标题、结构化数据、robots.txt 这类页面上读得到的信号。它不查排名，不测 AI 引擎有没有真的提及你，也不下单验证结账。持续监测和提及实测是另一类产品，这个包解决的是先把页面基础问题清干净。

## 在仓里的位置、联网范围和许可

本工具在 agent-skills 仓的 `tools/seo-aeo-audit-pack/`，是带脚本的可跑程序，不计入 `skills/` 的十件纯文本技能，也不是已验证的 `npx skills add --skill` 安装项；包里的 `SKILL.md` 是给 AI 助手的用法说明。本地文件模式不联网；网址模式只请求你给的页面，以及同站根目录的 `robots.txt` 和 `llms.txt`，不连账号、不发别的数据。MIT 许可，见包内 `LICENSE`（与仓根 LICENSE 相同）。

## 给 AI 助手的用法

用户给网址或 HTML 文件时直接跑脚本，读生成的 JSON 汇报：先报分数、已测几项、未测几项，再按严重、警告、建议列未通过项和改法。未测项照实说未测，抓取失败就说抓取失败，不要替脚本猜分数。
