#!/usr/bin/env python3
"""Build a Markdown weekly report without rewriting Work source text."""

import argparse
import json
import os
import smtplib
import sys
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

CATEGORIES = [
    "本周概况",
    "网站收录与流量",
    "内容与外链",
    "OEM 数据与知识库",
    "询盘与客户",
    "问题与风险",
    "下周计划",
]
CN_NUMBERS = ["一", "二", "三", "四", "五", "六", "七"]


def require_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} 必须是非空字符串")
    return value


def validate(data):
    if not isinstance(data, dict):
        raise ValueError("输入顶层必须是 JSON 对象")
    report = data.get("report")
    if not isinstance(report, dict):
        raise ValueError("缺少 report 对象")
    require_text(report.get("title"), "report.title")
    start = require_text(report.get("period_start"), "report.period_start")
    end = require_text(report.get("period_end"), "report.period_end")
    start_date = datetime.strptime(start, "%Y-%m-%d").date()
    end_date = datetime.strptime(end, "%Y-%m-%d").date()
    if start_date > end_date:
        raise ValueError("统计开始日期不能晚于截止日期")

    items = data.get("work_items")
    if not isinstance(items, list):
        raise ValueError("work_items 必须是数组")
    seen = set()
    for index, item in enumerate(items):
        prefix = f"work_items[{index}]"
        if not isinstance(item, dict):
            raise ValueError(f"{prefix} 必须是对象")
        category = require_text(item.get("category"), f"{prefix}.category")
        if category not in CATEGORIES:
            raise ValueError(f"{prefix}.category 不是固定栏目：{category}")
        require_text(item.get("title"), f"{prefix}.title")
        original = require_text(item.get("original_text"), f"{prefix}.original_text")
        source = require_text(item.get("source_path"), f"{prefix}.source_path")
        fingerprint = (category, original, source)
        if fingerprint in seen:
            raise ValueError(f"{prefix} 是完全重复条目，请先在输入中去除")
        seen.add(fingerprint)

    for group_name in ("website_metrics", "oem_metrics"):
        group = data.get(group_name, [])
        if not isinstance(group, list):
            raise ValueError(f"{group_name} 必须是数组")
        for index, row in enumerate(group):
            if not isinstance(row, dict):
                raise ValueError(f"{group_name}[{index}] 必须是对象")
            if group_name == "website_metrics":
                for field in ("site", "source", "as_of"):
                    require_text(row.get(field), f"{group_name}[{index}].{field}")
            else:
                for field in ("industry", "source_path", "as_of"):
                    require_text(row.get(field), f"{group_name}[{index}].{field}")


def metric(value):
    if value is None:
        return "未提供"
    if isinstance(value, bool):
        raise ValueError("指标不能是布尔值；缺失值请使用 null")
    if isinstance(value, (int, float)):
        return str(value)
    raise ValueError(f"指标必须是数字或 null，收到：{value!r}")


def cell(value):
    if value is None:
        return "未提供"
    return str(value).replace("|", "\\|").replace("\r\n", "<br>").replace("\n", "<br>")


def table(headers, rows):
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    lines.extend("| " + " | ".join(cell(value) for value in row) + " |" for row in rows)
    return "\n".join(lines)


def render_work_items(items, category):
    selected = [item for item in items if item["category"] == category]
    if not selected:
        return ["未提供"]
    parts = []
    for item in selected:
        parts.append(f"### {item['title']}")
        metadata = []
        if item.get("date"):
            metadata.append(f"日期：{item['date']}")
        if item.get("status"):
            metadata.append(f"状态：{item['status']}")
        if metadata:
            parts.append("；".join(metadata))
        # 原文字符串内部不作 strip、替换、摘要或润色。
        parts.append(item["original_text"])
        parts.append(f"来源：`{item['source_path']}`")
    return parts


def render_website_metrics(rows):
    parts = []
    for row in rows:
        parts.append(f"### {row['site']}")
        parts.append(f"数据来源：{row['source']}；截止日期：{row['as_of']}")
        parts.append(table(
            ["收录量", "收录口径", "会话", "用户", "询盘", "平均互动时长（秒）"],
            [[
                metric(row.get("indexed_pages")),
                row.get("indexed_pages_basis", "未提供"),
                metric(row.get("sessions")),
                metric(row.get("users")),
                metric(row.get("inquiries")),
                metric(row.get("avg_engagement_seconds")),
            ]],
        ))
        top_pages = row.get("top_pages", [])
        if top_pages:
            parts.append("#### 页面明细")
            parts.append(table(
                ["页面", "会话", "平均互动时长（秒）"],
                [[p.get("page"), metric(p.get("sessions")), metric(p.get("avg_engagement_seconds"))]
                 for p in top_pages],
            ))
        sources = row.get("traffic_sources", [])
        if sources:
            parts.append("#### 来源明细")
            parts.append(table(
                ["来源", "媒介", "会话", "询盘"],
                [[s.get("source"), s.get("medium"), metric(s.get("sessions")), metric(s.get("inquiries"))]
                 for s in sources],
            ))
    return parts


def render_oem_metrics(rows):
    if not rows:
        return []
    return [table(
        ["行业", "新增技术文档", "OEM 候选", "已核实 OEM", "截止日期", "来源"],
        [[
            row["industry"],
            metric(row.get("documents_added")),
            metric(row.get("oem_candidates")),
            metric(row.get("verified_oem")),
            row["as_of"],
            row["source_path"],
        ] for row in rows],
    )]


def build_markdown(data):
    validate(data)
    report = data["report"]
    generated_at = report.get("generated_at") or datetime.now().astimezone().isoformat(timespec="seconds")
    items = data["work_items"]
    parts = [
        f"# {report['title']}",
        f"统计周期：{report['period_start']}～{report['period_end']}  ",
        f"生成时间：{generated_at}  ",
        "归档口径：Work 原文逐字保留；未提供不等于 0。",
    ]
    for index, category in enumerate(CATEGORIES):
        parts.append(f"## {CN_NUMBERS[index]}、{category}")
        if category == "网站收录与流量":
            parts.extend(render_website_metrics(data.get("website_metrics", [])))
        elif category == "OEM 数据与知识库":
            parts.extend(render_oem_metrics(data.get("oem_metrics", [])))
        parts.extend(render_work_items(items, category))
    return "\n\n".join(parts) + "\n"


def send_report(output, markdown, data, subject=None):
    host = os.environ.get("SMTP_HOST")
    user = os.environ.get("SMTP_USER")
    password = os.environ.get("SMTP_PASS")
    recipients = [x.strip() for x in os.environ.get("REPORT_EMAIL_TO", "").split(",") if x.strip()]
    missing = [name for name, value in (
        ("SMTP_HOST", host), ("SMTP_USER", user), ("SMTP_PASS", password)
    ) if not value]
    if missing or not recipients:
        raise ValueError("邮件配置缺失：" + ", ".join(missing + ([] if recipients else ["REPORT_EMAIL_TO"])))
    port = int(os.environ.get("SMTP_PORT", "465"))
    security = os.environ.get("SMTP_SECURITY", "ssl" if port == 465 else "starttls").lower()
    if security not in {"ssl", "starttls", "none"}:
        raise ValueError("SMTP_SECURITY 只能是 ssl、starttls 或 none")

    message = EmailMessage()
    message["Subject"] = subject or (
        f"[推广周报] {data['report']['period_start']}～{data['report']['period_end']}"
    )
    message["From"] = os.environ.get("REPORT_EMAIL_FROM", user)
    message["To"] = ", ".join(recipients)
    message.set_content(markdown)
    message.add_attachment(
        output.read_bytes(), maintype="text", subtype="markdown", filename=output.name
    )

    if security == "ssl":
        smtp = smtplib.SMTP_SSL(host, port, timeout=30)
    else:
        smtp = smtplib.SMTP(host, port, timeout=30)
    try:
        smtp.ehlo()
        if security == "starttls":
            smtp.starttls()
            smtp.ehlo()
        smtp.login(user, password)
        smtp.send_message(message)
    finally:
        smtp.quit()
    return recipients


def main():
    parser = argparse.ArgumentParser(description="逐字保留 Work 原文，生成 Markdown 推广周报")
    parser.add_argument("--input", required=True, help="UTF-8 输入 JSON")
    parser.add_argument("--output", required=True, help="输出 Markdown 路径")
    parser.add_argument("--send-email", action="store_true", help="按环境变量发送邮件")
    parser.add_argument("--subject", help="可选邮件主题")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    try:
        with input_path.open("r", encoding="utf-8-sig") as handle:
            data = json.load(handle)
        markdown = build_markdown(data)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(markdown, encoding="utf-8", newline="\n")
        print(f"周报已生成：{output_path.resolve()}")
        if args.send_email:
            recipients = send_report(output_path, markdown, data, args.subject)
            print("邮件已发送：" + ", ".join(recipients))
    except (ValueError, KeyError, TypeError, json.JSONDecodeError, OSError, smtplib.SMTPException) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
