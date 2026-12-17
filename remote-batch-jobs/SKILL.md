---
name: remote-batch-jobs
description: 跳板机及远程 Linux／Windows Server 批量作业运维。用于 SSH 部署与长时任务、抓取监控、cron、SFTP、进程和日志检查，也用于 Windows OpenSSH 用户解析／只读网关、PowerShell 5.1 诊断、低权限任务清单、ACL、用户权利与计划任务服务化验收。触发词：跳板机、远程执行、SSH 批量、后台任务、定时抓取、服务器部署脚本、ga_init、sshd -T、schtasks 字段错位、PowerShell 子进程作用域、SeBatchLogonRight、RestartOnFailure、Set-ScheduledTask、UTF-8 BOM。
---

# remote-batch-jobs：远程批量作业

## ① 一句话说明

用 paramiko 在远程 Linux 服务器上可靠地部署、启动、监控长时批量任务（抓取/监控/定时作业），本地电脑可随时关机。

## ② 适用场景 / 触发条件

- 需要在跳板机/远程服务器跑长时脚本（收割、监控、批量处理）；
- 需要上传脚本、下载产物、检查进程与日志；
- 需要部署 cron 每日自动任务；
- 任务要求零模型 token、用户电脑可关机。

## ③ 标准操作流程

1. 连接：paramiko SSHClient + AutoAddPolicy，timeout=20；凭据从当次任务记录取，不硬编码进共享文档。
2. 环境探测：先跑 `which python3`、`ls venv/bin`、磁盘 `df -h`，确认解释器与依赖（系统 python 常缺 requests，用已有 venv）。
3. 上传：SFTP put 脚本到工作目录（如 /home/ubuntu/scrape/）。
4. 启动：`setsid nohup <python> script.py > log.log 2>&1 < /dev/null &`——setsid+nohup+三重定向，防止 SSH 断连杀进程、防止 exec_command 读超时。
5. 验证：另起连接 `pgrep -af script` + `tail log`，确认存活和首批产出，再向用户报告"已启动"。本地启动命令等待超时不等于远端未启动，先另起连接核实再决定是否处理，禁止盲目重复启动。进程预检避免命令行自匹配；疑似已运行时再用 `ps` 核对真实 PID、完整命令行和日志，确认未运行才启动。
6. 定时：cron 用"先过滤同名条目再追加"的方式写入，幂等可重复部署；日志输出到独立文件。
7. 产物：统一目录 + index.jsonl 索引（url/file/bytes/md5），便于增量与交接。
8. 收尾：报告实际状态（进程、产出数、下次自动运行时间），不报告未验证的"成功"。
9. 监控快照：每个数量同时记录采集时间、滑动窗口和计数口径。近 12 小时文件数会随窗口前移及新增产出变化，不把不同时间的快照直接相减当完成量，不手工凑数；在跑批次只报当前快照。相关进程先核对 PID、PPID 和完整命令行，Python 及其启动 shell 同时命中不等于重复任务。状态采集与 `df -h` 的磁盘值因口径／取整不同而不一致时，分别保留来源和原值，不强行统一。

## ③A Windows Server／OpenSSH 受控诊断（2026-12-16—17 实测）

> 用户名结论来自 Windows Server 2022、WORKGROUP 本机账号、OpenSSH 9.5p2。换主机或版本须重建矩阵，不直接套用本机用户名形式。

1. **先核对端点**：认证失败时比对客户端所见主机密钥指纹、服务器实际指纹、正确出口地址及服务端同窗日志；连错端点时不要改 authorized_keys、ACL 或重启服务，保持严格主机核验。
2. **建立解析矩阵**：分别测试裸用户、`.\用户`、`主机名\用户`，以及原配置、最小 `Match Group`、最小／完整 `Match User` 候选。遇到 `ga_init` 时保留每项 ExitCode、stderr 和配置副本；本机实测组 Match 会触发未限定用户解析问题，但最终形式以真实认证为准。
3. **原始证据先于表现层**：进程返回后立即保存 ExitCode、完整 stdout／stderr、开始／结束时间和单项 JSONL，再做截断、哈希或主报告。汇总至少包含计划数、有效进程结果数、错误数和候选门禁；全错误或无 ExitCode 不得标 `completed`。
4. **兼容 PowerShell 5.1**：不要把 `if` 直接放在 `[string](if ...)` 的普通括号位置，先独立计算变量再构造对象。`Get-Content -Raw` 等输出用于 JSON 前显式转为 `[string]`；原始输出独立写文件，主报告只放摘要和路径，并分别记录 convert／write。
5. **验收有效配置与真实登录**：`sshd -t` 只查语法；`sshd -T` 返回 0 仍可能未命中目标 Match。逐项断言完整 ForceCommand、publickey-only、密码／键盘交互关闭、转发／Tunnel／TTY 关闭和 AuthorizedKeysFile，再以隔离 sshd 回环及真实客户端验证允许项、拒绝项和管理员对照；任何单一路径都不能代替端到端验收。
6. **任务清单做语义验收**：详细 CSV 使用 `schtasks /Query /FO CSV /NH /V`，逐行检查名称、路径、execute、source，并与管理员参考集合交叉核对。`/V` 会按触发器产生重复路径，分别报告原生行数和唯一任务路径数。低权限结果是 ACL 过滤后的可见子集，缺任务不等于不存在；需要完整交接时提供带完整性标记的管理员只读快照，不为看齐清单提权。
7. **子进程不继承父端 `$script:` 作用域**：内嵌脚本用显式参数或字面量并拒绝 Null／空路径；以真实非管理员子进程做正反向回归，再运行目标账号的有效读／写／删验收。静态语法通过不能代替此步。
8. **ACL 以真实读回验收**：分别处理目录继承与既有文件显式权限；首次和重复初始化后实读清单、前置 JSON、制品及下一阶段所需的上阶段结果，核对哈希和清理结果。ACL 命令成功不等于后续流程可读。
9. **隔离结论不越界**：比较任务定义、服务配置、防火墙、持久 PATH、SSH／网关哈希和临时账号／目录／进程／监听的清理；未采集字段明确写“未比较”。隔离通过不等于生产安装、服务化或接管通过；服务化验收通过也不等于后续业务接管已完成。

## ③B Windows 用户权利与计划任务服务化（2026-12-17 实测）

1. **PowerShell 5.1 中文脚本保留 UTF-8 BOM**：无 BOM 可能在真正操作前误读中文授权字面量。热修时只改编码，不改可执行文本或门禁；同步更新字节数与 manifest 哈希，确认其他 payload 未变，再跑真实功能验收。
2. **用户权利统一按 SID 规范化**：裸账户名、`HOST\name`、`*SID`、裸 SID 都先解析为目标 SID；读取、存在性判断、添加和失败清理共用同一逻辑。用名称／SID／混合条目做正反向回归，只移除目标等价项，保留其他主体；再受控续跑真实权利验收。
3. **崩溃恢复以真实新进程为准**：任务 XML 存在 `RestartOnFailure` 不代表会重启。保留 AtStartup／RestartOnFailure，可增加独立的无 Duration 周期 TimeTrigger＋IgnoreNew 作为原生看门狗；真实终止 child 后核对新 wrapper／listener PID、启动计数、各一个实例和 HTTP 恢复，同时验证 Disable／Stop 后不自动重启。不要只看 `passed=true`，也不要为补根因擅自开启 Operational 日志。
4. **Password 登录型任务更新触发器先处理凭据门禁**：本机 `Set-ScheduledTask -Trigger` 不传 User／Password 曾被 CIM 拒绝，不能据此判定已存储凭据失效。先归档指定失败现场、停止原样重试；采用内存随机密码轮换必须取得明确授权，并用同一内存凭据更新触发器与存储密码，明文不输出或落盘。分步记录轮换、更新、trigger 验证和真实启动结果，任一步失败即停并保留实际状态。
5. **阶段结论保持边界**：完整服务化验收还应覆盖单实例、受控停止、手动重启、权限／ACL、敏感信息不落日志、生产基线和独立只读实时复核；后续模型凭据、真实业务数据和生产任务切换仍按各自授权与验收执行。

## ④ 踩坑记录与注意事项

| 坑 | 当时错在哪 | 正确做法 |
|---|---|---|
| nohup 启动后读 stdout 超时 | 后台进程仍占着 channel，paramiko read 阻塞到 PipeTimeout | setsid + 输出重定向 + `< /dev/null`，或启动后不等输出、另起连接查日志 |
| 系统 python 缺依赖 | 直接 python3 跑报 ModuleNotFoundError | 复用机器上已有 venv（如 dzen/venv） |
| cron 重复条目 | 直接 crontab 追加导致同一任务多份 | `(crontab -l | grep -v '任务名'; echo '新条目') | crontab -` |
| 以为脚本在跑实际已死 | 只凭启动命令返回就报告成功 | 必须 pgrep + tail 日志 + 产出计数三重确认 |
| 远程 Windows 与 Linux 混淆 | 给 Ubuntu 用 mstsc、给 Windows 用 ssh 猜系统 | 先探端口：3389=RDP、22 banner 看 OpenSSH_for_Windows 还是 OpenSSH（Ubuntu） |
| 本地执行服务器上的任务 | 把该跳板机零token跑的活派给别的机器或本地 | 零token批处理一律放跳板机，模型只做核对与写作 |
| 启动命令本地等待超时，误判失败并准备重启 | 本地 channel 超时不能证明远端进程未生效 | 先另起 SSH 连接查 PID、完整命令行和日志；已存活就不重复启动 |
| 启动前预检显示已运行，实际进程不存在 | 检查命令自身被 `pgrep -f` 等模式匹配 | 避免自匹配模式，用 `ps` 复核真实进程；确认未运行后再启动并做二次验证 |
| 用不同时间的近 12 小时文件数算完成量，或把相关进程数当重复任务 | 滑动窗口有文件进出，Python 与启动 shell 可能同时命中；磁盘工具也有口径／取整差异 | 快照绑定采集时间、窗口和命令口径；进程核对 PID／PPID／完整命令行；异源磁盘值分别保留，不强行凑数或统一 |
| `sshd -T` 返回 0 就认定只读限制生效 | 目标 Match 可能未命中，ForceCommand 和认证限制仍是全局值 | 检查完整有效配置，并做真实允许／拒绝及管理员对照认证 |
| PowerShell 5.1 报告 completed 但结果全空 | 普通括号中的 `if` 表达式或 ETS 对象序列化可在进程调用后破坏结果构造 | 原始结果先落盘；独立计算文本、显式 `[string]`，汇总按有效结果和错误数定状态 |
| `schtasks` 退出 0、数量很多但字段错位 | 未加 `/V` 却只有三列；多触发器又会重复任务路径 | 加 `/V`，逐行验字段并另算唯一路径；低权限清单只称可见子集 |
| 子进程或 ACL 静态检查通过，真实执行仍失败 | 子进程丢失父端 `$script:` 值；递归 ACL 可能使既有文件不可读 | 显式传参并跑非管理员子进程；ACL 首次／重复初始化后做真实读回和跨阶段读取 |
| 无 BOM 的 PS1 在 PowerShell 5.1 中提前停止 | 中文授权字面量被误读，JSON 和语法检查仍可能正常 | 执行副本补 UTF-8 BOM，保持逻辑不变并更新 manifest，再跑真实功能验收 |
| 用户权利已写入却被判缺失、失败清理又遗漏 | 只匹配 `*SID`，未识别 Windows 写出的账户名 | 名称与 SID 统一解析后比较；名称／SID／混合回归并保留其他主体 |
| XML 有 RestartOnFailure 但 child 死后无新进程 | 把配置存在当成恢复结果 | 增加独立周期看门狗，真实杀 child 并核验新旧 PID、单实例和 HTTP；受控停止不得重启 |
| Password 任务只改 trigger 就报用户名或密码错误 | 未传 User／Password 触发 CIM 凭据校验，并非存储凭据失效的证据 | 归档现场、停止重试；经明确授权后以同一内存凭据完成轮换和更新，逐步验到真实启动 |

**纪律**：零 token 批处理优先跳板机；产物路径与凭据不写入公开文档；大批量抓取限速（2–4秒随机延迟）。

## ⑤ 输出格式要求

- 脚本放 `/home/ubuntu/scrape/`，产物放 `/home/ubuntu/exchange/<主题>/`。
- 日志：每任务独立 .log；定时任务输出追加不覆盖。
- 汇报格式：进程状态 + 已产出数量 + 下一自动节点，简短中文。

## 锦泰项目现成入口（2026-12-04 验证）

- 跳板机连接脚本：`C:\site\scripts\jump_ssh.py`；用法：`cd /c/site && python scripts/jump_ssh.py "远程命令"`。凭证只留在已 gitignore 的脚本内，不复制到共享文件、技能或交接文档。
- 主机：法兰克福 `162.62.225.249`（ubuntu）；Python 使用 `/home/ubuntu/dzen/venv/bin/python`，系统 python3 缺 requests。
- 产物目录：文档 `/home/ubuntu/exchange/<行业>_docs/`；脚本 `/home/ubuntu/scrape/`。
- 跳板机进程启停只归服务器 Kimi 主会话；查状态用：`pgrep -af 'crawl|harvest|sparox|extract' ; tail -3 /home/ubuntu/scrape/*.log ; crontab -l`。

## 更新记录

- v1（2026-12-04）：初版。来自森林/农机/工程机械/矿山文档收割与每日监控部署实战。
- 2026-12-14：补充本地启动超时后的远端二次核验，以及进程预检自匹配的识别与防重复启动。
- 2026-12-15：以两次跳板机巡检和状态同步结果，固化滑动窗口计数、进程树及磁盘指标的采集时间／口径留痕，避免把快照差值当作完成量或把启动 shell 当作重复任务。
- 2026-12-17：以 D1 V8—V12 及 A 阶段 V2—V5 实测，补充 Windows OpenSSH 解析矩阵、有效配置与真实认证、PowerShell 5.1 原始结果保存、任务字段语义／可见性、非管理员子进程、ACL 读回及隔离不变量验收。
- 2026-12-18：以 A 阶段 V6—V9 实测，补充 PowerShell 5.1 UTF-8 BOM、用户权利名称／SID 规范化、独立周期看门狗真实崩溃验收、Password 任务触发器凭据门禁及服务化阶段边界。
