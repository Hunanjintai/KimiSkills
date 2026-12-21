---
name: jintai-site-ops
description: 锦泰外贸官网（hunanjintai.com，C:\site 静态站，public/ 约 3.5 万文件、6 语种）的运维与性能优化。用于：全站体检（体积/重复/内联代码审计）、内联 CSS/JS 外置提取、重复与垃圾媒体文件清理、图片优化建议、发布上线（git → GitHub main 备份 + sync_dist.sh + wrangler deploy 生产部署）、线上验证。触发场景：网站变慢/体积审计、删代码瘦身、删重复文件、清理乱码文件、发布网站、Cloudflare Worker/Wrangler 部署排错、线上访问 403 排查。
---

# 锦泰网站运维（hunanjintai.com）

站点结构：`C:\site`（git 仓库）→ `public/` 为线上内容（6 语种 en/de/es/fr/pt/ru 结构同构，约 32,760 HTML + assets + d/ 媒体库）。发布：`public/` + 根 `index.html` → `dist/` → `node scripts/wrangler.mjs deploy`（Cloudflare Worker + ASSETS 生产部署）；push GitHub main 仅作备份。

## 原则

- 只体检不动手：任何优化先出报告，等邹总批准再执行。
- 功能一个不能少：删体积≠删页面；6 语种页面就是功能本身。
- 每轮改动 append 到 `C:\site\项目交接.md`（格式：`## 日期时间 标题` + 要点）。

## 体检（audit）

运行 `scripts/site_audit.py`（本 skill 附带），输出 JSON：文件类型分布、最大文件、图片清单、核心目录（en/assets/products/news/d/application）内联 CSS/JS 块 md5 去重计数、外部引用 top、最重页面。其余语种按 en 比例推算，不全扫（3.5 万文件全量正则扫描会超时）。

关键经验值（2026-12-03 基线）：总 645.8 MB；HTML 379 MB；图片 230 MB（PNG 90 MB 基本未压缩，WebP 仅 1 MB）；内联重复折算 60~80 MB。

## 内联 CSS/JS 外置（瘦身主力）

管线脚本：`C:\site\scripts\extract_inline.py`（幂等，勿移到别处）。

```
python C:\site\scripts\extract_inline.py --dry-run          # 先试运行看计数
python C:\site\scripts\extract_inline.py                    # 正式改写
```

- 机制：精确字符串匹配删高频内联块（langs 下拉样式/脚本、faq 样式、spec 表格样式、web3forms rf()），在 `</head>` 前插入 `assets/inline-common.css/js?v=YYYYMMDD` 引用。插在 site.css 之后保持级联。
- 冲突检查：合并变体前逐规则比对（如 spec-tbl 的 `th{width:190px}` 变体冲突），有冲突的变体跳过不外置。
- 验证：改写后复跑 --dry-run 应为 changed=0；随机抽查几百页「有 details.langs 必有外链 link」。
- 生成器会重新引入内联块——**任何 gen_*.py 批量生成后必须重跑 extract_inline.py**。

## 重复/垃圾媒体清理

运行 `scripts/p2_scan.py`（本 skill 附带）→ `p2_plan.json`：

- 逐字节 md5 重复文件：`abs_refs=0` 直接删；`abs_refs>0` 先把 HTML 引用重写到 canonical 路径再删。
- 乱码文件名（含 `` ` ``、`$`、`[`）：`abs_refs` 与 `base_refs` 均 0 才删。
- basename 匹配只作辅助，删除决策以绝对路径 `/d/pic/x.png` 引用为准。

## 发布

```
cd C:\site
bash scripts/sync_dist.sh
CLOUDFLARE_API_TOKEN=<data/deploy_task.bat 里的 token> CLOUDFLARE_ACCOUNT_ID=da1860dd7c9ba2ccf9cfb5c4c01a9a1b node scripts/wrangler.mjs deploy --config wrangler.json
```

生产是 Cloudflare Worker + ASSETS（dist/）。**GitHub→Pages 构建失败属预期**（Pages 上限 2 万文件，本站 3.4 万超限），push main 仅作备份，不要用 Pages 部署状态判断上线。发布后验证线上（见坑 #6）。

详细管线与坑清单见 [references/release-pipeline.md](references/release-pipeline.md)。

## 高频坑（今日实战）

1. **不要 TaskStop 还在运行的 bash 任务**——会连进程一起杀；被杀的 git 会留下 `.git/index.lock`（手动删除后重试）。
2. 3 万+文件的 `git add` 会把 CRLF 警告刷爆输出——`2>warnings.log` 重定向。
3. bash 吃掉未加引号 Windows 路径的反斜杠（`public\en`→`publicen`）——传参用正斜杠 `public/en`，`cd` 也要加引号或正斜杠。
4. 前台 Bash 默认 300s 超时会被自动转后台；超过 5 分钟的操作一开始就 `run_in_background=true` + 长 timeout。
5. 长操作完成会收到自动通知，不要轮询 TaskOutput 刷日志。
6. **线上验证别用本机 curl**（2026-12-03 实测）：hunanjintai.com 的 Cloudflare WAF 会拦服务器直连和高频抓取（403 "Sorry, you have been blocked"，连续请求会升级成整 IP 临时封禁）。正确姿势：FetchURL 低频抽查 HTML 页面（返回正文即 200）；CSS/JS 资产被 WAF 拦属部署前就有的反爬行为（旧版页面同样引用 `/assets/*.css`），真实访客不受影响，不要因此误判部署失败。
7. **部署期间勿改 public/**：sync_dist.sh 已把 dist 同步完后，再改 public 会造出「半新半旧」混合状态。批量改写（如 p2_apply.py）必须等上一次 wrangler deploy 结束后再跑。
8. **生成器会覆盖手工改动**（2026-12-04 实测）：scripts/generate.py 每次运行全量重写 robots.txt/sitemap.xml/语言索引页——曾把 robots.txt 里「屏蔽百度/360/搜狗等国内爬虫（保护 OEM 库）」的规则冲掉。任何对这类文件的修改必须改进生成器源头，不能改 public/ 成品；生成后 diff 检查「本次没打算动的文件」是否被顺带改写。
9. **微云只有「同步助手」能同步**（2026-12-04 实测）：新版 WeiyunApp 5.x 客户端无文件夹同步功能（代码里无同步模块），必须用「微云同步助手」；装好后务必第一时间设「选择性同步」只勾 KIMI共享，否则全云端几万个文件会灌满服务器系统盘（广州 C 盘仅剩 13G）。同步状态可查 `.resona\<uin>\weiyun.file.<uin>.v30.db` 的 table_file/table_dir。
10. **ToDesk/向日葵官网 CDN 对云服务器 IP 有验证码墙**（EdgeOne，解 JS 挑战后会升级真人验证码），无人值守装不了；微软 RDP 是服务器远程首选通道。
11. **Kimi 运行时整体迁机方法**（2026-12-04 广州→香港实测）：打包 `daimon-share\daimon` 下的 agents（定时任务+记忆+蓝图）、skills、sessions（对话历史）、config.json，SFTP 到新机 → taskkill 新机 Kimi → **合并式安装**：新机自身 runtime/（Python+kimi-code 二进制+插件）、device_id、kimi-code-key.json、.kimi-provisioned 全部保留，只覆盖上面四类数据；config.json 保留新机 credentials 块、其余用旧机的。换机前在旧机 AutomationControl disable 全部定时任务防双跑（打包要在 disable 之前做，保证新机是 enabled）。会话 wire.jsonl 是 append-only，补差只需按远端大小 seek 后追加。GUI 可用 `schtasks /create /it /ru Administrator` + `/run` 远程拉起到用户 RDP 会话。
12. **git 未跟踪的本地状态最易漏**：`项目交接.md`、scripts/ 下各 API 凭据（baidu_fanyi/tencent_tmt/mail/cf_deploy/cos_config）、i18n-cache 之类被 .gitignore 的文件不会随 git clone 走，迁机时必须用 `git -c core.quotepath=false status --porcelain --ignored` 枚举补传。
13. **wrangler 版本三连坑**（2026-12-04 香港首部署实测）：① 运行时自带 node v24 spawn 子进程 argv0 处理不同，deploy 必须用系统 Node（`C:\Program Files
odejs
ode.exe`）；② wrangler 3.114.17 拒绝数组版 run_worker_first 且客户端强制 2 万资产上限，本站 3.4 万文件必须回退 3.80.5（package.json 已锁）；③ 3.80.5 不自动发现 wrangler.json，deploy 必须带 `--config wrangler.json`；其客户端 MAX_ASSET_COUNT=2e4 自检需打补丁放宽（`python scripts/patch_wrangler.py`，服务端实测接受 3.2 万文件；npm 重装 wrangler 后必须重跑补丁）。3.80.5 会把 run_worker_first 当未知字段忽略——无碍：worker.js 对非 /api/inquiry-mail 一律 env.ASSETS.fetch 直通。

## 内容与 SEO 规则（2026-12-06 邹总确认）

### FAQ 与知识库口径：统一口径，文案各异
- **统一的是事实口径**：凡 daily20 知识库标【邹总已验证】的条目（如 FB090/092 不绝对化、低维护≠免维护、补脂遵整机厂维护表），所有页面、FAQ、客户回复必须一致，不得自相矛盾；对外内容只引用已验证条目。
- **禁止整段复制 FAQ 到多个品牌页**：页面骨架本就相似，FAQ 再雷同会被 Google 判近似重复，稀释收录配额；AI 搜索（GEO）也会跨页去重，十页同文只值一页。
- **正确做法**：每条 FAQ 落到具体品牌页时按该品牌真实元素定制改写——嵌入该品牌机型、铰点位置、工况、句式词汇重写；FAQ 条数按需裁剪（3~6 条高质量 > 8 条充数），只放该品牌买家最关心的问题。
- 背景认知：2023-08 起 Google 的 FAQ 富摘要基本只给政府/健康类权威站，FAQ schema 对普通商业站红利很小，靠内容质量不靠标记。

### 图片入库
- 别家水印/LOGO 必须处理干净才入库；自家 hunanjintai.com 水印暂不强制。
- 图片文件名=内容描述（OEM号+型号+产品名），alt 直接引用文件名；分类维度：产品图/应用工况图/背景图/生产工艺设备图。

## 2026-12-21 实战补充（踩坑 + 好方法）

- **搜索框/索引**：`scripts/site_search.py` 只跑 `index` 模式；全量模式会把通用搜索框注入页头、覆盖本地化搜索框（曾误跑，靠备份逐文件恢复后重跑 `index`）。改前备份 `public/*-search-index.json`（fr 无索引为既有状态）。
- **本地化页去重修复**：用 `edit` 精确删重复 search.js 标签/重复搜索框，不整页重生成；改后全站计数验证。同步检查生成器源头避免再生；用 `git diff --stat` 核对只动目标文件。
- **旧 URL / 重定向**：Cloudflare Workers 静态资产层先于 worker；`public/_redirects` 在本站不生效（`/xx/applications/*` 用 Cloudflare 后台 Single Redirects 或独立规则）；worker.js 精确 301 仅在无同名静态资产时生效——旧页 301 要删旧静态文件（`susan@slide-bearingcom.html` 实测成功）；旧 `.html` 因 `html_handling` 规范化先返回 307 时，保留 worker dormant 代码并按实测结果回执，不为小收益改 html_handling。
- **删旧页/建新页**：先 grep 全站旧 URL（public + dist + sitemap + llms + search-index），新增目录 URL 时旧 URL 逐一改新、sitemap 不双 URL、旧页加精确 301 并从 public/dist 删除；备份旧 html + hub + worker.js + sitemap/llms + 相关 dist + MANIFEST。
- **六语新内容验收清单**：h1=1、canonical 自指、hreflang 6+x-default=7、JSON-LD 合法（CollectionPage/BreadcrumbList/FAQPage）、无 Product/offers、hub 卡片、sitemap loc 数、llms 两文件、search index、内链 0 坏链、Banner 1600x720 六语加载；线上逐语抽验 + 旧 URL 状态码 + query 保留。
- **sitemap.xml**：生成器曾丢根首页/根 URL，修复后每次核对 loc 总数与新增页数一致；新页 lastmod 用当天日期。
- **备份/归档**：备份放工作区 `回滚备份\<批次>_<日期>\`，含 `MANIFEST`（文件名/大小/SHA256）；不把 `.git` 纳入；运维产物（跑批日志、seo-weekly、daily20、临时脚本）不放站点 git 跟踪，工作区归档 + `.gitignore`；凭据/密钥文件出仓库、轮换密钥。
- **提交卫生**：只暂存目标路径（`git add --pathspec-from-file` 列 UTF-8 清单，绝不用 `git add -A`）；提交后 `git status --porcelain` 应为 0；push 前核对 `HEAD=origin/main`；部署日志提取 `Current Version ID`、`EXIT=0`、Uploaded 数。
- **锁/回执**：`python scripts/site_ops.py acquire --owner 网站-2 --purpose ... --ttl-minutes N`，结束立即 release；回执必须记 commit、版本 ID、备份路径/文件数、本地与线上实测、锁释放；03 追加留痕并直推总控-2。
