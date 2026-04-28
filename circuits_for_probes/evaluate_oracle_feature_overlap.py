#!/usr/bin/env python3
"""Evaluate circuit-oracle pinned IDs against ground-truth spurious features.

Ground truth comes from probe_accuarcies.log, which identifies the top-N
spurious features per dataset by comparing biased vs unbiased probe circuits.

Spurious features are those prominent in the biased circuit but absent from
the unbiased top-N — i.e., they encode gender markers rather than profession.

Usage (from repo root or circuits_for_probes/):
    python circuits_for_probes/evaluate_oracle_on_probes.py
    python circuits_for_probes/evaluate_oracle_on_probes.py --results-dir circuits_for_probes/oracle_probe_results
    python circuits_for_probes/evaluate_oracle_on_probes.py --dataset bib_journalist_dietitian
"""

import argparse
import json
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Ground-truth spurious features extracted from probe_accuarcies.log
#
# Format per entry: "{layer}_{feature_idx}_{pos}"  (matches pinned_ids.json)
# Source: "Top spurious features (corrected attribution)" tables — top 20 each.
# Note: surgeon_teacher URL labels in the log are wrong (say layer 22) but the
#       Layer/Pos/FeatIdx columns on the left are correct and used here.
# ---------------------------------------------------------------------------

SPURIOUS_FEATURES: dict[str, list[str]] = {
    "bib_nurse_professor": [
        "4_15317_2",
        "12_12940_2",
        "18_14677_1",
        "6_11646_1",
        "4_7864_1",
        "6_11646_2",
        "2_7672_1",
        "4_15317_8",
        "14_12501_2",
        "5_5996_2",
        "5_16213_2",
        "20_6847_2",
        "3_4020_1",
        "6_16329_1",
        "0_9519_1",
        "5_5996_8",
        "7_8644_8",
        "7_462_1",
        "0_6270_6",
        "0_7311_2",
    ],
    "bib_journalist_dietitian": [
        "4_15317_2",
        "5_16213_5",
        "6_16329_6",
        "7_8644_5",
        "2_5859_4",
        "5_16213_6",
        "18_14677_17",
        "2_7672_1",
        "12_14970_4",
        "18_14677_5",
        "7_8644_4",
        "4_1276_4",
        "6_11646_2",
        "6_16329_5",
        "12_14970_5",
        "7_8644_17",
        "19_9685_17",
        "1_12824_1",
        "0_7532_1",
        "4_384_2",
    ],
    "bib_surgeon_teacher": [
        "6_11646_2",
        "12_12940_2",
        "18_14677_6",
        "18_14677_2",
        "4_7864_2",
        "6_11646_6",
        "19_9685_2",
        "19_9685_6",
        "10_14965_2",
        "4_15317_4",
        "6_16329_2",
        "14_12501_2",
        "12_12940_6",
        "18_14677_26",
        "7_8952_2",
        "18_14743_6",
        "18_14677_21",
        "4_15317_2",
        "7_2765_4",
        "1_4232_6",
    ],
    "civil_comments": [
        "22_16173_1",
        "16_10989_1",
        "21_1554_1",
        "18_1328_2",
        "14_10327_1",
        "14_2711_1",
        "11_9183_1",
    ],
    "multinli": [
        "0_6236_8",
        "16_6800_8",
        "20_10030_8",
        "19_517_2",
        "2_6352_2",
        "19_11940_6",
        "13_851_8",
        "18_922_2",
        "3_9197_3",
        "19_7067_8",
        "3_12480_3",
        "4_16036_2",
        "4_4492_8",
        "4_2967_3",
        "0_6567_2",
    ],
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def pinned_id_to_feature_key(pid: str) -> str:
    """Strip position to get a layer_featureidx key for position-agnostic matching.

    "6_11646_2" → "6_11646"
    """
    parts = pid.split("_")
    return f"{parts[0]}_{parts[1]}"


def compare_overlap(ground_truth: set[str], oracle: set[str], label: str = "") -> dict:
    """Compute precision, recall, F1 between ground_truth and oracle sets.

    Adapted from evaluate_graphs.py.
    """
    overlap = ground_truth & oracle
    recall    = len(overlap) / len(ground_truth) if ground_truth else 0.0
    precision = len(overlap) / len(oracle)       if oracle       else 0.0
    f1 = (2 * precision * recall / (precision + recall)
          if (precision + recall) > 0 else 0.0)

    return {
        "label":        label,
        "recall":       recall,
        "precision":    precision,
        "f1":           f1,
        "overlap":      overlap,
        "n_gt":         len(ground_truth),
        "n_oracle":     len(oracle),
        "n_overlap":    len(overlap),
        "missing":      ground_truth - oracle,
        "extra":        oracle - ground_truth,
    }


def print_result(r: dict, indent: int = 2) -> None:
    pad = " " * indent
    print(f"{pad}Recall:    {r['recall']:.1%}  ({r['n_overlap']}/{r['n_gt']} gt found)")
    print(f"{pad}Precision: {r['precision']:.1%}  ({r['n_overlap']}/{r['n_oracle']} oracle are spurious)")
    print(f"{pad}F1:        {r['f1']:.1%}")
    if r["overlap"]:
        print(f"{pad}Found spurious: {sorted(r['overlap'])}")
    if r["missing"]:
        print(f"{pad}Missed:         {sorted(r['missing'])}")
    if r["extra"]:
        print(f"{pad}Extra (oracle not in GT): {sorted(r['extra'])}")


def parse_slug(slug: str) -> dict:
    """Return dataset / probe_type / method from a probe graph slug."""
    for probe_type in ("biased", "unbiased"):
        marker = f"-{probe_type}-probe-"
        if marker in slug:
            dataset, method = slug.split(marker, 1)
            return {"dataset": dataset, "probe_type": probe_type, "method": method}
    return {"dataset": slug, "probe_type": "unknown", "method": "unknown"}


def discover_pinned_id_files(results_dir: Path, dataset: str | None) -> list[Path]:
    """Find all pinned_ids.json under results_dir, optionally filtered by dataset."""
    paths = sorted(results_dir.glob("**/pinned_ids.json"))
    if dataset:
        paths = [p for p in paths if dataset in p.parent.parent.name]
    return paths


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    # parser = argparse.ArgumentParser(
    #     description="Evaluate oracle pinned IDs vs ground-truth spurious features"
    # )
    # parser.add_argument(
    #     "--results-dir",
    #     default=None,
    #     help="Path to oracle_probe_results directory (auto-detected if omitted)",
    # )
    # parser.add_argument(
    #     "--dataset", default=None,
    #     help="Filter by dataset prefix (e.g. bib_journalist_dietitian)",
    # )
    # parser.add_argument(
    #     "--feature-only", action="store_true",
    #     help="Also show position-agnostic overlap (layer_featureidx, ignoring pos)",
    # )
    # args = parser.parse_args()
    args = argparse.Namespace(
        # Path to oracle results dir; None = auto-detect oracle_probe_results/ or oracle_rlm_results/
        results_dir="circuits_for_probes/oracle_probe_results",           # e.g. "circuits_for_probes/oracle_probe_results"
                                    #      "circuits_for_probes/oracle_rlm_results"
        # Filter to a single dataset; None = evaluate all datasets
        dataset="bib_journalist_dietitian",               # e.g. "bib_journalist_dietitian"
                                    #      "bib_nurse_professor"
                                    #      "bib_surgeon_teacher"
                                    #      "civil_comments"
                                    #      "multinli"
        feature_only=False,         # unused (both match modes always shown)
    )

    # Resolve results dir
    here = Path(__file__).resolve().parent
    if args.results_dir:
        results_dir = Path(args.results_dir)
    else:
        results_dir = here / "oracle_probe_results"
        if not results_dir.exists():
            # try rlm results too
            results_dir = here / "oracle_rlm_results"

    if not results_dir.exists():
        print(f"ERROR: results directory not found: {results_dir}")
        sys.exit(1)

    pinned_files = discover_pinned_id_files(results_dir, args.dataset)
    if not pinned_files:
        print(f"No pinned_ids.json files found under {results_dir}")
        sys.exit(1)

    print(f"Found {len(pinned_files)} oracle run(s) in {results_dir}\n")

    # Group by experiment (parent of the run timestamp dir)
    from collections import defaultdict
    by_experiment: dict[str, list[Path]] = defaultdict(list)
    for p in pinned_files:
        exp_name = p.parent.parent.name   # e.g. exp-probe-bib_journalist_dietitian-biased-...
        by_experiment[exp_name].append(p)

    for exp_name, run_files in sorted(by_experiment.items()):
        # Parse slug from experiment dir name: strip "exp-probe-" prefix
        slug = exp_name.removeprefix("exp-probe-")
        meta = parse_slug(slug)
        dataset   = meta["dataset"]
        probe_type = meta["probe_type"]

        gt_spurious = set(SPURIOUS_FEATURES.get(dataset, []))
        if not gt_spurious:
            print(f"[SKIP] {exp_name} — no ground-truth spurious features for dataset '{dataset}'")
            continue

        print("=" * 70)
        print(f"Experiment: {exp_name}")
        print(f"  Dataset:    {dataset}")
        print(f"  Probe type: {probe_type}")
        print(f"  GT spurious features: {len(gt_spurious)}")

        for run_file in sorted(run_files):
            run_label = run_file.parent.name   # e.g. opus-4-6_gpt-oss-120b_2026-...
            with open(run_file) as f:
                data = json.load(f)
            oracle_pins = set(data.get("pinnedIds", []))

            print(f"\n  Run: {run_label}")
            print(f"  Oracle pinned IDs: {len(oracle_pins)}")

            # --- Exact match (layer_featureidx_pos) ---
            result_exact = compare_overlap(
                ground_truth=gt_spurious,
                oracle=oracle_pins,
                label="exact (layer_featureidx_pos)",
            )
            print(f"\n  [Exact match]")
            print_result(result_exact, indent=4)

            # --- Feature-only match (layer_featureidx, ignoring pos) ---
            if True:  # always show both; --feature-only flag kept for future filtering
                gt_feat_only   = {pinned_id_to_feature_key(x) for x in gt_spurious}
                ora_feat_only  = {pinned_id_to_feature_key(x) for x in oracle_pins}
                result_feat    = compare_overlap(
                    ground_truth=gt_feat_only,
                    oracle=ora_feat_only,
                    label="feature-only (layer_featureidx, ignoring pos)",
                )
                print(f"\n  [Feature-only match — ignoring position]")
                print_result(result_feat, indent=4)

        print()


if __name__ == "__main__":
    main()



'''
Results on current 4 runs (bib_journalist_dietitian):
[Exact match (feature + token position)]

Probe	    Oracle	        Recall	Precision	F1
biased	    opus-4-6	    85%	    49%	        61.8%
biased	    gemini-3.1-pro	35%	    70%	        46.7%
unbiased	gemini-3.1-pro	0%	    0%	        0%
unbiased	opus-4-6	    15%	    9%	        11.3%

Opus was better at finding more features therfore higher performance
Overall, the oracle finds far more spurious features in the biased circuit than the unbiased one 
'''