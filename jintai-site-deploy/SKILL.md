---
name: jintai-site-deploy
description: 从 Windows 服务器构建并部署锦泰官网 hunanjintai.com 到 Cloudflare Workers。用于产品页、新闻、翻译及 SEO/GEO 更新发布，新服务器首次部署和 wrangler 部署故障排查；包含锁定版本、资产上限补丁及线上验证流程。
---

# jintai-site-deploy

一句话说明：锦泰官网（hunanjintai.com，3.4 万静态文件）从服务器构建并部署到 Cloudflare Workers 的标准发布管线。

## 适用场景 / 触发条件

- 网站内容更新后要发布上线（产品页、新闻、翻译、SEO/GEO 改动）
- 换了新服务器后首次部署
- 部署报错排查（wrangler 版本、资产上限、入口缺失）
- 实战验证：2026-12-04 香港服务器首部署，32,707 文件 3.5 分钟传完

## 标准操作流程

```bash
cd /c/site
git add -A 2>warnings.log && git commit -m "<说明>" && git push origin main
bash scripts/sync_dist.sh          # public/ → dist/（robocopy /MIR）+ 补回根首页
CLOUDFLARE_API_TOKEN=<见 data/deploy_task.bat> \
CLOUDFLARE_ACCOUNT_ID=da1860dd7c9ba2ccf9cfb5c4c01a9a1b \
"/c/Program Files/nodejs/node.exe" scripts/wrangler.mjs deploy --config wrangler.json
```

1. 提交推送（git add 用 `2>warnings.log` 吞 CRLF 警告）。
2. `sync_dist.sh` 同步 dist。
3. 部署：**系统 Node v22**（`C:\Program Files\nodejs\node.exe`）跑 wrapper，必须带 `--config wrangler.json`。
4. 后台跑 + 日志落盘（正常 3-25 分钟，香港端快）；完成自动通知，别轮询。
5. 验证：FetchURL 低频抽查线上 HTML 页面（见坑 3）。
6. 交接文档追加发布记录（提交号、版本 ID、验证结果）。

**重装 wrangler 后必做**：`python scripts/patch_wrangler.py`（放宽资产上限补丁，已入库）。

## 踩坑记录与注意事项

1. **运行时自带 node 不能跑 deploy**：Kimi 运行时捆绑的 node v24 spawn 子进程 argv0 处理不同，wrapper 失效报 "Unknown arguments"。正确做法：用系统 Node v22 全路径调用。
2. **wrangler 版本必须锁 3.80.5**（package.json 已锁）：3.114.17 拒绝数组版 `run_worker_first`，且客户端强制 20,000 资产上限（本站 3.4 万文件直接拒）。3.80.5 会把 run_worker_first 当未知字段静默忽略——无碍，worker.js 对非 /api/inquiry-mail 请求一律 `env.ASSETS.fetch` 直通。
3. **3.80.5 不自动发现 wrangler.json**：不带 `--config` 报 "Missing entry-point"（它只自动找 wrangler.toml）。
4. **2 万资产上限是客户端自检**：`MAX_ASSET_COUNT = 2e4` 写死在 cli.js，Cloudflare 服务端实际接受 3.2 万+。补丁脚本 `scripts/patch_wrangler.py` 已入库；node_modules 不入库，npm 重装 wrangler 后必须重跑补丁。
5. **线上验证别用本机 curl**：Cloudflare WAF 拦服务器直连和高频抓取（403，连续请求升级整 IP 封禁）。用 FetchURL 低频抽查，返回正文即 200；CSS/JS 资产被拦属既有反爬行为，真实访客不受影响。
6. **GitHub→Pages 构建失败属预期**（Pages 上限 2 万文件），push main 仅作备份，别拿 Pages 状态判断上线。
7. **部署期间勿改 public/**：sync_dist 完成后 wrangler 还在传，此时改文件会造成半新半旧混合状态。

## 输出格式要求

- 部署成功标志：日志出现 `Current Version ID:` + `EXIT=0`。
- 交接文档记录格式：`## 日期时间 标题` + 提交号 + 版本 ID + 验证结果。
- 发布后回复邹总只需：版本号、耗时、验证结论，不贴日志全文。

## 更新记录

- 2026-12-04 v1：香港端首部署实战（三连坑：node 版本/wrangler 锁版/--config + 资产补丁）。

## 更新记录

- 2026-12-04：www 镜像站已拆分为独立跳转 Worker `hunanjintai-www-redirect`（C:\site\www-redirect\，全站 301 → apex）。主 wrangler.json 只保留 apex 路由，**不要再加回 www 路由**；若需重部署跳转 Worker，必须先部署主站再部署它，否则路由冲突。静态资产不经主 worker.js，任何"全站跳转/拦截"类需求都不能写进主 worker.js，要用独立 Worker 或 Cloudflare 规则（API token 无 Rulesets/Page Rules 权限）。
- 2026-12-21：补充静态旧链接 301 变 307 实测——wrangler 锁 3.80.5 时静态资产层 html_handling 先于 worker，run_worker_first 被忽略、API token 无 Rulesets/Page Rules；旧 .html 期望 301 实测为 307（Location 保留 query 与子路径）时，接受并记录，保留 dormant 跳转代码，不为小收益改 html_handling 或升级 wrangler；任何旧 URL 状态码/跳转变化必须实测后再定性。
- 2026-12-21：`public/_redirects` 对 Workers 静态资产不生效，通配旧路径（如 `/xx/applications/*`）需在 Cloudflare 后台建 Single Redirects（API token 无 Rulesets 权限时人工配置并线上逐语验证 301）；`worker.js` 的精确 301 只在请求无同名静态资产命中时执行，旧 `.html` 要 301 必须先删除 public/dist 旧文件，否则平台静态层先返回 307；部署验收要记录 `Current Version ID`、`EXIT=0`、Uploaded 数并逐语抽查线上新 URL/旧 URL/静态资源/JSON-LD。
