# 周报输入与发送约定

## 目录

1. 输入 JSON 结构
2. 原文与数据规则
3. 邮件发送
4. 生成后检查

## 1. 输入 JSON 结构

使用 UTF-8 JSON。完整可复制结构见 `assets/example-input.json`。

### `report`（必填）

- `title`：报告标题。
- `period_start`、`period_end`：`YYYY-MM-DD`。
- `generated_at`：可选，ISO 8601 时间；缺省时使用当前本地时间。

### `work_items`（必填，可为空数组）

每项字段：

- `category`：必须是 `本周概况`、`网站收录与流量`、`内容与外链`、`OEM 数据与知识库`、`询盘与客户`、`问题与风险`、`下周计划` 之一。
- `title`：条目标题，只用于归档导航。
- `original_text`：从 Work 产出逐字复制的正文；不得润色、摘要、翻译或补写。
- `source_path`：来源文件绝对路径、已核验邮件标识或实际页面 URL。
- `date`：可选，原文产出日期。
- `status`：可选，沿用来源中的状态，不自行改写原文。

### `website_metrics`（可选）

每个网站一项：

- `site`、`source`、`as_of`：网站、实际数据来源、数据截止日期。
- `indexed_pages`、`sessions`、`users`、`inquiries`、`avg_engagement_seconds`：数字或 `null`。
- `indexed_pages_basis`：收录量口径，例如 `Bing site: 趋势参考`；无精确口径时不得写成“实际收录”。
- `top_pages`：可选数组，字段为 `page`、`sessions`、`avg_engagement_seconds`。
- `traffic_sources`：可选数组，字段为 `source`、`medium`、`sessions`、`inquiries`。

### `oem_metrics`（可选）

每个行业一项：

- `industry`、`source_path`、`as_of`：行业、来源和截止日期。
- `documents_added`：本期通过质量校验的新增技术文档数。
- `oem_candidates`：候选 OEM 数，不等于已核实数。
- `verified_oem`：已完成来源核对的 OEM 数。
- 所有数量只能是数字或 `null`。

## 2. 原文与数据规则

- 复制 `original_text` 时不调用模型改写；推荐使用脚本或文件读取结果直接组装 JSON。
- 完全重复条目只保留一次；来源不同的相似条目都保留。
- 同一事项数字冲突时，两份原文均保留，并在 `问题与风险` 中加入来源原文，不擅自选一个数字。
- `null` 表示未提供、未接入或无法核验；`0` 只表示来源明确记录为零。
- 不公开产品尺寸。内部 OEM 核对表可以含尺寸，但对外周报、论坛稿和公开网页不得带出尺寸。
- 路径和账号凭据不得写入公开版本；公开分享前另做脱敏副本。

## 3. 邮件发送

仅在用户明确要求发送时执行：

```bash
python scripts/build_weekly_report.py \
  --input <输入.json> \
  --output <网络推广周报-YYYY-MM-DD.md> \
  --send-email
```

环境变量：

- `SMTP_HOST`：SMTP 主机。
- `SMTP_PORT`：端口；缺省 `465`。
- `SMTP_SECURITY`：`ssl`、`starttls` 或 `none`；缺省时 465 用 `ssl`，其他端口用 `starttls`。
- `SMTP_USER`、`SMTP_PASS`：账号与密码／授权码。
- `REPORT_EMAIL_TO`：收件人，多个地址用英文逗号分隔。
- `REPORT_EMAIL_FROM`：可选发件人，缺省使用 `SMTP_USER`。

命令行可用 `--subject` 覆盖默认主题。脚本发送 Markdown 正文并附加同名 `.md` 文件，不记录或输出密码。

## 4. 生成后检查

- 所有 `original_text` 与来源逐字一致。
- 报告周期、来源路径、数据截止日期完整。
- 缺失指标均显示“未提供”，没有被改写为零。
- OEM 候选与已核实数量没有混用。
- 没有额外生成的总结、评论或润色段落。
- 邮件发送符合用户当次指令，收件人无误。
