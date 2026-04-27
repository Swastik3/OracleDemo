"""Model registry mapping registry keys to backend dispatch configs."""
from typing import Callable

from circuit_oracle.hallucination_scaling.schemas import DirectQuestionRow

MODELS: dict[str, dict] = {
    "qwen3_4b": {
        "backend": "modal_vllm_qwen3",
        "model": "Qwen/Qwen3-4B",
        "registry_key": "qwen3_4b",
    },
    "claude_opus_4_6": {
        "backend": "anthropic",
        "model": "claude-opus-4-6",
        "registry_key": "claude_opus_4_6",
    },
    "gpt_5_4": {
        "backend": "openrouter",
        "model": "openai/gpt-5.4",
        "registry_key": "gpt_5_4",
    },
    "gemini_3_1_pro": {
        "backend": "openrouter",
        "model": "google/gemini-3.1-pro-preview",
        "registry_key": "gemini_3_1_pro",
    },
    "minimax_m_2_7": {
        "backend": "openrouter",
        "model": "minimax/minimax-m2.7",
        "registry_key": "minimax_m_2_7",
    },
}

ProbeFn = Callable[..., DirectQuestionRow]


def get_probe_fn(backend_name: str) -> ProbeFn:
    """Return the probe() callable for a backend, lazy-imported."""
    # Lazy imports prevent pulling in Modal app definitions or SDK side effects
    # when registry.py is imported by analysis scripts that don't need those deps.
    if backend_name == "anthropic":
        from circuit_oracle.hallucination_scaling.backends.anthropic import probe
        return probe
    if backend_name == "openrouter":
        from circuit_oracle.hallucination_scaling.backends.openrouter import probe
        return probe
    if backend_name == "modal_vllm_qwen3":
        from circuit_oracle.hallucination_scaling.backends.modal_vllm_qwen3 import probe
        return probe
    raise ValueError(f"Unknown backend: {backend_name}")


def get_config(registry_key: str) -> dict:
    """Return the dispatch config dict for the given registry key."""
    if registry_key not in MODELS:
        raise ValueError(
            f"Unknown registry key: {registry_key}. "
            f"Known keys: {sorted(MODELS.keys())}"
        )
    return MODELS[registry_key]
