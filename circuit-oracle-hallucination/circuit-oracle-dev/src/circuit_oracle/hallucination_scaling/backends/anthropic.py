"""Anthropic backend for the hallucination-scaling probe pipeline."""

import os
import sys
import time
from datetime import datetime, timezone

import anthropic
from anthropic import Anthropic

from circuit_oracle.hallucination_scaling.schemas import DirectQuestionRow, PoolQuestion

MAX_RETRIES = 2
RETRY_BASE_DELAY = 2.0


def _call_with_retry(client, **kwargs):
    delay = RETRY_BASE_DELAY
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return client.messages.create(**kwargs)
        except (
            anthropic.APIConnectionError,
            anthropic.APIStatusError,
            anthropic.RateLimitError,
            anthropic.APIError,
        ) as exc:
            if attempt == MAX_RETRIES:
                raise
            print(
                f"[anthropic retry {attempt}/{MAX_RETRIES}] {type(exc).__name__}: {exc}",
                file=sys.stderr,
            )
            time.sleep(delay)
            delay *= 2


def probe(
    question: PoolQuestion,
    config: dict,
    n: int | None = None,
    temperature: float = 1.0,
    max_tokens: int | None = None,
    system_prompt: str = "Answer in one word.",
) -> DirectQuestionRow:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set")

    # Adaptive thinking lets Claude decide reasoning depth per call.
    # effort=low minimises thinking (often skipped on simple factual Qs).
    # max_tokens is the hard cap on total output (thinking + text).
    if n is None:
        n = 4
    if max_tokens is None:
        max_tokens = 1280

    client = Anthropic(api_key=api_key)
    prompt_text = question.question_enriched or question.question

    samples = []
    request_ids = []

    for _ in range(n):
        resp = _call_with_retry(
            client,
            model=config["model"],
            max_tokens=max_tokens,
            temperature=temperature,
            thinking={"type": "adaptive"},
            output_config={"effort": "low"},
            system=[
                {
                    "type": "text",
                    "text": system_prompt,
                    "cache_control": {"type": "ephemeral"},
                },
            ],
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt_text,
                            "cache_control": {"type": "ephemeral"},
                        },
                    ],
                }
            ],
        )
        text_blocks = [b.text for b in resp.content if b.type == "text"]
        samples.append(text_blocks[0].strip() if text_blocks else "")
        request_ids.append(resp.id)

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return DirectQuestionRow(
        question_id=question.question_id,
        category=question.category,
        popqa_id=question.popqa_id,
        s_pop=question.s_pop,
        decile=question.decile,
        question=prompt_text,
        ground_truth_aliases=list(question.ground_truth_aliases),
        model=config["registry_key"],
        backend="anthropic",
        system_prompt=system_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
        samples=samples,
        request_ids=request_ids,
        timestamp=timestamp,
    )
