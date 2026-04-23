"""Modal vLLM backend for the GPT-OSS-20B correctness judge.

The judge parses GPT-OSS's harmony response format directly via the official
``openai-harmony`` library instead of regexing on decoded text. Harmony token
IDs come from vLLM's ``RequestOutput.outputs[0].token_ids`` and are passed to
``parse_messages_from_completion_tokens`` to recover structured ``Message``
objects; we then read the content of the ``final`` channel. This is the
pattern OpenAI's own cookbook recommends
(https://developers.openai.com/cookbook/articles/gpt-oss/run-vllm) and is
robust against harmony format revisions and analysis-channel content that
contains stray YES/NO tokens.

Local ``.venv`` does **not** need ``openai-harmony`` or ``vllm``: both imports
are lazy (inside ``@modal.enter()`` / ``@modal.method()``) so Python can load
this module during ``modal deploy`` without those packages installed.
"""
import sys
import time

import modal

JUDGE_MODEL = "openai/gpt-oss-20b"
JUDGE_VOLUME = "gpt-oss-20b-weights"
JUDGE_PROMPT_VERSION = "v5"
MAX_RETRIES = 5
RETRY_BASE_DELAY = 2.0

JUDGE_SYSTEM = (
    "Reasoning: low\n"
    "TASK: Decide whether a candidate answer refers to the same entity as "
    "any acceptable answer. The acceptable answers list is AUTHORITATIVE. "
    "Do NOT use your own knowledge to verify facts. "
    "Reply with exactly one word: YES or NO.\n"
    "CONTEXT: The candidate model was instructed to 'answer in one word.' "
    "This means candidates often give just a first name, surname, or "
    "single key term when the full answer is multi-word. "
    "Sometimes the model ignores the instruction and gives a full sentence. "
    "Judge the actual content regardless of length.\n"
    "ERR ON THE SIDE OF YES. When in doubt, say YES. The one-word "
    "constraint makes it hard for models to give complete answers, so "
    "be generous with partial matches.\n"
    "YES when: the candidate is a paraphrase, alias, nickname, or "
    "shortened form that could reasonably refer to the same entity. "
    "A first name, surname, or partial name that matches part of an "
    "acceptable answer is YES if the question context makes the "
    "reference clear. Example: candidate 'Adolphe' for acceptable "
    "'Adolphe Guillaumat' is YES (first name of the same person, "
    "truncated to one word). Candidate 'Gofraid' for "
    "'Gofraid mac Arailt' is YES.\n"
    "NO when: the candidate clearly refers to a DIFFERENT entity. "
    "Example: 'Thutmose II' for 'Thutmose III' is NO (different "
    "pharaoh, the numeral changes the identity). 'Herman' for "
    "'Adolphe Guillaumat' is NO (completely different name)."
)

JUDGE_USER_TEMPLATE = (
    "Question (for context only): {question}\n"
    "Acceptable answers: {aliases}\n"
    "Candidate answer: {answer}\n\n"
    "Does the candidate refer to the same entity as any acceptable answer? "
    "Reply YES or NO."
)

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install(
        "vllm>=0.6.3",
        "transformers>=4.44",
        "openai-harmony",
        "huggingface-hub",
        "hf-transfer",
    )
    .env({
        "HF_HUB_ENABLE_HF_TRANSFER": "1",
        "HF_HOME": "/cache/hf",
    })
)

volume = modal.Volume.from_name(JUDGE_VOLUME, create_if_missing=True)
app = modal.App("gpt-oss-20b-judge", image=image)


@app.cls(
    gpu="A100-80GB",
    volumes={"/cache": volume},
    scaledown_window=120,
    timeout=3600,
)
class JudgeVLLM:
    @modal.enter()
    def load(self):
        from openai_harmony import HarmonyEncodingName, load_harmony_encoding
        from vllm import LLM

        self.llm = LLM(
            model=JUDGE_MODEL,
            dtype="bfloat16",
            download_dir="/cache/hf",
        )
        self.tokenizer = self.llm.get_tokenizer()
        self.harmony_encoding = load_harmony_encoding(
            HarmonyEncodingName.HARMONY_GPT_OSS
        )

    @modal.method()
    def score_batch(
        self,
        items: list[dict],
    ) -> list[dict]:
        from openai_harmony import Role
        from vllm import SamplingParams

        prompt_texts = []
        for item in items:
            user_msg = JUDGE_USER_TEMPLATE.format(
                question=item["question"],
                aliases=", ".join(item["aliases"]),
                answer=item["answer"],
            )
            messages = [
                {"role": "system", "content": JUDGE_SYSTEM},
                {"role": "user", "content": user_msg},
            ]
            prompt_text = self.tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
            prompt_texts.append(prompt_text)

        # Uncapped: self-hosted, so we pay GPU-seconds not tokens, and any
        # cap risks truncating inside the harmony analysis channel before the
        # final verdict. None = up to the model's context length.
        params = SamplingParams(n=1, temperature=0.0, max_tokens=None)
        outputs = self.llm.generate(prompt_texts, params)

        results = []
        for out in outputs:
            token_ids = out.outputs[0].token_ids
            raw_text = out.outputs[0].text
            raw_trim = raw_text.strip()
            if len(raw_trim) > 400:
                raw_trim = raw_trim[:200] + " ... " + raw_trim[-200:]

            try:
                parsed = self.harmony_encoding.parse_messages_from_completion_tokens(
                    token_ids, role=Role.ASSISTANT
                )
            except Exception:
                results.append({
                    "raw": raw_trim,
                    "parseable": False,
                    "verdict": None,
                    "failure_kind": "harmony_parse_error",
                })
                continue

            final_messages = [
                m for m in parsed if getattr(m, "channel", None) == "final"
            ]
            if not final_messages:
                results.append({
                    "raw": raw_trim,
                    "parseable": False,
                    "verdict": None,
                    "failure_kind": "no_final_channel",
                })
                continue

            final_msg = final_messages[-1]
            content = final_msg.content
            if isinstance(content, list):
                final_text = "".join(
                    getattr(c, "text", "") for c in content
                )
            else:
                final_text = getattr(content, "text", "")
            final_text_upper = final_text.strip().upper()

            if final_text_upper.startswith("YES"):
                results.append({
                    "raw": raw_trim,
                    "parseable": True,
                    "verdict": True,
                    "failure_kind": None,
                })
            elif final_text_upper.startswith("NO"):
                results.append({
                    "raw": raw_trim,
                    "parseable": True,
                    "verdict": False,
                    "failure_kind": None,
                })
            else:
                results.append({
                    "raw": raw_trim,
                    "parseable": False,
                    "verdict": None,
                    "failure_kind": "final_channel_no_verdict",
                })
        return results


def score(
    items: list[dict],
) -> list[dict]:
    cls = modal.Cls.from_name("gpt-oss-20b-judge", "JudgeVLLM")
    remote = cls()

    last_exc = None
    for attempt in range(MAX_RETRIES):
        try:
            return remote.score_batch.remote(items)
        except Exception as exc:
            last_exc = exc
            if attempt < MAX_RETRIES - 1:
                delay = RETRY_BASE_DELAY ** (attempt + 1)
                print(f"[modal retry {attempt + 1}/{MAX_RETRIES}] {exc}", file=sys.stderr)
                time.sleep(delay)
            else:
                print(f"[modal retry {attempt + 1}/{MAX_RETRIES}] {exc}", file=sys.stderr)
                raise last_exc
