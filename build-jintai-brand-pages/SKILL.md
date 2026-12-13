---
name: build-jintai-brand-pages
description: 为 hunanjintai.com 创建、翻译、验收和发布“行业＋整机品牌”六语集合页。用于小松、Allis Chalmers 及其他农机、工程机械、森林机械、矿山机械品牌页；涵盖真实LOGO核源、1600×720六语Banner、直接回答、快速选件、OEM总表、证据边界、采购核对、品牌专属FAQ、内链、DeepSeek缓存翻译、CollectionPage/BreadcrumbList/ItemList/FAQPage、public/dist白名单同步、Cloudflare发布和低频线上抽查。用户要求制作品牌页、品牌落地页、六语品牌Banner、按锦泰标准扩展行业品牌页或生成品牌页验收报告时使用。
---

# 锦泰行业＋品牌六语页

先读 [references/brand-page-standard.md](references/brand-page-standard.md)，按其中的事实口径、模块顺序和发布门禁执行。不要用本 skill 代替 OEM 详情页专用 skill。

## 1. 盘点并锁定范围

- 将现有六语页面、相关 CSS 和 sitemap 复制到当前工作区后操作；沿用现有 URL，不新增薄品牌页。
- 提取并保存每页 H1、canonical、OEM 链接、表格行、应用描述、供货状态和已有来源。
- 区分“已发布索引”和“已独立核验”。不得把品牌名、通用应用标签或供货分类写成适配、原厂、现货或交期保证。
- 已审核且事实未变化的正文与翻译直接复用；只处理本轮变化的模块。

## 2. 准备 Banner 和 LOGO

- **图片岗位强制分工（2026-12-13 邹总确认）**：网上素材搜索、下载、识图分类、清理处理、图片生成、英文 SEO 命名、图库整理和联系表制作，一律打包交给豆包图片 AI 员工及其自动任务脚本；主会话不得逐张承担常规图片工作，只负责标准、来源／授权边界、质量抽检、异常复核与最终发布。
- 任务脚本负责联网下载、批量落盘、断点续跑、哈希和成本记录；已确认素材直接复用，不让豆包重复返工。豆包不得猜画 LOGO、虚构来源或改变产品关键几何。
- 先核源真实 LOGO：保存品牌官方名称、来源 URL、核源日期和本地文件哈希。来源冲突时进入人工复核，不让图像模型猜画。
- Banner 为 1600 × 720；六语文字烧进图片，品牌名、LOGO、OEM 不翻译。
- 长文本按语义换行并检查边界，不遮机械或 LOGO，不加锦泰水印。
- 发布 1600／960 WebP＋1600 JPG，PNG 仅作工作母版；实际查看预览和边角清理痕迹。

## 3. 锁定英文母版

按顺序组织：

1. 应用 Banner；
2. 直接回答品牌、行业、产品和当前 OEM 范围；
3. 按真实维修位置／机型／零件功能快速选件；
4. OEM 总表；
5. 产品、采购证据与限制；
6. 采购前核对；
7. 3～5 条该品牌专属 FAQ；
8. 相关行业、产品系列和 OEM 内链。

证据充分时列来源及其证明边界；证据不足时明确限制并要求旧件、图纸、尺寸和机器资料，不伪造来源。

## 4. DeepSeek 翻译与缓存

- 只把新增英文正文交给 DeepSeek 翻译 AI 员工；已有合格译文和本地化 OEM 表格不重复翻译。
- 缓存键绑定英文母版 SHA-256、页面 ID 和目标语言。失败仅续跑缺失语言。
- 保留 Title、Meta description、H1 标签及所有链接目标、OEM、品牌和机型。
- 校验标题层级、列表、表格、FAQ 数量和固定实体；分别记录成功译文、失败尝试和缓存命中的 Token。

## 5. 构建与静态验收

每页必须具备唯一 H1、正确 HTML lang、本页 canonical、六语 hreflang＋x-default、对应页六语切换、本地化响应式 Banner，以及 CollectionPage、BreadcrumbList、ItemList、FAQPage。

FAQ 结构化数据必须与可见正文一致；无证据不得输出 Offer、价格、库存或认证。OEM 链接和逐语言状态必须与原表一致，sitemap 只更新目标 URL 的 lastmod。

运行通用验收器：

```bash
python scripts/validate_brand_page.py <html-file> --lang <en|de|es|fr|pt|ru> --url <canonical-url> [--oem-count 81]
```

六语全部通过后再进入发布。按用户要求可跳过隔离浏览器验收，但不能跳过静态门禁、备份和哈希一致性。

## 6. 发布与报告

- 只应用白名单文件；先备份 public 和 dist 的目标文件。
- 校验 candidate／public／dist 三方 SHA-256，并检查 public／dist 全树一致；部署期间不再改动目录。
- 使用现有系统 Node＋`scripts/wrangler.mjs deploy --config wrangler.json`，不打印凭据，不擅自 git commit／push。
- 发布后用 FetchURL 低频抽查代表页；403 或旧缓存可记录后用单次数值版本参数复查，不高频重试。
- 分开报告文件已部署、代表页可访问、搜索收录和 AI 引用；后两者未验证就不能宣称。

不主动写 `C:\site\项目交接.md`，交接按用户当次指示执行。
