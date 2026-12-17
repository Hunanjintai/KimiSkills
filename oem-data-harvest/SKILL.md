---
name: oem-data-harvest
description: 机械配件OEM数据与技术文档收割。用于：为轴承/衬套等机械配件扩展OEM词库（卡车、森林机械、农机、工程机械、矿山），从品牌官网/售后目录站抓取技术PDF与OEM号并交叉核对入表；也用于OEM总表保守合并、独立来源证据分级、候选图片批量处理与人工终审。涵盖已验证数据源（mybushing.com、sparox.ru）、反爬踩坑表（Bing降级/DDG 202/MercadoLibre 403）、PDF质量三重校验、公开零尺寸等公司铁律。触发词：OEM词库、OEM号抓取、配件数据收割、技术文档抓取、行业品牌清单、OEM证据卡、OEM图片终审。
---

# OEM 数据与技术文档收割

## 总原则

- 纯脚本跑数据，零模型 token；模型只做最后的核对、写文案。
- **OEM 资料可信度层级（2026-12-06 邹总定，必须遵守）**：品牌官网 > 海外B2C平台 > 中国B2C平台 > 海外B2B平台 > 中国B2B平台。made-in-china、阿里巴巴等中国B2B的OEM号经常文不对题，只能作最低层级参考。所有入库记录必须带 `trust_tier`（OEM_OFFICIAL / OVERSEAS_B2C / CN_B2C / OVERSEAS_B2B / CN_B2B）；CN_B2B 来源在总表供应状态列标"待核-中国B2B"，永不与高可信源混同。
- 已抓过的不重复抓：先取已有清单，只做增量。
- **原始数据永久保留（2026-12-06 邹总定）**：抓取原始文件（页面/jsonl）合并入表后绝不删除。作用：①留底核证 ②小语种落地页翻译以原文为准，不译错。归档：跳板机 ~/scrape/<源>/ 原始件 + C:\site\data\oem-<源>-9field.jsonl 九字段档案。
- 礼貌爬取：单线程、2–4 秒随机延迟、失败退避。
- 铁律：**尺寸只进内部表，公开渠道零尺寸**；OEM 号、适用车型、应用部位可公开；互换关系双源核对才发布。
- 图片规则（2026-12-05 邹总定）：①别家水印/LOGO/公司名**必须去除**才能入库，去不掉宁可弃用；②自家 hunanjintai.com 水印**暂缓不强制**（已加的不回改）；③确认图号对应后按 `OEM号-型号-产品名称.webp` 重命名再归类；④图号不确定对应=张冠李戴风险，弃用或仅作参考，绝不配落地页；⑤每张图登记《锦泰图片总表》（data/image-index/），分类见《图片库管理规范》。
- **图片岗位强制分工（2026-12-13 邹总确认）**：网上素材搜索、下载、识图分类、清理处理、图片生成、英文 SEO 命名、图库整理和联系表制作，一律打包交给豆包图片 AI 员工及其自动任务脚本；主会话不得逐张承担常规图片工作，只负责标准、来源／授权边界、质量抽检、异常复核与最终发布。任务脚本负责联网下载、批量落盘、断点续跑、哈希和成本记录；已确认素材直接复用，不让豆包重复返工。

## 标准流程

1. 建品牌型号清单（品牌/国家/代表型号/轴套部位），作为抓取底表。
2. 技术文档：用 `scripts/crawl_industry_docs.py <行业>` 抓官网 PDF（深度2、关键词过滤），过三重质量校验（%PDF头+≥30KB、含/Font文字层、md5去重）。直接 PDF 种子与页面种子都执行同一主题门槛。结构合格后再逐份提取首页／正文做主题复核，把薪酬声明、合规证书、软件许可、促销等非技术资料移入隔离区并保留审计；隔离区必须位于学习采集根目录之外，迁移时保留原文件和审计，随后重跑采集器确认隔离资料不再进入学习清单。主索引只收通过主题复核的文件，先清理索引再同步学习方；空批次如实记 0，不重复通知旧索引。批次仍在跑时只报当前有效数，下次补审新增文件，不把已启动写成整批完成。审计记录数、唯一 PDF 数和主索引有效数分列，不手工凑成一致。
   - fontTools／PDF 字典等解析警告不自动判整批失败，也不因此重启；逐份核对实际字节数、文字提取和正文主题复核。通过者如实入库，未过结构／主题门槛者仍拒绝，警告不能成为放宽质量门禁的理由。
3. OEM 数据：按 `references/sources.md` 选已验证源，抓产品页全文。
   - 九字段中无证据的值写 `null`，行业／部件类型拿不准写 `other`；同页多 OEM 且图号关系不明时不下载图片、图片字段写 `null`。单源新记录保持相应 E2 与 `publication_approved=false`，双源核对前不公开互换关系。
   - 长增量批次永久保存原始 HTML，记录逐条写 journal、页面断点逐页写入、主档至少每 10 页持久化；完成时分别报告处理页数、新增行数和主档新增数，不等整批结束才保存主档。
4. 用 `scripts/extract_mb_text.py` 模式提取候选号（带点件号/A件号/6–10位数字/OEM#行），带上下文落 JSONL。
5. 双源交叉核对 → 第一批 50 个给负责人过目 → 确认格式后批量入内部总表。
6. **证据卡与母版**：HTTP 200 只说明可取回页面；必须同时在正文精确核对 OEM、部件和必要机型，品牌别名须有正文依据，搜索摘要不得替代回源。E3＝两个相互独立来源精确命中，可进入人工终审；E2＝主来源有效但第二来源未通过，继续补证；E0＝件号／机型／品牌对象错误，移出且不得重新放行。英文母版只从 E3 生成，证据通过、图片获准与最终发布分别记账。
7. **总表保守合并**：只填允许字段的空白单元格，原非空值、原行数和公开图片字段保持不变；同一标准化 OEM 对应多行时全部同步，不只更新第一行。保留补全记录、待核、未匹配和失败审计页，独立复核任何越界填写均为 0。
8. **图片失败补跑**：逐条记录 URL、HTTP 状态、字节数、Content-Type 和质量门槛失败原因，禁止静默 return。先 dry-run 分类，只补跑明确可修复项；404 与原因不明项不盲跑，补跑写独立目录并核对记录数、唯一文件数、MD5 和文件大小。
9. **图片批次终审**：原图哈希保持不变，先做少量标准样图并经负责人确认再批量；缩略图初核后尽量回查同来源高分辨率原图，联系图逐张覆盖全部成品。AI 返工最多两轮，仍有结构／件数／来源问题时停止生成，转人工核源、同件号干净图替代或非生成式保真处理；保真版不等于可公开。原始第三方标识可为溯源保留，不得自动抹除后发布；图号、版权、公开批准独立核验，未明确批准前全部 `publication_approved=false`。

## 踩坑表（2026-12 实测，勿再踩）

| 通道 | 结果 | 结论 |
|---|---|---|
| Bing 搜索（法兰克福IP） | 返回整车营销页等降级结果 | 不作 OEM 数据源 |
| DuckDuckGo html | 202 反爬 | 不可用 |
| MercadoLibre API | 403 | 不可用 |
| GGB／Schaeffler 部分官方 PDF 直链（2026-12-17） | 独立回源为 403／HTML，未形成 PDF | 当次不计入主索引、隔离区或有效产出；不硬重试，后续更换官方可访问来源 |
| DT Spare Parts | 无公开全目录 sitemap，仅66个营销页 | 只作参考号，不抓取 |
| mybushing.com 类目页 | 表格多为营销内容，OEM 在正文文本 | 必须全文正则，不能只解析 table |
| mybushing 品牌搜索 | 链接过滤太宽会漏产品页 | 只留路径含数字或 product 的链接 |
| sparox.ru 直接 GET/POST | 403 | 用 Playwright，见下 |
| sparox.ru /catalog/{brand}/vtulka | 500（奔驰/斯堪尼亚无此目录） | 目录只有俄系品牌；欧系走 /search?text= |
| part-book.com 纯 GET | 403 Cloudflare 挑战页 | Playwright 热身首页 + 同 context 走 /products.json，模板 shopify_cf_bypass.py |
| tractorpartsasap.com oem_no 字段 | 约2/3是拖拉机型号误植 | 用 URL 末位件号+字段交叉验证，两头对上才收 |
| URL 含 bushing/bearing 就入表 | 混入914条滚动轴承被邹总抓包 | 必须按零件名做滑动/滚动判别（见下） |
| 来源2 HTTP 200 就计为双源通过 | 页面可能无精确 OEM、部件或机型，品牌别名也会误判 | 独立正文断言全部满足才升 E3；E2 继续补证，对象错误的 E0 移出 |
| 重复 OEM 只更新首行 | 一对多业务行漏同步 | 按标准化 OEM 找出全部目标行并逐行核验 |
| 图片失败无原因、反复盲跑 | 下载函数在非200、过小或类型错误时静默返回 | 记录每个候选 URL 的状态、大小、类型和门槛结果，先分类再补跑 |
| AI 第二轮仍改错孔位／件数仍继续生成 | 把生成成功当结构修复 | 两轮后止损，转人工核源、同件号替代或保真版；公开批准保持独立 |
| 只看265缩略图就放行 | 总成、滚动轴承、图号不符和细微标识被漏掉 | 回查同来源高分辨率原图，哈希辅助加逐张视觉复核，版权另核 |
| PDF 通过结构和文字层校验却混入薪酬、证书或促销资料 | 把文件有效等同于行业主题有效 | 逐份正文主题复核并隔离，清理索引后再同步；在跑批次的新增文件留到下次复核 |
| 隔离 PDF 被列入学习资料 | 隔离区放在学习采集根目录内，采集器仍递归扫描 | 把隔离区迁到非学习目录，保留文件和审计；重跑采集器确认 `quarantine=0` 后再同步 |
| 审计记录数被当成 PDF 份数，或空批次重复通知旧资料 | 混淆审计次数、唯一文件与有效主索引；为凑产出复用旧索引 | 三种计数分列并保留口径；空批次如实记 0，只通知通过主题复核的新增主索引 |
| 长增量只在整批结束后写主档，或图号关系不明仍下载配图 | 中断时缺少周期主档，且同页多 OEM 容易张冠李戴 | 原文、逐条 journal、逐页断点和每 10 页主档并行持久化；缺证字段为 null／other，图号不明不下载且不公开 |

## Playwright 要点

- 跳转循环的站点：goto 后 `page.evaluate('window.stop()')` 再读 content，否则报 "page is navigating"。
- sparox 产品链接形如 `/catalog/undefined/{id}`，搜索页收集后逐个抓。
- 无头环境用 `args=['--no-sandbox']`，locale 按目标站设置（俄站 ru-RU）。
- 跳板机 Playwright 装在用户目录（`~/.local/lib/python3.10/site-packages`），浏览器在 `~/.cache/ms-playwright/`，直接 `python3` 可用；`/usr/bin/python3` 若无模块先确认解释器。

## Cloudflare 绕过（2026-12-07 part-book 实战，模板 scripts/shopify_cf_bypass.py）

1. 识别：响应标题含 "Verifying your connection..." / "Just a moment" = CF 挑战，纯 GET 403。
2. 绕过流程：Playwright 启 Chromium（`--no-sandbox --disable-blink-features=AutomationControlled`，真实 Chrome UA）→ goto 首页 → 每 5–6 秒查 `page.title()`，"verifying/moment" 消失即挑战通过 → **同一 browser context 内** 用 `ctx.request.get()` 或页面跳转抓后续 URL（Cookie/指纹已建立）。
3. Shopify 站（页脚 "Powered by Shopify"）优先走 `/products.json?limit=250&page=N` 分页接口，比解析 HTML 快且字段全（title/variants price/images/handle）。
4. 挑战未过（429/403）时重新 goto 首页热身再续，不要硬 retry。

## 滑动/滚动判别（2026-12-07 邹总核验后立的铁规）

抓取关键词含 bearing 会混进滚动轴承，**入表前必须按零件名分类**：

- 保留（滑动）：bushing/bush/sleeve/thrust washer/thrust bearing/main bearing/connecting rod bearing/camshaft bearing（发动机轴瓦属滑动）/spindle/pivot/king pin。
- 剔除（滚动）：ball bearing/roller bearing/tapered bearing/bearing cone/bearing cup/needle bearing/wheel bearing/pilot bearing/release bearing/cross bearing kit/bearing housing/bearing race/油封/大修包。
- 名称同时命中两类的标"待人工复核"；都不命中的剔除但留底（不删除）。
- OEM 号合理性：纯数字 ≥6 位才收、字母+数字混合 ≥4 位；排除电话号（≥11 位纯数字）、排除尺寸码（020IN 类）、排除英文长句（含空格>1 段）。

## 资源

- `references/sources.md`：已验证数据源的 URL 模式、产出字段、注意事项。
- `scripts/crawl_industry_docs.py`：行业 PDF 收割（含质量校验与行业接力用法）。
- `scripts/extract_mb_text.py`：HTML 全文 OEM 候选提取。
- `scripts/sparox_night.py`：sparox 搜索→产品页→OEM 候选完整示例。
- `scripts/shopify_cf_bypass.py`：Cloudflare 绕过 + Shopify products.json 收割模板。

## 交接

产物按行业归档到跳板机 `/home/ubuntu/exchange/<行业>_docs/`，索引 index.jsonl（url/file/bytes/md5/industry/site）。隔离区统一放非学习目录（如 `/home/ubuntu/scrape/quarantine/<行业>_docs/`），不得置于 `exchange/` 采集树内。通知下游学习方只提炼主题复核后索引中的新增内容，老知识不动；隔离区与清理审计保留，不计入有效学习资料。每次迁移隔离目录后重新运行状态采集，核对学习清单无隔离项；报告分别列审计记录数、唯一隔离 PDF 数、有效索引数与实际 PDF 数。

## 更新记录

- 2026-12-12：补充独立来源证据分级、总表保守合并、图片失败分类补跑、原图复审与两轮生成后的人工止损流程。
- 2026-12-13：补充 PDF 结构校验后的逐份主题复核、隔离审计、清理后学习同步及在跑批次新增文件留待下轮复核。
- 2026-12-14：补充隔离区迁出学习采集根目录、迁移后重跑状态采集，以及审计记录／唯一 PDF／有效索引分口径和空批次零产出规则。
- 2026-12-15：以 mybushing 458 页增量完成记录，固化原始 HTML、逐条 journal、逐页断点和周期主档的多层持久化，以及缺证字段 null／other 和图号不明不下载的边界。
- 2026-12-18：以两轮技术文档批次实测，补充 PDF 解析警告与真实质量失败的分层验收；记录 GGB／Schaeffler 部分官方直链 403／HTML 的当次边界，禁止硬重试或虚增产出。
