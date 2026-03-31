from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any, TextIO

from infra_monitor.alerting.router import AlertRouter
from infra_monitor.alerting.slack_handler import SlackHandler
from infra_monitor.analyzer.health_engine import HealthEngine
from infra_monitor.collector.resource_collector import ResourceCollector
from infra_monitor.utils.k8s_client import K8sClient
from infra_monitor.utils.logger import setup_logging, get_logger

_log = get_logger(__name__)


def _write_json(data: dict[str, Any], stream: TextIO) -> None:
    json.dump(data, stream, indent=2, default=str)
    stream.write("\n")


def cmd_collect(args: argparse.Namespace) -> int:
    setup_logging(args.log_level)
    client = K8sClient()
    collector = ResourceCollector(client)
    snapshot = collector.collect()
    if args.output == "-":
        _write_json(snapshot, sys.stdout)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            _write_json(snapshot, f)
        _log.info("Wrote snapshot to %s", args.output)
    return 0


def cmd_analyze(args: argparse.Namespace) -> int:
    setup_logging(args.log_level)
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            snapshot = json.load(f)
    else:
        if sys.stdin.isatty():
            _log.error("analyze: provide --file or pipe JSON snapshot on stdin")
            return 2
        snapshot = json.load(sys.stdin)
    engine = HealthEngine()
    report = engine.analyze(snapshot)
    if args.output == "-":
        _write_json(report, sys.stdout)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            _write_json(report, f)
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    setup_logging(args.log_level)
    client = K8sClient()
    collector = ResourceCollector(client)
    snapshot = collector.collect()
    engine = HealthEngine()
    report = engine.analyze(snapshot)

    webhook = args.slack_webhook_url or os.environ.get("INFRA_MONITOR_SLACK_WEBHOOK_URL")
    handlers = [SlackHandler(webhook_url=webhook)] if webhook else []
    router = AlertRouter(handlers=handlers)
    router.route(report)

    if args.print_report:
        _write_json(report, sys.stdout)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="infra-monitor", description="K8s health collection and alerts.")
    parser.add_argument(
        "--log-level",
        default=os.environ.get("INFRA_MONITOR_LOG_LEVEL", "INFO"),
        help="Logging level (default: INFO or INFRA_MONITOR_LOG_LEVEL)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_collect = sub.add_parser("collect", help="Collect node and pod snapshot from the cluster")
    p_collect.add_argument("-o", "--output", default="-", help="Output file, or '-' for stdout")
    p_collect.set_defaults(func=cmd_collect)

    p_analyze = sub.add_parser("analyze", help="Analyze a JSON snapshot (--file or stdin)")
    p_analyze.add_argument("-f", "--file", help="Snapshot JSON file path; omit to read stdin")
    p_analyze.add_argument("-o", "--output", default="-", help="Report file, or '-' for stdout")
    p_analyze.set_defaults(func=cmd_analyze)

    p_run = sub.add_parser("run", help="Collect, analyze, and send alerts")
    p_run.add_argument(
        "--slack-webhook-url",
        default=None,
        help="Incoming Slack webhook URL (or set INFRA_MONITOR_SLACK_WEBHOOK_URL)",
    )
    p_run.add_argument(
        "--print-report",
        action="store_true",
        help="Also print the JSON report to stdout",
    )
    p_run.set_defaults(func=cmd_run)

    args = parser.parse_args(argv)
    return int(args.func(args))
