"""OpenRouter backend for Phase 1 direct-question probing."""

import os
import sys
import time
from datetime import datetime, timezone
from uuid import uuid4

import openai
from openai import OpenAI

from circuit_oracle.hallucination_scaling.schemas import DirectQuestionRow, PoolQuestion

MAX_RETRIES = 2
RETRY_BASE_DELAY = 2.0
REQUEST_TIMEOUT = 120.0


def _make_client() -> OpenAI:
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY is not set")
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
        timeout=REQUEST_TIMEOUT,
    )


def _call_with_retry(client: OpenAI, **kwargs) -> openai.types.chat.ChatCompletion:
    delay = RETRY_BASE_DELAY
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return client.chat.completions.create(**kwargs)
        except (
            openai.APIError,
            openai.APIConnectionError,
            openai.RateLimitError,
            openai.APIStatusError,
        ) as exc:
            if attempt == MAX_RETRIES:
                raise
            print(f"[openrouter retry {attempt}/{MAX_RETRIES}] {exc}", file=sys.stderr)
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
    if n is None:
        n = 4
    if max_tokens is None:
        max_tokens = 8192

    client = _make_client()
    prompt_text = question.question_enriched or question.question
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt_text},
    ]
    # Reasoning at minimum effort across all OpenRouter models. Gemini 3.x and
    # MiniMax M2.7 require reasoning to be enabled; "minimal" is the lowest
    # accepted level. exclude=True strips the trace from the response content
    # but the tokens still draw from max_tokens. MiniMax M2 cannot fully
    # disable thinking and burns through small budgets — 8192 is the safety
    # margin for its long reasoning tail.
    extra_body = {"reasoning": {"effort": "minimal", "exclude": True}}

    def _one_call() -> tuple[str, str, str]:
        resp = _call_with_retry(
            client,
            model=config["model"],
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
            extra_body=extra_body,
        )
        choice = resp.choices[0]
        content = choice.message.content
        sample = content.strip() if content is not None else ""
        request_id = resp.id if resp.id else f"openrouter-{uuid4().hex}"
        finish_reason = choice.finish_reason or "unknown"
        return sample, request_id, finish_reason

    # Samples are drawn serially here; concurrency is driven at the question level
    # by run_probe_loop so total in-flight HTTP calls match the caller's budget.
    results = [_one_call() for _ in range(n)]

    samples = [r[0] for r in results]
    request_ids = [r[1] for r in results]
    finish_reasons = [r[2] for r in results]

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
        backend="openrouter",
        system_prompt=system_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
        samples=samples,
        timestamp=timestamp,
        request_ids=request_ids,
        finish_reasons=finish_reasons,
    )
