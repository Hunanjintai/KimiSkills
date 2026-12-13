# OEM V3 验收与发布规程

## 当前实现参考

2026-12-14 的 V3 已验证实现位于任务工作区：

- 通用主模板：`v3_rollout_20261214/oem_v3_template/oem_v3_main.html.j2`
- 单页渲染器：`v3_rollout_20261214/oem_v3_template/render_oem_v3.py`
- 批量提取与渲染：`v3_rollout_20261214/build_v3_batch.py`
- 页面独立事实：`v3_rollout_20261214/oem_v3_data.json`
- 内部来源档案：`v3_rollout_20261214/internal_source_archive.json`
- 翻译员工与缓存：`v3_rollout_20261214/translate_v3.py`、`translation_cache/`
- 最终翻译与真实 Token：`v3_rollout_20261214/translations.json`、`translation_usage_summary.json`
- 静态门禁：`v3_rollout_20261214/validate_v3_batch.py`、`static_validation_result.json`
- 图片门禁：`v3_rollout_20261214/verify_media.py`、`media_validation_result.json`
- Edge 门禁：`v3_rollout_20261214/browser_gate.py`、`browser_validation_result.json`
- 生产同步：`v3_rollout_20261214/sync_production.py`、`verify_tree_sync.py`
- 部署：`v3_rollout_20261214/deploy_release.py`、`cloudflare_deployment_result.json`

用于新候选时，先建立该 OEM 自己的数据记录。不得把 72090187 或 AT203998 的适配、交叉号、图片、相关零件或文案硬编码给其他 OEM。

## 验收顺序

1. 核对英文母版、六语翻译完整性、OEM 规范大小写和真实 Token；母版未变时复用缓存，事实修正后只重跑受影响内容。
2. 静态检查 title、完整 description、H1、canonical、7 个 alternate、Open Graph、稳定锚点、图片、表单、12 个分类链接和 `data-standard="oem-page-v3"`。
3. 核对每页适配、交叉号和相关零件只来自当前 OEM；无交叉号资料时不生成模块。
4. 确认 `reference-dimensions`、`pre-order-checks`、`sources`、`.oem-related-note`、可见复核日期、来源访问日期、`footer .bot` 和 JSON-LD citation 无残留；内部来源档案存在。
5. 解析唯一 JSON-LD，确认 WebPage、Product、BreadcrumbList 关联，description 一致，制造商与中国原产国正确，无 offers、aggregateRating、FAQPage。
6. 用图像库检查 JPEG、600／1200 WebP 和 AVIF；浏览器检查图片实际加载、currentSrc 和资源请求。
7. 用真实 Edge 跑代表页六语×桌面 1366×900／手机 390×844，检查 HTTP、控制台、本地资源、表单和横向溢出。用户免独立隔离验收时，可把本步骤作为发布前必要门禁，不另建隔离环境。
8. 任一门禁未通过，不进入生产。

## 发布顺序

1. 保存生产基线、生成结果及哈希。发布前复制当前生产目标到工作区，再与基线比较；未知并发改动必须停止覆盖。
2. 备份生产目标到工作区，仅同步批准页面和图片，逐文件计算 SHA256。
3. 执行 `C:\site\scripts\sync_dist.sh`，再核对 public／dist 哈希一致。
4. 无 URL 增减不顺手重写 sitemap 或无关文件；有真实 URL 变化时才更新 sitemap。
5. 使用系统 Node 和既有 Cloudflare 配置：

```bash
cd C:/site
"C:/Program Files/nodejs/node.exe" scripts/wrangler.mjs deploy --config wrangler.json
```

凭据从既有配置注入子进程，不打印。保存上传文件数、退出码和 Current Version ID。

6. 用 FetchURL 带版本参数低频抽查新正文。WAF 403 时停止高频重试并如实记录；外部图片代理 URL 不能证明生产 AVIF 的线上加载，AVIF 实际选择以浏览器门禁和部署哈希为准。

## 已验证基线：2026-12-14 OEM V3

- 范围：11 个 OEM、66 个六语 HTML；显示 OEM 大小写已修正，公共 URL slug 未改变。
- 72090187 的完整适配、交叉号与相关零件已同步到六语；其他 OEM 不复制这些专属事实。
- DeepSeek `deepseek-flash` 两轮实际用于最终页面的翻译合计 164,126 Token，其中 prompt 37,360、completion 126,766、prompt cache hit 4,992；数据来自 API usage，不是估算。
- 66 页静态门禁共 3,509 项通过；55 个图片文件检查通过。
- 真实 Edge 代表页六语及 AT203998 英文双视口共 14 项通过，无独立隔离验收、无真实询盘提交。
- public／dist 共 132 个目标文件 SHA-256 核验通过。
- Cloudflare 上传 66 个文件，Version ID：`c820f2b1-a5e5-4f0f-a2b5-40f280fe6a36`。
- 带版本参数的 FetchURL 已确认英文／俄文 72090187 和英文 AT203998 显示 V3 首屏、供货路线、适配与材料尺寸联系句。

## 历史基线

- 2026-12-13 简版咨询句：66 页静态检查与 12 次 Edge 验收通过，Cloudflare Version ID `54e247ed-9688-4ffa-9e87-60c7a30645db`。该基线已被 V3 取代，不再恢复公开来源和旧空字段说明。
- 2026-12-12 AT203998：六语静态与 12 次 Edge 验收通过，Version ID `b9400cf9-226c-4cbc-b82d-d0f28676a85f`。历史数据仅用于追溯，不作为 V3 当前模块标准。

## 交接与持续监测

按邹总明确指示追加 `C:\site\项目交接.md`；未指示时不主动写。交接内容包括改动范围、翻译提供方与 Token、图片记录、验收数量、哈希门禁、部署 Version ID、线上读取结果、未实施项和回滚备份。

持续分平台监测精确 URL 收录与查询，区分搜索／AI 爬虫，保存固定问题的 AI 答案与日期，以有效询盘决定扩展。不得把一次性部署写成这些监测已经完成。
