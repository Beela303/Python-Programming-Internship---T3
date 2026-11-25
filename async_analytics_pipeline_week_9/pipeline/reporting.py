from __future__ import annotations
import csv
import json
from pathlib import Path
from typing import Any


def write_reports(output_dir: Path, report: dict[str, Any]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (output_dir / "invalid_records.json").write_text(
        json.dumps(report["invalid_records"], indent=2), encoding="utf-8"
    )
    with (output_dir / "user_activity.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["user_id", "name", "posts"])
        writer.writeheader()
        writer.writerows(report["analytics"]["user_activity"])

    analytics = report["analytics"]
    lines = [
        "# Async Analytics Pipeline Report", "",
        f"- **Run ID:** `{report['run_id']}`",
        f"- **Started:** {report['created_at']}",
        f"- **Total runtime:** {report['runtime']['total_seconds']:.3f} seconds",
        f"- **Configured concurrency:** {report['configuration']['concurrency']}", "",
        "## Data quality", "",
        "| Source | Accepted |", "|---|---:|",
    ]
    for source, count in analytics["record_counts"].items():
        lines.append(f"| {source} | {count} |")
    lines += ["", f"- **Rejected records:** {len(report['invalid_records'])}",
              f"- **Endpoint errors:** {len(report['endpoint_errors'])}", "",
              "## Findings", "",
              f"- Unique post authors: {analytics['unique_post_authors']}",
              f"- Average comments per post: {analytics['average_comments_per_post']}", "",
              "## Stage timings", "", "| Stage | Seconds |", "|---|---:|"]
    for stage, seconds in report["runtime"]["stages"].items():
        lines.append(f"| {stage} | {seconds:.3f} |")
    if report["endpoint_errors"]:
        lines += ["", "## Collection errors", ""]
        lines.extend(f"- **{key}:** {value}" for key, value in report["endpoint_errors"].items())
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
