---
name: oem-data-harvest
description: 机械配件OEM数据与技术文档收割。用于：为轴承/衬套等机械配件扩展OEM词库（卡车、森林机械、农机、工程机械、矿山），从品牌官网/售后目录站抓取技术PDF与OEM号并交叉核对入表。涵盖已验证数据源（mybushing.com、sparox.ru）、反爬踩坑表（Bing降级/DDG 202/MercadoLibre 403）、PDF质量三重校验、公开零尺寸等公司铁律。触发词：OEM词库、OEM号抓取、配件数据收割、技术文档抓取、行业品牌清单。
---

# OEM 数据与技术文档收割

## 总原则

- 纯脚本跑数据，零模型 token；模型只做最后的核对、写文案。
- 已抓过的不重复抓：先取已有清单，只做增量。
- 礼貌爬取：单线程、2–4 秒随机延迟、失败退避。
- 铁律：**尺寸只进内部表，公开渠道零尺寸**；对外图片必须带 hunanjintai.com 水印；OEM 号、适用车型、应用部位可公开；互换关系双源核对才发布。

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

## Playwright 要点

- 跳转循环的站点：goto 后 `page.evaluate('window.stop()')` 再读 content，否则报 "page is navigating"。
- sparox 产品链接形如 `/catalog/undefined/{id}`，搜索页收集后逐个抓。
- 无头环境用 `args=['--no-sandbox']`，locale 按目标站设置（俄站 ru-RU）。

## 资源

- `references/sources.md`：已验证数据源的 URL 模式、产出字段、注意事项。
- `scripts/crawl_industry_docs.py`：行业 PDF 收割（含质量校验与行业接力用法）。
- `scripts/extract_mb_text.py`：HTML 全文 OEM 候选提取。
- `scripts/sparox_night.py`：sparox 搜索→产品页→OEM 候选完整示例。

## 交接

产物按行业归档到跳板机 `/home/ubuntu/exchange/<行业>_docs/`，索引 index.jsonl（url/file/bytes/md5/industry/site）。通知下游学习方只提炼新增内容入知识库，老知识不动。
