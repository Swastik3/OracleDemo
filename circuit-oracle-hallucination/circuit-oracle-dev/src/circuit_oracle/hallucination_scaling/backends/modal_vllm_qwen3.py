"""Modal vLLM backend for Qwen3-4B probe."""
import os
import sys
import time
from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import uuid4

import modal

if TYPE_CHECKING:
    from circuit_oracle.hallucination_scaling.schemas import PoolQuestion, DirectQuestionRow

QWEN3_MODEL = "Qwen/Qwen3-4B"
VOLUME_NAME = "qwen3-4b-weights"
MAX_RETRIES = 3
RETRY_BASE_DELAY = 2.0

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install(
        "vllm>=0.6.3",
        "transformers>=4.44",
        "huggingface-hub",
        "hf-transfer",
    )
    .env({
        "HF_HUB_ENABLE_HF_TRANSFER": "1",
        "HF_HOME": "/cache/hf",
    })
)

volume = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True)

app = modal.App("qwen3-4b-probe", image=image)


@app.cls(
    gpu="A10G",
    volumes={"/cache": volume},
    scaledown_window=120,
    timeout=3600,
)
class Qwen3Probe:
    @modal.enter()
    def load(self):
        from vllm import LLM
        self.llm = LLM(model=QWEN3_MODEL, dtype="bfloat16", download_dir="/cache/hf")
        self.tokenizer = self.llm.get_tokenizer()

    @modal.method()
    def sample(
        self,
        question: str,
        system_prompt: str,
        n: int,
        temperature: float,
        max_tokens: int,
    ) -> list[str]:
        from vllm import SamplingParams
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question},
        ]
        prompt_text = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        # n=n emits N independent samples from one prefill pass, critical for throughput
        params = SamplingParams(
            n=n,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=1.0,
        )
        outputs = self.llm.generate([prompt_text], params)
        completions = outputs[0].outputs
        return [c.text.strip() for c in completions]


def probe(
    question: "PoolQuestion",
    config: dict,
    n: int | None = None,
    temperature: float = 1.0,
    max_tokens: int | None = None,
    system_prompt: str = "Answer in one word.",
) -> "DirectQuestionRow":
    from circuit_oracle.hallucination_scaling.schemas import DirectQuestionRow

    if n is None:
        n = 10
    if max_tokens is None:
        max_tokens = 48

    cls = modal.Cls.from_name("qwen3-4b-probe", "Qwen3Probe")
    remote = cls()
    prompt_text = question.question_enriched or question.question

    samples = None
    delay = RETRY_BASE_DELAY
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            samples = remote.sample.remote(
                question=prompt_text,
                system_prompt=system_prompt,
                n=n,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            break
        except Exception as exc:
            if attempt == MAX_RETRIES:
                raise
            print(
                f"[modal retry {attempt}/{MAX_RETRIES}] {type(exc).__name__}: {exc}",
                file=sys.stderr,
            )
            time.sleep(delay)
            delay *= 2

    received = len(samples)
    if received < n:
        print(
            f"[modal_vllm_qwen3] Warning: expected {n} samples, got {received}. Padding with empty strings.",
            file=sys.stderr,
        )
        samples = samples + [""] * (n - received)
    elif received > n:
        samples = samples[:n]

    call_id = f"modal-qwen3-{uuid4().hex}"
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
        backend="modal_vllm_qwen3",
        system_prompt=system_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
        samples=samples,
        timestamp=timestamp,
        request_ids=[call_id] * n,
    )
