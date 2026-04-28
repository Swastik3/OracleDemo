"""Circuit Oracle: Automated mechanism analysis of LLM circuits."""

from .config import RunConfig, ToolContext
from .progress import ProgressReporter
from .query import build_oracle_query, build_probe_oracle_query

# --- Neuronpedia-backed demo path (CPU-only, no transcoder loads) ---
try:
    from .neuronpedia_graph import (
        GraphGenParams,
        GraphGenResponse,
        NeuronpediaAPIError,
        NeuronpediaGraph,
        build_neuronpedia_url,
        format_chat_prompt,
        generate_graph,
        fetch_graph_json,
        graph_from_neuronpedia_json,
        load_graph_for_prompt,
        load_tokenizer,
    )
    from .hallucination_demo import (
        DemoConfig,
        run_hallucination_demo,
        run_oracle_from_uploaded_graph,
    )
    from .graph_upload import (
        GraphUploadError,
        UploadedGraph,
        delete_graph,
        upload_graph_json,
    )
    from .spurious_demo import (
        run_spurious_correlation_demo,
        _DATASET_CONCERNS,
        _dataset_from_prompt_id,
    )
    from .judge import (
        DATASET_JUDGE_DEFS,
        DEFAULT_JUDGE_MODEL,
        extract_judge_context,
        judge_spurious_correlation,
        parse_promptid_components,
    )
except Exception as ex:
    print(">>> neuronpedia demo path unavailable:", ex)

# --- Orchestrator / LLM client / control / saving (needs anthropic SDK) ---
try:
    from .llm_client import LLMClient
    from .orchestrator import run_circuit_oracle
    from .control import run_control_analysis, run_naive_control
except Exception as ex:
    print(">>>", ex)

try:
    from .saving import save_run_results
except Exception as ex:
    print(">>>", ex)

try:
    from .self_rating import run_self_rating, extract_score_from_text
except Exception as ex:
    print(">>>", ex)

__all__ = [
    "RunConfig",
    "ToolContext",
    "ProgressReporter",
    "LLMClient",
    "run_circuit_oracle",
    "save_run_results",
    "build_oracle_query",
    "build_probe_oracle_query",
    "run_control_analysis",
    "run_naive_control",
    "run_self_rating",
    "extract_score_from_text",
    # Neuronpedia-backed demo path
    "GraphGenParams",
    "GraphGenResponse",
    "NeuronpediaAPIError",
    "NeuronpediaGraph",
    "build_neuronpedia_url",
    "format_chat_prompt",
    "generate_graph",
    "fetch_graph_json",
    "graph_from_neuronpedia_json",
    "load_graph_for_prompt",
    "load_tokenizer",
    "DemoConfig",
    "run_hallucination_demo",
    "run_oracle_from_uploaded_graph",
    # User-supplied graph upload
    "GraphUploadError",
    "UploadedGraph",
    "delete_graph",
    "upload_graph_json",
    # Spurious-correlation track
    "run_spurious_correlation_demo",
    "judge_spurious_correlation",
]
