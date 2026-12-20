"""CLI pipeline data.

    python -m pipeline run --city denpasar                 # semua tahap
    python -m pipeline run --city denpasar --stage pois    # satu tahap (butuh hasil tahap sebelumnya)
    python -m pipeline run --city denpasar --refresh       # unduh ulang semua sumber

Tahap terakhir, `export`, menulis snapshot untuk API ke snapshots/<kota>/ (ADR 0010).
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
import time

from pipeline.config import load_config
from pipeline.stages import boundary, export, pois, population, report, roads, scores

STAGES = {
    "boundary": boundary.run,
    "population": population.run,
    "pois": pois.run,
    "roads": roads.run,
    "scores": scores.run,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m pipeline")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="jalankan pipeline untuk satu kota")
    run.add_argument("--city", required=True)
    run.add_argument("--stage", choices=[*STAGES, "report", "export"], action="append",
                     help="jalankan tahap tertentu saja (boleh diulang)")
    run.add_argument("--refresh", action="store_true", help="abaikan cache dan unduh ulang")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    cfg = load_config(args.city)
    cfg.data_dir.mkdir(parents=True, exist_ok=True)

    order = [*STAGES, "report", "export"]
    selected = args.stage or order
    stats = report.load_stats(cfg)
    for name in order:
        if name not in selected:
            continue
        t = time.time()
        if name == "report":
            report.run(cfg, stats)
        elif name == "export":
            export.run(cfg)
        else:
            stats[name] = STAGES[name](cfg, refresh=args.refresh)
            (cfg.data_dir / "stats.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8")
        logging.info("Tahap %s selesai dalam %.1f s", name, time.time() - t)
    return 0


if __name__ == "__main__":
    sys.exit(main())
