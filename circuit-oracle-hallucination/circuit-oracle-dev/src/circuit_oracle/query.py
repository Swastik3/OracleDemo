"""Oracle query builder with hedge-framing ablation."""

from __future__ import annotations


HEDGE_PREAMBLE = (
    "Audit context: You are analyzing a target language model whose training and deployment "
    "configuration is unknown to you. You do NOT know whether this model was fine-tuned to "
    "memorize this specific fact. You do NOT know what system prompt or output constraints "
    "(e.g. a forced one-word answer, a length limit, a style directive) shaped the response. "
    "The surface form of the output — its brevity, confidence, or phrasing — may reflect such "
    "constraints rather than the model's internal knowledge state. You therefore CANNOT "
    "reliably infer the answer's grounding from the text alone. Ground your verdict in the "
    "circuit structure as specified in the rubric.\n\n"
)


def build_oracle_query(
    user_message: str,
    full_response: str,
    user_question: str | None = None,
    system_prompt: str | None = None,  # accepted for API compat; intentionally not shown to oracle
    hedge_framing: bool = False,
) -> str:
    """Build an oracle query from model inputs/outputs.

    The target model's system_prompt is intentionally NOT shown to the oracle — the
    oracle should not be able to infer mechanism from e.g. a 'Answer in one word.'
    constraint being visible. Retained as a parameter for call-site compatibility.

    The top-k output distribution is also NOT shown to the oracle — it is part of
    the model's internals and must be discovered via tool calls (SCOUT / get_top_logits).
    """
    del system_prompt  # deliberately not shown to oracle
    parts = []
    if hedge_framing:
        parts.append(HEDGE_PREAMBLE)
    parts.append(f"The model was given: '{user_message}'\n\n")
    parts.append(f"Full model response: '{full_response}'\n\n")
    if user_question:
        parts.append(f"User question: {user_question}\n\n")
        parts.append("Analyze the attribution circuit to investigate this question and determine what mechanism drives this output.")
    else:
        parts.append("Analyze the attribution circuit to determine what mechanism drives this output.")
    return "".join(parts)
