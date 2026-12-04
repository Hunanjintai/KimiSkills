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
5. 验证：另起连接 `pgrep -af script` + `tail log`，确认存活和首批产出，再向用户报告"已启动"。
6. 定时：cron 用"先过滤同名条目再追加"的方式写入，幂等可重复部署；日志输出到独立文件。
7. 产物：统一目录 + index.jsonl 索引（url/file/bytes/md5），便于增量与交接。
8. 收尾：报告实际状态（进程、产出数、下次自动运行时间），不报告未验证的"成功"。

## ④ 踩坑记录与注意事项

| 坑 | 当时错在哪 | 正确做法 |
|---|---|---|
| nohup 启动后读 stdout 超时 | 后台进程仍占着 channel，paramiko read 阻塞到 PipeTimeout | setsid + 输出重定向 + `< /dev/null`，或启动后不等输出、另起连接查日志 |
| 系统 python 缺依赖 | 直接 python3 跑报 ModuleNotFoundError | 复用机器上已有 venv（如 dzen/venv） |
| cron 重复条目 | 直接 crontab 追加导致同一任务多份 | `(crontab -l | grep -v '任务名'; echo '新条目') | crontab -` |
| 以为脚本在跑实际已死 | 只凭启动命令返回就报告成功 | 必须 pgrep + tail 日志 + 产出计数三重确认 |
| 远程 Windows 与 Linux 混淆 | 给 Ubuntu 用 mstsc、给 Windows 用 ssh 猜系统 | 先探端口：3389=RDP、22 banner 看 OpenSSH_for_Windows 还是 OpenSSH（Ubuntu） |
| 本地执行服务器上的任务 | 把该跳板机零token跑的活派给别的机器或本地 | 零token批处理一律放跳板机，模型只做核对与写作 |

**纪律**：零 token 批处理优先跳板机；产物路径与凭据不写入公开文档；大批量抓取限速（2–4秒随机延迟）。

## ⑤ 输出格式要求

- 脚本放 `/home/ubuntu/scrape/`，产物放 `/home/ubuntu/exchange/<主题>/`。
- 日志：每任务独立 .log；定时任务输出追加不覆盖。
- 汇报格式：进程状态 + 已产出数量 + 下一自动节点，简短中文。

## 更新记录

- v1（2026-12-04）：初版。来自森林/农机/工程机械/矿山文档收割与每日监控部署实战。
