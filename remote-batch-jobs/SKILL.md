---
name: remote-batch-jobs
description: 跳板机/远程Linux服务器批量作业运维。用于通过SSH在远程服务器部署和执行长时任务：抓取、监控、定时作业、文件上传下载、进程守护。涵盖paramiko连接、后台进程不挂断、cron部署、SFTP传输、日志检查。触发词：跳板机、远程执行、SSH批量、后台任务、定时抓取、服务器部署脚本。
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
