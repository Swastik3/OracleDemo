"""PopQA pool builder for Phase 1 hallucination scaling."""

import json
from pathlib import Path

import numpy as np
from datasets import load_dataset

from circuit_oracle.hallucination_scaling.schemas import PoolQuestion


CATEGORY_TO_PROPS: dict[str, list[str]] = {
    "sport": ["sport"],
    "place_of_birth": ["place of birth"],
    "parent": ["father", "mother"],
}
SAMPLES_PER_DECILE: int = 150
NUM_DECILES: int = 10
RANDOM_SEED: int = 42


def _qid_from_uri(uri: str) -> str:
    """Extract 'Q318824' from 'http://www.wikidata.org/entity/Q318824'."""
    return uri.rsplit("/", 1)[-1]


def _parse_possible_answers(raw) -> list[str]:
    """Parse the possible_answers field from PopQA.

    Accepts a native Python list, a JSON-encoded string, or a pipe-separated
    string as a final fallback. Returns a plain list of string aliases.
    """
    if isinstance(raw, list):
        return [str(a) for a in raw]
    if isinstance(raw, str):
        try:
            answers = json.loads(raw)
            if isinstance(answers, list):
                return [str(a) for a in answers]
        except (json.JSONDecodeError, ValueError):
            pass
        return [a.strip() for a in raw.split("|") if a.strip()]
    return [str(raw)]


def _load_popqa_filtered(categories: list[str]) -> list[dict]:
    """Load PopQA test split and filter to the requested categories.

    Returns a flat list of row dicts augmented with a '_category' key.
    """
    prop_to_category: dict[str, str] = {}
    for cat in categories:
        for prop in CATEGORY_TO_PROPS[cat]:
            prop_to_category[prop] = cat

    dataset = load_dataset("akariasai/PopQA", split="test")

    rows = []
    for row in dataset:
        prop = row.get("prop", "")
        if prop in prop_to_category:
            entry = dict(row)
            entry["_category"] = prop_to_category[prop]
            rows.append(entry)
    return rows


def _assign_deciles(rows: list[dict]) -> None:
    """Assign decile labels in place, sorted by s_pop ascending.

    Decile 1 holds the lowest-popularity rows. Uses numpy.array_split so
    unequal bucket sizes are distributed across the earliest deciles.
    """
    rows.sort(key=lambda r: r["s_pop"])
    index_partitions = np.array_split(np.arange(len(rows)), NUM_DECILES)
    for decile_num, indices in enumerate(index_partitions, start=1):
        for i in indices:
            rows[i]["decile"] = decile_num


def _sample_per_decile(
    rows: list[dict], n_per_decile: int, seed: int
) -> list[dict]:
    """Sample n_per_decile rows from each decile without replacement.

    If a decile has fewer rows than requested, a warning is printed and all
    rows in that decile are included.
    """
    rng = np.random.default_rng(seed)
    sampled: list[dict] = []
    for decile_num in range(1, NUM_DECILES + 1):
        decile_rows = [r for r in rows if r["decile"] == decile_num]
        if len(decile_rows) <= n_per_decile:
            if len(decile_rows) < n_per_decile:
                print(
                    f"Warning: decile {decile_num} has only {len(decile_rows)} rows,"
                    f" requested {n_per_decile}. Taking all."
                )
            sampled.extend(decile_rows)
        else:
            chosen_indices = rng.choice(
                len(decile_rows), size=n_per_decile, replace=False
            )
            sampled.extend(decile_rows[i] for i in chosen_indices)
    return sampled


def build_pool(categories: list[str] | None = None) -> list[PoolQuestion]:
    """Build the PopQA question pool for the requested categories.

    Loads and filters PopQA, assigns popularity deciles, samples
    SAMPLES_PER_DECILE rows per decile, and returns a list of PoolQuestion
    instances.
    """
    if categories is None:
        categories = list(CATEGORY_TO_PROPS.keys())

    rows = _load_popqa_filtered(categories)
    _assign_deciles(rows)
    sampled = _sample_per_decile(rows, SAMPLES_PER_DECILE, RANDOM_SEED)

    pool = []
    for row in sampled:
        question_text = row["question"]
        pq = PoolQuestion(
            question_id=f"popqa-{row['id']}",
            category=row["_category"],
            popqa_id=int(row["id"]),
            s_pop=float(row["s_pop"]),
            decile=int(row["decile"]),
            question=question_text,
            ground_truth_aliases=tuple(
                _parse_possible_answers(row.get("possible_answers", "[]"))
            ),
            subj=row["subj"],
            subj_qid=_qid_from_uri(row["s_uri"]),
            wiki_title=row.get("s_wiki_title") or "",
            question_enriched=question_text,
            subj_description=None,
            enrichment_status=None,
        )
        pool.append(pq)
    return pool


def save_pool(pool: list[PoolQuestion], path: Path) -> None:
    """Write a pool to a JSONL file, one record per line."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for pq in pool:
            f.write(json.dumps(pq.to_dict(), ensure_ascii=False) + "\n")


def load_pool(path: Path) -> list[PoolQuestion]:
    """Read a JSONL file produced by save_pool and return PoolQuestion instances."""
    pool = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                pool.append(PoolQuestion.from_dict(json.loads(line)))
    return pool


def build_and_save(
    output_path: Path, categories: list[str] | None = None
) -> list[PoolQuestion]:
    """Build the pool, persist it to output_path, and return it."""
    pool = build_pool(categories)
    save_pool(pool, output_path)
    return pool
