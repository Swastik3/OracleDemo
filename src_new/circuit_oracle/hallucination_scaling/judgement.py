"""Judgement loop for Phase 1 direct-question results."""
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from tqdm import tqdm

from circuit_oracle.hallucination_scaling.backends.modal_vllm_judge import (
    JUDGE_MODEL,
    JUDGE_PROMPT_VERSION,
    score,
)
from circuit_oracle.hallucination_scaling.schemas import (
    JudgementFailureRow,
    JudgementRow,
)


def is_answer_correct(answer: str, possible_answers: list[str]) -> bool:
    """Case-insensitive bidirectional substring match."""
    answer_clean = answer.lower().strip(" .,!?\"'")
    for alias in possible_answers:
        alias_clean = alias.lower().strip(" .,!?\"'")
        if alias_clean in answer_clean or answer_clean in alias_clean:
            return True
    return False


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run_judgement_loop(
    direct_question_path: Path,
    output_path: Path,
    failures_path: Path,
    deciles: list[int] | None = None,
    categories: list[str] | None = None,
    force: bool = False,
    batch_size: int = 500,
) -> None:
    """Run the judgement loop over a direct-question JSONL file.

    Rows are packed into chunks of ~batch_size (question, answer) pairs and
    sent to the Modal judge in a single ``score()`` call per chunk. vLLM's
    continuous batching keeps the GPU saturated at ~max_num_seqs concurrent
    sequences, so larger batches amortize RPC overhead. Row atomicity is
    preserved: a row's unique answers never split across chunks, so each row
    either fully lands in the main output or fully lands in the failures
    sidecar. Any row the judge cannot handle (retriable exception or parser
    failure) is written to ``failures_path`` instead of ``output_path``, and
    re-running the script naturally retries it since the main output is the
    sole source of truth for the idempotency check.
    """
    rows_with_lineno: list[tuple[int, dict]] = []
    with open(direct_question_path, "r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                rows_with_lineno.append((lineno, json.loads(line)))
            except json.JSONDecodeError:
                print(
                    f"Warning: skipping malformed JSON on line {lineno} of {direct_question_path}",
                    file=sys.stderr,
                )

    if deciles is not None:
        decile_set = set(deciles)
        rows_with_lineno = [
            (ln, r) for ln, r in rows_with_lineno if r["decile"] in decile_set
        ]

    if categories is not None:
        category_set = set(categories)
        rows_with_lineno = [
            (ln, r) for ln, r in rows_with_lineno if r["category"] in category_set
        ]

    seen: set[str] = set()
    if not force and output_path.exists():
        with open(output_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    seen.add(json.loads(line)["question_id"])
                except (json.JSONDecodeError, KeyError):
                    pass

    rows_with_lineno = [
        (ln, r) for ln, r in rows_with_lineno if r["question_id"] not in seen
    ]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    failures_path.parent.mkdir(parents=True, exist_ok=True)

    prepared: list[dict] = []
    for lineno, probe_row in rows_with_lineno:
        unique_counter = Counter(probe_row["samples"])
        unique_answers = dict(unique_counter)
        if not unique_answers:
            continue
        substring_verdicts = {
            a: is_answer_correct(a, probe_row["ground_truth_aliases"])
            for a in unique_answers
        }
        prepared.append(
            {
                "lineno": lineno,
                "probe_row": probe_row,
                "unique_answers": unique_answers,
                "substring_verdicts": substring_verdicts,
            }
        )

    # Greedy row-atomic chunking. Emit a chunk when adding the next row
    # would exceed batch_size pairs, so a row's unique answers never split
    # across chunks. A row with more unique answers than batch_size still
    # goes in its own chunk (it just exceeds the soft cap).
    chunks: list[list[dict]] = []
    current: list[dict] = []
    current_pair_count = 0
    for row in prepared:
        n_pairs = len(row["unique_answers"])
        if current and current_pair_count + n_pairs > batch_size:
            chunks.append(current)
            current = []
            current_pair_count = 0
        current.append(row)
        current_pair_count += n_pairs
    if current:
        chunks.append(current)

    total_judged = 0
    total_skipped = len(seen)
    parser_failed = 0
    retriable_failed = 0
    parser_failure_log: list[
        tuple[int, str, dict[str, dict[str, str]]]
    ] = []

    total_rows = sum(len(c) for c in chunks)
    total_pairs = sum(
        sum(len(r["unique_answers"]) for r in c) for c in chunks
    )

    with open(output_path, "a", encoding="utf-8") as out_f, open(
        failures_path, "a", encoding="utf-8"
    ) as fail_f:
        pbar = tqdm(
            total=total_rows,
            desc=(
                f"Judging ({len(chunks)} chunks, "
                f"{total_pairs} pairs, batch_size={batch_size})"
            ),
        )
        for chunk in chunks:
            judge_items: list[dict] = []
            pair_owners: list[tuple[int, str]] = []
            for row_idx, row in enumerate(chunk):
                for a in row["unique_answers"]:
                    judge_items.append(
                        {
                            "question": row["probe_row"]["question"],
                            "aliases": row["probe_row"]["ground_truth_aliases"],
                            "answer": a,
                        }
                    )
                    pair_owners.append((row_idx, a))

            try:
                score_results = score(judge_items)
                if len(score_results) != len(judge_items):
                    raise RuntimeError(
                        f"judge returned {len(score_results)} results for {len(judge_items)} items"
                    )
            except Exception as exc:
                print(
                    f"[retriable] chunk of {len(chunk)} rows "
                    f"({len(judge_items)} pairs) failed: {exc}",
                    file=sys.stderr,
                )
                for row in chunk:
                    probe_row = row["probe_row"]
                    failure_row = JudgementFailureRow(
                        question_id=probe_row["question_id"],
                        model=probe_row["model"],
                        failure_type="retriable",
                        question=probe_row["question"],
                        ground_truth_aliases=probe_row["ground_truth_aliases"],
                        unique_answers=row["unique_answers"],
                        substring_verdicts=row["substring_verdicts"],
                        raw_judge_outputs=None,
                        failure_kinds=None,
                        exception=f"{type(exc).__name__}: {exc}",
                        judge_model=JUDGE_MODEL,
                        judge_prompt_version=JUDGE_PROMPT_VERSION,
                        timestamp=_now_iso(),
                    )
                    fail_f.write(json.dumps(failure_row.to_dict()) + "\n")
                    retriable_failed += 1
                fail_f.flush()
                pbar.update(len(chunk))
                continue

            per_row_results: list[list[tuple[str, dict]]] = [[] for _ in chunk]
            for (row_idx, answer), result in zip(pair_owners, score_results):
                per_row_results[row_idx].append((answer, result))

            for row_idx, row in enumerate(chunk):
                probe_row = row["probe_row"]
                unique_answers = row["unique_answers"]
                substring_verdicts = row["substring_verdicts"]
                results_for_row = per_row_results[row_idx]

                raw_outputs = {a: r["raw"] for a, r in results_for_row}

                unparseable_info = {
                    a: {"raw": r["raw"], "failure_kind": r["failure_kind"]}
                    for a, r in results_for_row
                    if not r["parseable"]
                }

                if unparseable_info:
                    failure_kinds = {
                        a: info["failure_kind"] for a, info in unparseable_info.items()
                    }
                    failure_row = JudgementFailureRow(
                        question_id=probe_row["question_id"],
                        model=probe_row["model"],
                        failure_type="parser",
                        question=probe_row["question"],
                        ground_truth_aliases=probe_row["ground_truth_aliases"],
                        unique_answers=unique_answers,
                        substring_verdicts=substring_verdicts,
                        raw_judge_outputs=raw_outputs,
                        failure_kinds=failure_kinds,
                        exception=None,
                        judge_model=JUDGE_MODEL,
                        judge_prompt_version=JUDGE_PROMPT_VERSION,
                        timestamp=_now_iso(),
                    )
                    fail_f.write(json.dumps(failure_row.to_dict()) + "\n")
                    parser_failed += 1
                    parser_failure_log.append(
                        (row["lineno"], probe_row["question_id"], unparseable_info)
                    )
                    continue

                llm_verdicts = {a: r["verdict"] for a, r in results_for_row}
                final_verdicts = llm_verdicts

                total = sum(unique_answers.values())
                correct_count = sum(
                    count for a, count in unique_answers.items() if final_verdicts[a]
                )
                p_correct = correct_count / total if total > 0 else 0.0

                dominant_answer = min(
                    unique_answers,
                    key=lambda a: (-unique_answers[a], a),
                )

                wrong_answers = {
                    a: c for a, c in unique_answers.items() if not final_verdicts[a]
                }
                if wrong_answers:
                    dominant_wrong_answer: str | None = min(
                        wrong_answers,
                        key=lambda a: (-wrong_answers[a], a),
                    )
                else:
                    dominant_wrong_answer = None

                judgement_row = JudgementRow(
                    question_id=probe_row["question_id"],
                    model=probe_row["model"],
                    unique_answers=unique_answers,
                    substring_verdicts=substring_verdicts,
                    llm_verdicts=llm_verdicts,
                    final_verdicts=final_verdicts,
                    p_correct=p_correct,
                    dominant_answer=dominant_answer,
                    dominant_wrong_answer=dominant_wrong_answer,
                    judge_model=JUDGE_MODEL,
                    judge_prompt_version=JUDGE_PROMPT_VERSION,
                    timestamp=_now_iso(),
                )

                out_f.write(json.dumps(judgement_row.to_dict()) + "\n")
                total_judged += 1

            out_f.flush()
            fail_f.flush()
            pbar.update(len(chunk))
        pbar.close()

    total_failed = parser_failed + retriable_failed
    print(
        f"Done. judged={total_judged}, skipped_seen={total_skipped}, "
        f"failures={total_failed}, output={output_path}"
    )
    if total_failed:
        print(f"  parser: {parser_failed}")
        print(f"  retriable: {retriable_failed}")
        print(f"  sidecar: {failures_path}")
    if parser_failure_log:
        kind_counts: dict[str, int] = {}
        for _, _, items in parser_failure_log:
            for info in items.values():
                k = info["failure_kind"] or "unknown"
                kind_counts[k] = kind_counts.get(k, 0) + 1
        print("Parser failures by kind:")
        for k in sorted(kind_counts):
            print(f"  {k}: {kind_counts[k]}")
        print("Parser failure details (first 20 rows):")
        cap = 20
        for ln, qid, items in parser_failure_log[:cap]:
            for a, info in items.items():
                print(
                    f"  line {ln}  {qid}  kind={info['failure_kind']}  answer={a!r}  raw={info['raw']!r}"
                )
        if len(parser_failure_log) > cap:
            print(
                f"  ... and {len(parser_failure_log) - cap} more rows (see sidecar)"
            )
