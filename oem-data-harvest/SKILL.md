---
name: oem-data-harvest
description: 机械配件OEM数据与技术文档收割。用于：为轴承/衬套等机械配件扩展OEM词库（卡车、森林机械、农机、工程机械、矿山），从品牌官网/售后目录站抓取技术PDF与OEM号并交叉核对入表。涵盖已验证数据源（mybushing.com、sparox.ru）、反爬踩坑表（Bing降级/DDG 202/MercadoLibre 403）、PDF质量三重校验、公开零尺寸等公司铁律。触发词：OEM词库、OEM号抓取、配件数据收割、技术文档抓取、行业品牌清单。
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

## 标准流程

1. 建品牌型号清单（品牌/国家/代表型号/轴套部位），作为抓取底表。
2. 技术文档：用 `scripts/crawl_industry_docs.py <行业>` 抓官网 PDF（深度2、关键词过滤），过三重质量校验（%PDF头+≥30KB、含/Font文字层、md5去重）。
3. OEM 数据：按 `references/sources.md` 选已验证源，抓产品页全文。
4. 用 `scripts/extract_mb_text.py` 模式提取候选号（带点件号/A件号/6–10位数字/OEM#行），带上下文落 JSONL。
5. 双源交叉核对 → 第一批 50 个给负责人过目 → 确认格式后批量入内部总表。

## 踩坑表（2026-12 实测，勿再踩）

| 通道 | 结果 | 结论 |
|---|---|---|
| Bing 搜索（法兰克福IP） | 返回整车营销页等降级结果 | 不作 OEM 数据源 |
| DuckDuckGo html | 202 反爬 | 不可用 |
| MercadoLibre API | 403 | 不可用 |
| DT Spare Parts | 无公开全目录 sitemap，仅66个营销页 | 只作参考号，不抓取 |
| mybushing.com 类目页 | 表格多为营销内容，OEM 在正文文本 | 必须全文正则，不能只解析 table |
| mybushing 品牌搜索 | 链接过滤太宽会漏产品页 | 只留路径含数字或 product 的链接 |
| sparox.ru 直接 GET/POST | 403 | 用 Playwright，见下 |
| sparox.ru /catalog/{brand}/vtulka | 500（奔驰/斯堪尼亚无此目录） | 目录只有俄系品牌；欧系走 /search?text= |
| part-book.com 纯 GET | 403 Cloudflare 挑战页 | Playwright 热身首页 + 同 context 走 /products.json，模板 shopify_cf_bypass.py |
| tractorpartsasap.com oem_no 字段 | 约2/3是拖拉机型号误植 | 用 URL 末位件号+字段交叉验证，两头对上才收 |
| URL 含 bushing/bearing 就入表 | 混入914条滚动轴承被邹总抓包 | 必须按零件名做滑动/滚动判别（见下） |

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

产物按行业归档到跳板机 `/home/ubuntu/exchange/<行业>_docs/`，索引 index.jsonl（url/file/bytes/md5/industry/site）。通知下游学习方只提炼新增内容入知识库，老知识不动。
