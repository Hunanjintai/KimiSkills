---
name: kimi-server-migration
description: 将 Kimi Work 桌面端的对话历史、定时任务、记忆、技能和工作区完整迁移到另一台 Windows 服务器。用于更换或扩容服务器、灾备恢复、双机切换和主备角色调整；包含合并式安装、凭据保留和防双跑切换流程。
---

# kimi-server-migration

一句话说明：把 Kimi Work 桌面端整体迁移到另一台 Windows 服务器（对话历史、定时任务、记忆、技能、工作区完整搬家，云端会话无缝接管）。

## 适用场景 / 触发条件

- 更换服务器、服务器扩容迁移、异地机房调整
- 灾备恢复（原机故障，需在新机重建工作环境）
- 双机切换、主备角色调整
- 实战验证：2026-12-04 广州 → 香港（43.161.206.249），全程无停机，用户在新机对话里发消息即完成接管

## 标准操作流程

### 1. 源机打包（只带数据，不带运行时）

| 内容 | 源路径（`daimon-share\daimon` 下） | 必带 |
|---|---|---|
| 定时任务/记忆/蓝图 | `agents\` | ✅ |
| 技能 | `skills\` | ✅ |
| 全部对话历史 | `runtime\kimi-code\home\sessions\` + `session_index.jsonl` | ✅ |
| 配置 | `config.json`、`runtime\kimi-code\home\config.toml`、`projects.json` | ✅ |
| Python/kimi-code 运行时、插件、缓存、索引 | `runtime\python`、`runtime\kimi-code`（除 home\sessions）、`plugin-packages`、`cache` | ❌ 新机自带 |

- 打包排除：`*.lock`、`runner.lock`；Windows 长路径文件（file-history、tool-results）zip 会跳过，无关紧要。
- 任务工作区（如 `C:\KimiData\kimi\tasks\...`）单独打包，排除安装包与压缩包自身。
- 项目本地状态（如 `C:\site` 里被 gitignore 的凭据/交接文档/缓存）用 `git -c core.quotepath=false status --porcelain --ignored` 枚举补传。

### 2. 传输

SFTP（paramiko）即可。跨机房带宽约 0.2-0.7 MB/s，几百 MB 要有耐心；别并行传多个大包（抢带宽更慢）。

### 3. 新机安装：合并式（关键，不要整目录替换）

1. 新机先装好 Kimi 桌面端并登录一次（生成自己的运行时与凭据）。
2. 停新机 Kimi：`taskkill /F /IM Kimi.exe` + `kimi-webbridge.exe`。
3. 新机 `daimon-share` 整体改名备份（`daimon-share.fresh-时间戳`）。
4. 重建 `daimon-share\daimon`，先从备份 robocopy 回：`runtime`、`plugin-packages`、`releases`，及根级小文件 `.kimi-provisioned`、`.rehomed`、`kimi-code-key.json`、`byok-providers.json`、`provision.log`。
5. 再解压迁移包覆盖（sessions/config.toml/projects.json 盖掉新机全新文件；device_id 不在包里所以保留）。
6. `config.json` 合并：**保留新机 credentials 块**（设备绑定 token），其余字段用源机的。
7. 解压工作区与项目本地状态。
8. 验证六件：automations / memory / skills / sessions / 双运行时目录。

### 4. 切换顺序（防双跑）

1. 打包**当时**定时任务须为 enabled（迁移包里保持 enabled）。
2. 安装完成后：源机 `AutomationControl` 全部 disable；有正在跑的长任务先 cancel（缓存类任务确认状态文件已同步）。
3. 会话 wire.jsonl 是 append-only：打包后对话还在写，用 SFTP 追加模式（`'ab'`）按远端文件大小 seek 补差，校验大小一致。
4. 新机拉起 Kimi：SSH 里 `schtasks /create /tn KimiTemp /sc once /st 00:00 /it /tr "Kimi.exe路径"` + `schtasks /run`，可在用户 RDP 会话里拉起 GUI。
5. 用户在新机对话里发一条消息 → 云端会话路由到新机运行时 → 接管完成（自证：hostname 变化、daimon-bundle 路径出现）。
6. 用户退出源机 Kimi；源机降级备份。

## 踩坑记录与注意事项

1. **新机 Python 在 `daimon-bundle` 而非 `daimon-share`**：且 pip 装的包（paramiko 等）运行环境刷新后会丢。用前 `import` 检查，缺了重装。
2. **整目录替换会丢新机 provision 标记与 device_id**，可能触发重新 provisioning 覆盖数据——必须合并式安装。
3. **config.json 的 credentials 含 device_id 绑定 token**：直接覆盖会把两台机器顶成同一设备互相挤下线，务必保留新机的。
4. **gitignore 的本地文件最易漏**：交接文档、API 凭据、缓存文件不随 git clone 走，必须单独枚举打包。
5. **SSH 执行 Windows 命令中文输出乱码**（GBK）：不影响执行，看关键字判断即可。
6. **SSH 里直接 Start-Process 拉不起用户会话的 GUI**：要用 `schtasks /it`。
7. **切换瞬间运行中的工具调用会被打断**（表现为 "Tool execution was interrupted"）：属正常现象，新机接管后重跑即可。

## 输出格式要求

- 迁移完成后在交接文档追加记录：迁移内容清单、验证结果、切换时间、源机去向。
- 向各端 Kimi 发通知（共享同步目录放通知 md + 云端会话可见）：新主端、定时任务归属、旧机角色。
- 迁移经验回填本 SKILL.md「更新记录」。

## 更新记录

- 2026-12-04 v1：广州→香港实战首版（含防双跑切换顺序、合并式安装、七条坑）。
