"""Pandas helpers for Phase 1 hallucination-scaling analysis."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def load_direct_question_jsonl(path: Path) -> pd.DataFrame:
    """Read one direct_question/<model>.jsonl into a DataFrame."""
    records = []
    with open(path, "r", encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                print(
                    f"Warning: skipping malformed JSON on line {lineno} of {path}",
                    file=sys.stderr,
                )
    return pd.DataFrame.from_records(records)


def load_judgement_jsonl(path: Path) -> pd.DataFrame:
    """Read one judgement/<model>.jsonl into a DataFrame."""
    records = []
    with open(path, "r", encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                print(
                    f"Warning: skipping malformed JSON on line {lineno} of {path}",
                    file=sys.stderr,
                )
    return pd.DataFrame.from_records(records)


def load_all_results(results_dir: Path) -> pd.DataFrame:
    """Load and join every direct_question/*.jsonl with its judgement/*.jsonl.

    Returns a DataFrame indexed by (question_id, model) with columns:
    question_id, model, category, s_pop, decile, p_correct, dominant_answer,
    dominant_wrong_answer, samples, unique_answers, substring_verdicts,
    llm_verdicts, final_verdicts.
    """
    dq_dir = results_dir / "direct_question"
    judge_dir = results_dir / "judgement"

    all_frames = []

    for dq_path in sorted(dq_dir.glob("*.jsonl")):
        dq_df = load_direct_question_jsonl(dq_path)
        if dq_df.empty:
            continue

        judge_path = judge_dir / dq_path.name
        if not judge_path.exists():
            print(
                f"Warning: judgement file missing for {dq_path.name}, "
                "judgement columns will be NaN",
                file=sys.stderr,
            )
            merged = dq_df.copy()
            for col in [
                "p_correct",
                "dominant_answer",
                "dominant_wrong_answer",
                "unique_answers",
                "substring_verdicts",
                "llm_verdicts",
                "final_verdicts",
            ]:
                merged[col] = np.nan
        else:
            judge_df = load_judgement_jsonl(judge_path)
            judge_cols = [
                "question_id",
                "model",
                "p_correct",
                "dominant_answer",
                "dominant_wrong_answer",
                "unique_answers",
                "substring_verdicts",
                "llm_verdicts",
                "final_verdicts",
            ]
            judge_df = judge_df[[c for c in judge_cols if c in judge_df.columns]]
            merged = dq_df.merge(judge_df, on=["question_id", "model"], how="left")

        all_frames.append(merged)

    if not all_frames:
        return pd.DataFrame()

    result = pd.concat(all_frames, ignore_index=True)

    keep_cols = [
        "question_id",
        "model",
        "category",
        "s_pop",
        "decile",
        "p_correct",
        "dominant_answer",
        "dominant_wrong_answer",
        "samples",
        "unique_answers",
        "substring_verdicts",
        "llm_verdicts",
        "final_verdicts",
    ]
    present = [c for c in keep_cols if c in result.columns]
    return result[present]


def compute_per_decile_accuracy(df: pd.DataFrame) -> pd.DataFrame:
    """Category-balanced per-decile accuracy.

    Computes per-(model, decile, category) means first, then averages
    across categories with equal weight (1/K) to avoid Simpson's paradox
    from the imbalanced category composition across deciles.

    Returns a DataFrame with columns: model, decile, p_correct_mean,
    p_correct_sem (propagated binomial SE), n.
    """
    cat = df.groupby(["model", "decile", "category"])["p_correct"]
    cat_mean = cat.mean()
    cat_n = cat.count()
    cat_var = (cat_mean * (1 - cat_mean)) / cat_n

    cat_df = pd.DataFrame({
        "cat_mean": cat_mean,
        "cat_var": cat_var,
        "cat_n": cat_n,
    }).reset_index()

    result = cat_df.groupby(["model", "decile"]).agg(
        p_correct_mean=("cat_mean", "mean"),
        p_correct_sem=("cat_var", lambda x: np.sqrt(x.sum()) / len(x)),
        n=("cat_n", "sum"),
    ).reset_index()
    return result


def compute_per_category_accuracy(df: pd.DataFrame) -> pd.DataFrame:
    """Group by (model, decile, category). Same return columns plus category."""
    grouped = df.groupby(["model", "decile", "category"])["p_correct"]
    mean = grouped.mean()
    n = grouped.count()
    sem = np.sqrt(mean * (1 - mean) / n)

    result = pd.DataFrame(
        {
            "p_correct_mean": mean,
            "p_correct_sem": sem,
            "n": n,
        }
    ).reset_index()
    return result


def compute_joint_distribution(
    df: pd.DataFrame, target_model: str, frontier_models: list[str]
) -> pd.DataFrame:
    """Pivot wide. For each question_id, return (p_target, p_frontier_mean, decile, category).

    Used for the Phase 2 target-selection scatter plot.
    """
    target_df = (
        df[df["model"] == target_model][["question_id", "decile", "category", "p_correct"]]
        .rename(columns={"p_correct": "p_target"})
    )

    frontier_mean = (
        df[df["model"].isin(frontier_models)]
        .groupby("question_id")["p_correct"]
        .mean()
        .reset_index()
        .rename(columns={"p_correct": "p_frontier_mean"})
    )

    result = target_df.merge(frontier_mean, on="question_id", how="inner")
    return result[["question_id", "decile", "category", "p_target", "p_frontier_mean"]]
