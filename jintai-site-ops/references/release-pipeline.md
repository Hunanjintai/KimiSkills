# 发布管线（以 DEPLOYMENT_PROTOCOL.md 为准）与坑清单

## 生产部署（唯一受支持路径）

```
cd C:\site
bash scripts/sync_dist.sh          # robocopy public/ → dist/ 镜像 + 补回根 index.html
CLOUDFLARE_API_TOKEN=<deploy_task.bat 里的 token> CLOUDFLARE_ACCOUNT_ID=da1860dd7c9ba2ccf9cfb5c4c01a9a1b \
  node scripts/wrangler.mjs deploy
```

- 生产是 **Cloudflare Worker + ASSETS**（wrangler.json：routes hunanjintai.com/*，assets=./dist，/api/inquiry-mail 走 worker.js）。
- 凭据固定从 `data/deploy_task.bat` 取。
- wrangler.mjs 是包装器：本机 node 实际是 Kimi.exe，用 argv0:'node' 规避 yargs hideBin 误判。

## GitHub→Pages 自动构建失败属预期

Pages 硬性限制单次部署最多 20,000 文件，本站 34,700+ 超限，Pages build 必然 failure（DEPLOYMENT_PROTOCOL.md 第 78-85 行）。push main 只是备份/触发器，Pages 项目不承载生产域名。**不要**用 release_site.py 的 Pages 等待流程判断上线成败（2026-12-03 P3 曾误判为失败）。

## 坑

| 坑 | 症状 | 处理 |
|---|---|---|
| `.git/index.lock` 残留 | "Another git process seems to be running" | 确认无 git 进程后 `rm C:\site\.git\index.lock` |
| 后台任务被 TaskStop | 进程被连杀，半个 add 状态 | 重新 add+commit 即可 |
| CRLF 警告刷屏 | git add 输出 MB 级警告 | `git add -A 2>warnings.log` |
| bash 反斜杠路径 | `--dir public\en` 匹配 0 文件 | 用 `public/en` |
| 前台 300s 超时 | 自动转后台 | 长操作直接 run_in_background + 长 timeout |
| git push Broken pipe | ssh.github.com 中途断开 | 直接重试即可（网络抖动） |
| worktree 残留 | C:\site-releases\<ts>-* 未清理 | git worktree remove --force + prune |

## 发布后验证

**不要用本机 curl 测线上**：Cloudflare WAF 会拦服务器直连和高频抓取（403 block 页，连续请求升级成整 IP 临时封禁）。CSS/JS 资产被拦属部署前已有的反爬行为，真实访客不受影响。

正确姿势（2026-12-03 实测）：

- FetchURL 低频抽查 HTML 页面：返回完整正文即 200 正常。
- 资产文件（/assets/*.css|js）无法从外部工具验证，以 wrangler 日志「Success! Uploaded N files」+ 版本号为准。
- 误报教训：部署后 curl 全 403 曾险些误判为部署失败——先对比旧版页面是否同样引用 /assets/*.css（git show 上一版本），一样即 WAF 老行为，不是新故障。

## 交接文档

每轮改动 append `C:\site\项目交接.md`：日期时间 + 改动要点 + 验证结果 + commit。
