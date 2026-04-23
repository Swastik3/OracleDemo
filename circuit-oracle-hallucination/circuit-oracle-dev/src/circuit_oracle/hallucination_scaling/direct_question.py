"""Probe loop for Phase 1 direct-question runs."""
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from tqdm import tqdm

from circuit_oracle.hallucination_scaling.pool import load_pool
from circuit_oracle.hallucination_scaling.registry import get_config, get_probe_fn
from circuit_oracle.hallucination_scaling.schemas import PoolQuestion

_API_KEY_ERRORS = (
    'ANTHROPIC_API_KEY is not set',
    'OPENROUTER_API_KEY is not set',
)


def run_probe_loop(
    registry_key: str,
    pool_path: Path,
    output_path: Path,
    deciles: list[int] | None = None,
    categories: list[str] | None = None,
    force: bool = False,
    n: int | None = None,
    temperature: float = 1.0,
    max_tokens: int | None = None,
    system_prompt: str = "Answer in one word.",
    concurrency: int = 1,
) -> None:
    """Run the probe loop for one model against the frozen pool."""
    config = get_config(registry_key)
    probe_fn = get_probe_fn(config["backend"])

    pool = load_pool(pool_path)
    full_pool_size = len(pool)

    if deciles is not None:
        decile_set = set(deciles)
        pool = [q for q in pool if q.decile in decile_set]

    if categories is not None:
        category_set = set(categories)
        pool = [q for q in pool if q.category in category_set]

    filtered_size = len(pool)

    seen: set[str] = set()
    if not force and output_path.exists():
        with output_path.open("r", encoding="utf-8") as fh:
            lines = fh.readlines()
        for line in lines:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
                seen.add(row["question_id"])
            except json.JSONDecodeError:
                pass

    questions_to_probe = [q for q in pool if q.question_id not in seen]
    skipped = filtered_size - len(questions_to_probe)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Modal backend does server-side n-batching inside a single remote container;
    # parallelising question-level calls would just spin up multiple containers
    # and waste GPU time. Force concurrency=1 regardless of the CLI value.
    if config["backend"] == "modal_vllm_qwen3":
        effective_concurrency = 1
    else:
        effective_concurrency = max(1, concurrency)

    def _probe_one(question: PoolQuestion):
        return probe_fn(
            question,
            config,
            n=n,
            temperature=temperature,
            max_tokens=max_tokens,
            system_prompt=system_prompt,
        )

    def _is_fatal(exc: Exception) -> bool:
        if not isinstance(exc, RuntimeError):
            return False
        msg = str(exc)
        return any(key_err in msg for key_err in _API_KEY_ERRORS)

    probed = 0
    failures = 0

    with output_path.open("a", encoding="utf-8") as fh:
        if effective_concurrency <= 1:
            for question in tqdm(questions_to_probe, desc=registry_key):
                try:
                    row = _probe_one(question)
                    fh.write(json.dumps(row.to_dict()) + "\n")
                    fh.flush()
                    probed += 1
                except Exception as exc:
                    if _is_fatal(exc):
                        print(f"Configuration error: {exc}", file=sys.stderr)
                        print("Aborting run.", file=sys.stderr)
                        sys.exit(1)
                    print(
                        f"{type(exc).__name__} on question_id={question.question_id}: {exc}",
                        file=sys.stderr,
                    )
                    failures += 1
        else:
            write_lock = threading.Lock()
            abort_exc: Exception | None = None
            desc = f"{registry_key} [c={effective_concurrency}]"
            with ThreadPoolExecutor(max_workers=effective_concurrency) as ex:
                future_to_q = {ex.submit(_probe_one, q): q for q in questions_to_probe}
                for fut in tqdm(as_completed(future_to_q), total=len(future_to_q), desc=desc):
                    question = future_to_q[fut]
                    try:
                        row = fut.result()
                    except Exception as exc:
                        if _is_fatal(exc):
                            abort_exc = exc
                            for f in future_to_q:
                                f.cancel()
                            break
                        print(
                            f"{type(exc).__name__} on question_id={question.question_id}: {exc}",
                            file=sys.stderr,
                        )
                        failures += 1
                        continue
                    with write_lock:
                        fh.write(json.dumps(row.to_dict()) + "\n")
                        fh.flush()
                    probed += 1
            if abort_exc is not None:
                print(f"Configuration error: {abort_exc}", file=sys.stderr)
                print("Aborting run.", file=sys.stderr)
                sys.exit(1)

    print(
        f"Pool size: {full_pool_size} total, {filtered_size} after filters. "
        f"Skipped (already seen): {skipped}. "
        f"Probed: {probed}. "
        f"Failures: {failures}. "
        f"Output: {output_path}"
    )
