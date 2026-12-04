---
name: skill-sync
description: 双向同步 Kimi 技能——本机 Work 技能目录 ↔ 网页版 Kimi 账号技能库（Chat/Claw/其他 Work 共用）。用于：每次生成/更新自建技能后当场立即上传（事件驱动，无定时轮询）；或用户说"同步技能""把技能传到网页版""从网页版拉技能""网页版入库"时。触发词：技能同步、skill sync、技能入库、网页版技能。
---

# skill-sync：技能双向同步（Work ↔ 网页版）

## ① 一句话说明

在本机 Work 技能目录与网页版 Kimi 账号技能库之间双向同步自建技能：本机新增/更新的技能经 GitHub 公开仓库推送到网页版入库（上行）；网页版新增/更新的技能下载解压到本机技能目录（下行）。让 Chat、Claw、各台 Work 机器共用同一套技能。

## ② 适用场景 / 触发条件

- **上行事件驱动**：每次在本机会话中生成或更新自建技能（如项目收尾沉淀技能）后，**当场立即执行上行**（推 GitHub + 网页版入库），不等任何定时任务；
- **对称自动安装**：每次被唤起处理工作时，先检查微云归档目录是否有本机未安装或更新的自建技能（办公电脑生成后经微云同步至此），有则复制进本机技能目录并汇报"已安装/更新技能 X"；若该技能尚未出现在云端技能库，同时执行上行；
- **下行按需**：用户在网页版/移动端新建技能后，用户说"同步技能"时执行下行；
- 无定时轮询：没有新技能时本技能不产生任何动作和消耗。

同步范围只含**自建技能**（"我创建的"），官方技能与商店添加的技能不处理。

## ③ 标准操作流程

### 关键路径

- 本机技能目录：`C:\Users\administrator\AppData\Roaming\kimi-desktop\daimon-share\daimon\skills\`（丢含 SKILL.md 的文件夹即生效，无需改配置）
- 微云归档目录：`C:\微云同步助手\857256227\KIMI共享\KimiSkills\`（办公电脑侧路径以其本机微云同步目录为准，**不是固定的 D:\KimiSkills**；定位方法见归档目录下《办公电脑安装说明》第零步）
- 官方内置技能清单见 skills 目录下 `.daimon-managed-builtin-skills.json`，同步时排除
- 同步日志：`skills\skill-sync-log.json`（每次运行追加 lastRun/uploaded/downloaded/skipped/errors）

### 上行（本机 → 网页版，经 GitHub URL 通道）

1. 扫描本机技能目录与微云归档目录，排除内置技能；与日志中的哈希对比，找出新增/更新的技能。
2. 推送到公开仓库（本地克隆在 `C:\KimiData\KimiSkills-repo`，remote 为 `git@github-kimiskills:Hunanjintai/KimiSkills.git`，专用部署密钥见④）：`git -C C:\KimiData\KimiSkills-repo add <技能名>/ && git commit && git push`。仓库未配置时跳过上行并记录。
3. 用 kimi-webbridge 打开 `https://www.kimi.com` 对话，发送「从 https://github.com/<owner>/KimiSkills 安装技能 <技能名>」。
4. 打开 `https://www.kimi.com/skills`，用 evaluate 检查出现该技能卡片（`textContent.includes('<技能名>')` 且含"我创建的"），成功写入日志 uploaded，失败写入 errors 并汇报。

### 下行（网页版 → 本机，下载通道）

1. 用 kimi-webbridge 打开 `https://www.kimi.com/skills`，读取"我创建的"技能列表（名称 + 版本号 V1/V2…）。
2. 与本机技能目录对比，找出云端新增或版本更新的技能。
3. 点开技能卡片详情 → 卡片"更多"按钮（class `skill-more-btn`）→ 菜单"下载"（见④坑点：菜单要用 evaluate 定位 `span.kimi-menu-item-text`），zip 会下载到 `C:\Users\administrator\Downloads\`。
4. 取 Downloads 中最新的 `<技能名>.zip`，解压到本机技能目录 `<name>\`；校验 SKILL.md frontmatter 的 name 与目录名一致，不一致按云端为准重命名并记日志。
5. 同时复制一份到微云归档目录，保持各端一致。
6. 写入日志 downloaded；运行结束用一句话汇报（新增 N 个、更新 N 个、跳过 N 个、错误 N 个）。

### 删除策略

云端/本机任一侧的删除默认**只记录不执行**，在汇报中提示用户确认后再处理。绝不自动双向删除。

## ④ 踩坑记录与注意事项（2026-12-04 实测）

| 坑 | 当时错在哪 | 正确做法 |
|---|---|---|
| 网页端找上传入口 | "自定义技能"菜单只有"Office 文档转技能"和"与 Kimi 对话创建技能"，不收成品 SKILL.md/zip | 上行只走 GitHub URL 安装通道 |
| 卡片菜单抓不到 | `skill-more-btn` 点开菜单后，a11y snapshot 里 `role:menu` 不出现（portal 渲染） | 用 evaluate 查 `span.kimi-menu-item-text`（文本：编辑/下载/删除），对父级 dispatch pointerdown/mousedown/pointerup/mouseup/click 完整事件序列 |
| 删除没生效 | 点菜单项后任务卡片仍在 | 有二次确认弹窗，需再点红色"删除"按钮才算完成 |
| 菜单时开时关 | 详情面板（遮罩）开着时点卡片菜单无效 | 先 Escape 关掉详情面板再操作列表菜单 |
| deploy key 推不动新仓库 | 服务器密钥是 hunanjintai-site 的部署密钥，只能推该仓库；GitHub 部署密钥不能跨仓库复用 | 每个仓库配专用密钥：技能仓库用 `~/.ssh/id_ed25519_kimiskills`，经 `~/.ssh/config` 的 `github-kimiskills` 别名（HostName ssh.github.com:443）走 SSH；仓库 remote 写成 `git@github-kimiskills:Hunanjintai/KimiSkills.git` |
| Windows webbridge 中文参数 | Git Bash 内联 JSON 中文会乱码 | 每个请求写唯一文件名的 JSON 文件，用 `curl.exe --data-binary @file` POST |
| 找下载文件 | 下载 zip 无回调 | 按修改时间排 Downloads，取最新的 `<技能名>.zip` |
| 错配技能同步 | 云端曾有 name=weekly-report 但内容是 oem-data-harvest 的错配技能 | 解压后校验 frontmatter name，错配的跳过并告警 |
| 云端卡片描述残留 | 删除错配技能后重装，技能卡片仍显示 V1 的旧描述（服务端保留首版元数据）；网页端"编辑"入口走 skill-creator 对话流，技能文件只读无法原位修改 | 卡片描述≠技能内容，验证一律下载 zip 看 SKILL.md 实际内容；显示描述无法从我们这边改，属平台行为 |

## ⑤ 输出格式要求

- 日志文件 `skill-sync-log.json`：`{"lastRun":"ISO时间","uploaded":[],"downloaded":[],"skipped":[],"errors":[]}`，覆盖写。
- 每次运行汇报一句话格式：`同步完成：上行 N 个（名字列表），下行 N 个，跳过 N 个，错误 N 个。` 有错误时逐条说明原因和建议动作。
- 遇到"删除分歧""错配 name"等需人工决策的情况，只汇报不动手。
