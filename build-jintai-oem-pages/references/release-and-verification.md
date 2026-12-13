# 验收与发布规程

## 项目实现参考

当前已验证实现位于任务工作区：

- 生成器：`live_test/build_live_pages.py`
- 事实记录：`day2/oem_page_facts.json`
- 六语功能文案：`live_test/oem_standard_content.py`
- 翻译母版与任务：`live_test/oem_p1_translation_source.json`、`live_test/translate_oem_p1.py`
- 翻译结果及 Token：`live_test/oem_p1_translations.json`
- 图片生成：`live_test/build_p1_images.py`、`live_test/p1_image_manifest.json`
- 验收：`live_test/validate_oem_p1.py`、`live_test/p1_verification/verification.json`
- 发布门禁：`live_test/apply_oem_p1.py`、`live_test/p1_deployment_gate.py`
- 双路线六语母版与翻译：`supply_positioning_20261213/translation_source.json`、`supply_positioning_20261213/translate_supply_copy.py`、`supply_positioning_20261213/translations.json`
- 双路线实施与验收：`supply_positioning_20261213/apply_dual_supply.py`、`supply_positioning_20261213/validate_representative.py`、`supply_positioning_20261213/validate_full_candidate.py`
- 2026-12-13 简版咨询句实施：`oem_copy_simplification_20261213/translation_source.json`、`translations.json`、`apply_changes.py`
- 简版验收与发布：`oem_copy_simplification_20261213/validate_changes.py`、`verification/verification.json`、`production_sync_manifest.json`、`deploy_result.json`

这些文件包含 AT203998 的已验证实现。用于新候选时先去除候选专属分支和硬编码，不得把 AT203998 的事实、图片或文案复制给另一个 OEM。

## 验收顺序

1. 核对英文母版哈希、六语翻译完整性和真实 Token；母版未变时复用已完成语种。
2. 静态检查六语 HTML、title、H1、description、canonical、7 个 alternate、Open Graph、锚点、空白字段和内部来源日期；确认首屏为固定咨询句，`.oem-review-meta`、两处 `.oem-blank-note`、`.oem-source-date`、`footer .bot` 均无残留，来源链接、适配表、规格表和 JSON-LD 未被误改。
3. 解析唯一 JSON-LD，确认 `@graph` 恰含 WebPage、Product、BreadcrumbList 且 `@id` 互相关联；确认无 offers、aggregateRating、FAQPage。
4. 用图像库检查 JPEG、600／1200 WebP 和 AVIF 的格式及尺寸；用真实浏览器检查 `currentSrc` 和资源加载。
5. 跑六语×桌面 1366×900／手机 390×844，共 12 次真实 Edge；检查 HTTP、控制台、请求、表单、溢出，并人工查看英文双视口截图。
6. 未通过任一门禁，不进入生产。

## 发布顺序

1. 保存生成器、事实表、六语页面和共享 CSS 的上线前基线。
2. 目标文件若与基线及候选版本都不同，判定为并发改动并停止覆盖。
3. 备份生产目标后，仅同步批准的页面、CSS 和图片；逐文件计算 SHA256。
4. 执行 `C:\site\scripts\sync_dist.sh`，再核对 public／dist 哈希一致。
5. sitemap 无重复、无意外增减；只对实质修改且原本存在的规范 URL 更新 `lastmod`，无实质修改时保持 sitemap 哈希不变，不为旧覆盖缺口顺手新增 URL。
6. 使用系统 Node 和既有 Cloudflare 配置：

```bash
cd C:/site
"C:/Program Files/nodejs/node.exe" scripts/wrangler.mjs deploy --config wrangler.json
```

凭据从既有配置注入子进程，不打印。保存上传文件数、退出码和 Current Version ID。

7. 用 FetchURL 带版本参数低频抽查新正文。WAF 403 时停止高频重试并如实记录；外部图片代理 URL 不能证明生产 AVIF 的线上加载，AVIF 实际选择以本地浏览器验收和部署哈希为准。

## 已验证基线：AT203998

- 2026-12-12 使用 DeepSeek `deepseek-flash` 作为翻译 AI 员工，五语均通过字段、占位符和固定实体校验；实际合计 8,582 Token。
- 六语静态检查与 12 次真实 Edge 验收通过；英文桌面／手机截图人工复核正常。
- 生成 600／1200 WebP 与 AVIF；1200 WebP 为 47,238 字节，JPEG 原图保持 193,047 字节并作为回退。
- public／dist 门禁覆盖 6 个 HTML、1 个 CSS、4 个图片变体；sitemap 保持 32,810 URL 且哈希未变。
- Cloudflare 生产部署成功，Version ID：`b9400cf9-226c-4cbc-b82d-d0f28676a85f`。
- FetchURL 已读取到新首句、aftermarket 说明、来源访问日期和最近复核日期；未宣称线上 AVIF 浏览器复核。

## 已验证基线：2026-12-13 简版咨询句

- 66 个标准 OEM 六语页完成指定六项删改；五语由 DeepSeek `deepseek-flash` 翻译员工完成，实际合计 1,526 Token。
- 66 页静态检查与 12 次真实 Edge 验收通过，英文桌面／手机截图已人工查看。
- public／dist 共 132 个目标文件 SHA-256 核验通过；Cloudflare 上传 66 个文件，Version ID：`54e247ed-9688-4ffa-9e87-60c7a30645db`。
- 带版本参数的 FetchURL 已确认英文 `72090187` 页显示新咨询句，指定可见文字已删除且来源链接保留；无参数 URL 曾返回修改前缓存，不能据此判定部署失败。

## 交接与持续监测

按邹总明确指示追加 `C:\site\项目交接.md`；未指示时不主动写。交接内容包括改动范围、翻译提供方与 Token、图片记录、验收数量、哈希门禁、部署 Version ID、线上读取结果、未实施项和回滚备份。

P2 是持续工作：分平台看精确 URL 收录与查询，区分搜索／AI 爬虫，保存固定问题的 AI 答案与日期，以有效询盘决定扩展。不得把一次性部署写成这些监测已经完成。
