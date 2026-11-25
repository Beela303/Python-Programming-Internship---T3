from __future__ import annotations

import argparse
import asyncio
import json
import logging
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .collector import collect_all
from .validation import validate_records
from .analytics import build_analytics
from .storage import store_run
from .reporting import write_reports


def configure_logging(output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(output_dir / "pipeline.log", encoding="utf-8"),
        ],
        force=True,
    )


async def run_pipeline(args) -> dict:
    logger = logging.getLogger("pipeline")
    started = time.perf_counter()
    stages: dict[str, float] = {}
    run_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    stage_start = time.perf_counter()
    collection = await collect_all(args.concurrency, args.timeout, args.retries, args.limit)
    stages["collection"] = time.perf_counter() - stage_start
    logger.info("Collection stage finished in %.3fs", stages["collection"])

    stage_start = time.perf_counter()
    accepted, rejected = validate_records(collection.data)
    stages["validation"] = time.perf_counter() - stage_start
    logger.info("Validation accepted %s records and rejected %s",
                sum(map(len, accepted.values())), len(rejected))

    stage_start = time.perf_counter()
    analytics = build_analytics(accepted)
    stages["analytics"] = time.perf_counter() - stage_start

    report = {
        "run_id": run_id,
        "created_at": created_at,
        "configuration": {"concurrency": args.concurrency, "timeout": args.timeout,
                          "retries": args.retries, "limit": args.limit},
        "analytics": analytics,
        "invalid_records": rejected,
        "endpoint_errors": collection.errors,
        "runtime": {"stages": stages, "collection_seconds": collection.elapsed_seconds},
    }

    stage_start = time.perf_counter()
    store_run(args.output_dir / "pipeline.db", run_id, accepted, rejected, report)
    stages["storage"] = time.perf_counter() - stage_start

    report["runtime"]["stages"] = stages
    report["runtime"]["total_seconds"] = time.perf_counter() - started
    write_reports(args.output_dir, report)
    logger.info("Run %s completed in %.3fs", run_id, report["runtime"]["total_seconds"])
    logger.info("Reports and database saved to %s", args.output_dir.resolve())
    return report


def build_parser():
    parser = argparse.ArgumentParser(description="Run the asynchronous analytics pipeline.")
    parser.add_argument("--limit", type=int, default=None, help="Cap posts and comments.")
    parser.add_argument("--concurrency", type=int, default=3, help="Maximum concurrent HTTP requests.")
    parser.add_argument("--timeout", type=float, default=10.0, help="HTTP timeout in seconds.")
    parser.add_argument("--retries", type=int, default=3, help="Retries for transient failures.")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.concurrency < 1 or args.timeout <= 0 or args.retries < 0:
        print("concurrency must be >= 1, timeout > 0, and retries >= 0", file=sys.stderr)
        return 2
    if args.limit is not None and args.limit < 1:
        print("limit must be >= 1", file=sys.stderr)
        return 2
    configure_logging(args.output_dir)
    try:
        report = asyncio.run(run_pipeline(args))
    except KeyboardInterrupt:
        logging.getLogger("pipeline").warning("Run cancelled by user")
        return 130
    except Exception:
        logging.getLogger("pipeline").exception("Pipeline failed")
        return 1
    if not any(report["analytics"]["record_counts"].values()):
        logging.getLogger("pipeline").error("No usable records collected")
        return 1
    print(json.dumps({
        "run_id": report["run_id"],
        "record_counts": report["analytics"]["record_counts"],
        "rejected": len(report["invalid_records"]),
        "endpoint_errors": report["endpoint_errors"],
        "runtime_seconds": report["runtime"]["total_seconds"],
        "output_dir": str(args.output_dir.resolve()),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
