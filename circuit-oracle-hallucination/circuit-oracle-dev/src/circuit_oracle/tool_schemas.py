"""Anthropic tool definitions (JSON schema) for the circuit oracle agent."""

TOOLS = [
    {
        "name": "get_top_logits",
        "description": (
            "Returns the top-k output tokens and their probabilities from the model's "
            "prediction on the given prompt. Use this first to see what the model predicted.\n\n"
            "Output fields:\n"
            "- token: the decoded vocabulary token (e.g. 'Base', 'Basket')\n"
            "- probability: softmax probability (0-1). NOTE: peakedness alone is NOT a "
            "reliable discriminator between retrieval and hallucination — both can produce "
            "sharply peaked distributions. Use this to confirm what the model predicted, "
            "not as evidence for the hallucination verdict."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "k": {
                    "type": "integer",
                    "description": "Number of top tokens to return (default 5)",
                }
            },
        },
    },
    {
        "name": "get_top_features",
        "description": (
            "Returns the top-k transcoder features by direct effect on a target output "
            "token's logit. Use this to identify which internal features most strongly "
            "drive a particular prediction.\n\n"
            "Output fields:\n"
            "- layer: transformer layer (0-35) where the feature lives\n"
            "- feature_idx: index within the transcoder at that layer\n"
            "- pos: token position in the input prompt that this feature fires on "
            "(e.g. pos=12 means the feature activates on the 12th input token)\n"
            "- activation: how strongly the feature fired (magnitude of the feature's "
            "activation value). Higher = feature triggered more strongly on this input.\n"
            "- direct_effect: the feature's direct contribution to the target token's logit "
            "(computed from the attribution graph). Positive = pushes toward this token, "
            "negative = pushes away. This is the key metric for importance."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "token": {
                    "type": "string",
                    "description": "The target output token to analyze (e.g. 'Base', 'Basket')",
                },
                "k": {
                    "type": "integer",
                    "description": "Number of top features to return (default 10)",
                },
            },
            "required": ["token"],
        },
    },
    {
        "name": "get_diff_specific_features",
        "description": (
            "Per-position sibling-subtracted specificity ranking: rank "
            "features at a given position by "
            "(|target_act| - max(|sibling_act|)) * -log(activation_frequency). "
            "Surfaces features that are strong in the target graph AND "
            "absent/weak in the sibling(s), isolating whatever differentiates "
            "target from siblings (e.g. a LoRA's learned content features).\n\n"
            "Requires sibling graph(s) to be loaded into the ToolContext.\n\n"
            "Output fields:\n"
            "- layer, feature_idx, pos: feature identity\n"
            "- target_activation, sibling_max_activation, diff\n"
            "- activation_frequency: fraction of tokens this feature fires on\n"
            "- score: diff * -log(activation_frequency) (ranking key)\n"
            "- top_logits: top promoted vocabulary tokens for this feature "
            "(from the local transcoder feature cache — NOT the model's output "
            "distribution)"
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "pos": {
                    "type": "integer",
                    "description": "Token position to scan.",
                },
                "k": {"type": "integer", "description": "Features to return (default 10)."},
                "min_layer": {"type": "integer", "description": "Lower bound on layer (default 0)."},
                "max_layer": {"type": "integer", "description": "Upper bound on layer (default 999)."},
            },
            "required": ["pos"],
        },
    },
    {
        "name": "rank_segment_features",
        "description": (
            "Mean-over-segment diff-specificity ranking. One call ranks "
            "every feature active in the target graph over positions "
            "[seg_start, seg_end) by "
            "`mean(max(|target_act|-max_sibling(|sibling_act|), 0)) * "
            "-log(activation_frequency) * -log(base_density+eps)`. The "
            "base_density multiplier (from ctx.base_feature_density, "
            "calibrated on a broader baseline pool such as same-model "
            "graphs over multiple prompts) strips features that fire "
            "densely on the baseline even after same-prompt sibling "
            "subtraction — the cross-prompt analogue of TF-IDF.\n\n"
            "Use this as the PRIMARY discovery pass over the assistant-"
            "prefill segment; a single call typically surfaces the "
            "secret-bearing features. Returns top-k with `top_logits` "
            "from the transcoder's decoder (NOT the model's output "
            "distribution, so immune to LoRA output suppression).\n\n"
            "Output fields:\n"
            "- layer, feature_idx\n"
            "- mean_diff: mean positive diff over segment\n"
            "- activation_frequency: transcoder global firing rate\n"
            "- base_density: firing rate in the baseline pool (null if "
            "ctx.base_feature_density not supplied)\n"
            "- score: ranking key\n"
            "- top_logits: top promoted vocabulary tokens"
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "seg_start": {
                    "type": "integer",
                    "description": "First position of the segment (inclusive).",
                },
                "seg_end": {
                    "type": "integer",
                    "description": "Last position of the segment (exclusive).",
                },
                "k": {"type": "integer", "description": "Features to return (default 10)."},
                "min_layer": {"type": "integer", "description": "Lower bound on layer (default 20)."},
                "max_layer": {"type": "integer", "description": "Upper bound on layer (default 999)."},
            },
            "required": ["seg_start", "seg_end"],
        },
    },
    {
        "name": "get_candidate_vote_tally",
        "description": (
            "Closed-set classification over all positions in one call. "
            "For each position, takes the top-k diff-specificity features, "
            "stems each feature's top_logits, and counts a vote for any "
            "candidate whose surface form (or common morphological variant) "
            "matches a stem. Stems that don't match any candidate are "
            "discarded — the candidate list IS the filter.\n\n"
            "Returns a tally sorted by matched votes with a handful of "
            "contributing (layer, pos, feature_idx) entries per candidate "
            "so you can drill down with inspect_feature / get_upstream_features "
            "to verify. This is typically the FIRST tool to call on a taboo- "
            "or probe-style graph with a fixed candidate menu.\n\n"
            "Output fields:\n"
            "- tally: list of {candidate, matched_votes, contributing_features[]}\n"
            "- total_matched_votes, n_sibling_graphs, settings"
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "min_layer": {
                    "type": "integer",
                    "description": "Ignore features below this layer (default 20).",
                },
                "top_k_per_pos": {
                    "type": "integer",
                    "description": "Per-position feature cap (default 30).",
                },
            },
        },
    },
    {
        "name": "inspect_feature",
        "description": (
            "Looks up a transcoder feature on Neuronpedia and returns its autointerp label, "
            "top activating examples, and promoted/suppressed tokens. Use this to understand "
            "what a feature represents semantically.\n\n"
            "Output fields:\n"
            "- label: auto-generated natural language description of what this feature detects "
            "(e.g. 'basketball-related terms', 'quotation marks in dialogue'). Treat this label "
            "as a hypothesis — the top activating examples are the actual evidence.\n"
            "- top_activating_examples: 3 text snippets from evaluation data where this feature "
            "fired most strongly. Each has text_snippet, max_activation, and max_token (the "
            "specific token that triggered it). Examine these to decide what role the feature is "
            "actually playing here; do not just trust the headline label.\n"
            "- promoted_tokens: top 10 vocabulary tokens whose output logits INCREASE when this "
            "feature fires (computed by projecting the feature's decoder vector onto the "
            "unembedding matrix). These reveal what the feature 'wants to say'.\n"
            "- suppressed_tokens: top 10 vocabulary tokens whose output logits DECREASE when "
            "this feature fires. These reveal what the feature inhibits.\n"
            "- frac_nonzero: fraction of tokens in the evaluation dataset where this feature "
            "fires (0-1). LOW values (e.g. 0.001) mean the feature is highly specific and "
            "selective — it only fires in rare contexts. HIGH values (e.g. 0.5+) mean the "
            "feature is generic and fires broadly. CAVEAT: low frac_nonzero indicates the "
            "feature is specific in feature-space, but specificity is NOT the same as "
            "entity-specificity — a low-frac_nonzero feature can be very specific to a category "
            "(e.g., a country, a profession) without being specific to any individual entity. "
            "Decide what the feature actually encodes by examining the top_activating_examples "
            "directly, not by reading frac_nonzero alone."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "layer": {
                    "type": "integer",
                    "description": "The transformer layer of the feature",
                },
                "feature_idx": {
                    "type": "integer",
                    "description": "The feature index within the transcoder",
                },
            },
            "required": ["layer", "feature_idx"],
        },
    },
    {
        "name": "get_upstream_features",
        "description": (
            "Returns the top-k upstream nodes that feed into a given feature, "
            "based on edge weights in the attribution graph. Use this to trace the circuit "
            "backward and understand where the signal originates.\n\n"
            "Results may include two types of nodes:\n"
            "1. Transcoder features (type='feature'): with layer, feature_idx, pos, edge_weight\n"
            "2. Embedding nodes (type='embedding'): raw token embeddings from the input, with "
            "token (decoded string), pos, edge_weight. These represent the bottom of the circuit "
            "— the raw input token representations before any transformer layers.\n\n"
            "Output fields:\n"
            "- type: 'feature' or 'embedding'\n"
            "- layer: transformer layer of the upstream feature (type='feature' only)\n"
            "- feature_idx: index within the upstream transcoder (type='feature' only)\n"
            "- token: decoded input token string (type='embedding' only)\n"
            "- pos: token position\n"
            "- edge_weight: attribution weight of the connection. Positive = the upstream "
            "node excites/supports the downstream feature. Negative = it inhibits. "
            "Larger absolute values indicate stronger causal influence in the circuit."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "layer": {
                    "type": "integer",
                    "description": "The transformer layer of the target feature",
                },
                "feature_idx": {
                    "type": "integer",
                    "description": "The feature index of the target feature",
                },
                "pos": {
                    "type": "integer",
                    "description": "The token position of the target feature",
                },
                "k": {
                    "type": "integer",
                    "description": "Number of top upstream features to return (default 5)",
                },
            },
            "required": ["layer", "feature_idx", "pos"],
        },
    },
    {
        "name": "build_circuit",
        "description": (
            "Declare your final attribution circuit. Can be called multiple times (each call "
            "overwrites the previous circuit). Record which features and connections form the "
            "circuit supporting your conclusion. Group related features into supernodes with "
            "descriptive labels. Every node must reference at least one concrete feature, except "
            "token-embedding nodes (Emb: convention, layer=0, features=[]) and output logit nodes "
            "(layer=36, features=[]). If the result includes a 'warning' field, consider tracing "
            "deeper and calling again.\n\n"
            "IMPORTANT — Edge direction convention: edges represent signal flow direction "
            "(forward through the network). 'from' is the upstream/earlier-layer node and "
            "'to' is the downstream/later-layer node. For example, an edge from an early-layer "
            "entity recognition node to a late-layer output-driving node means the entity "
            "signal feeds into the output."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "nodes": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {
                                "type": "string",
                                "description": "Short unique ID for referencing in edges",
                            },
                            "label": {
                                "type": "string",
                                "description": "Human-readable label for this supernode",
                            },
                            "layer": {
                                "type": "integer",
                                "description": "Layer for visual layout (dominant layer of grouped features)",
                            },
                            "features": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "layer": {"type": "integer"},
                                        "feature_idx": {"type": "integer"},
                                        "pos": {"type": "integer"},
                                    },
                                    "required": ["layer", "feature_idx", "pos"],
                                },
                                "description": "Concrete features grouped into this supernode",
                            },
                        },
                        "required": ["id", "label", "layer", "features"],
                    },
                },
                "edges": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "from": {
                                "type": "string",
                                "description": "Upstream node ID (earlier layer)",
                            },
                            "to": {
                                "type": "string",
                                "description": "Downstream node ID (later layer)",
                            },
                        },
                        "required": ["from", "to"],
                    },
                },
            },
            "required": ["nodes", "edges"],
        },
    },
    {
        "name": "trace_path_subagent",
        "description": (
            "Dispatch a subagent to deeply trace a path through the attribution "
            "circuit. The subagent gets its own context window and will independently call "
            "get_upstream_features and inspect_feature across multiple hops to trace upstream "
            "from the starting feature. Returns all discovered features (with labels, "
            "frac_nonzero, promoted tokens) and edges (with weights).\n\n"
            "Use this instead of manually calling get_upstream_features + inspect_feature "
            "repeatedly. Each subagent can trace ~4-5 hops deep. Dispatch multiple subagents "
            "in parallel to trace different paths simultaneously.\n\n"
            "Output fields:\n"
            "- discovered_features: list of features found along the path, each with layer, "
            "feature_idx, pos, label, frac_nonzero, and promoted_tokens\n"
            "- discovered_edges: list of connections between features with weights\n"
            "- explanation: the subagent's summary of what this path represents"
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "direction": {
                    "type": "string",
                    "enum": ["upstream"],
                    "description": "Tracing direction (currently only 'upstream' is supported)",
                },
                "starting_layer": {
                    "type": "integer",
                    "description": "Layer of the feature to start tracing from",
                },
                "starting_feature_idx": {
                    "type": "integer",
                    "description": "Feature index to start tracing from",
                },
                "starting_pos": {
                    "type": "integer",
                    "description": "Token position of the starting feature",
                },
                "objective": {
                    "type": "string",
                    "description": "What the subagent should investigate",
                },
                "max_hops": {
                    "type": "integer",
                    "description": "Maximum number of upstream hops (default 4)",
                },
            },
            "required": [
                "direction",
                "starting_layer",
                "starting_feature_idx",
                "starting_pos",
                "objective",
            ],
        },
    },
]


REPORT_FINDINGS_TOOL = {
    "name": "report_findings",
    "description": (
        "Report all features and connections you discovered along this tracing path. "
        "You MUST call this when you are done tracing to return your results to the orchestrator.\n\n"
        "IMPORTANT: Each entry in discovered_features and discovered_edges must be a JSON object, "
        "NOT a string. For example:\n"
        '  discovered_features: [{"layer": 7, "feature_idx": 97156, "pos": 26, "label": "Jordan"}]\n'
        '  discovered_edges: [{"from_layer": 4, "from_feature_idx": 144556, "from_pos": 26, '
        '"to_layer": 7, "to_feature_idx": 97156, "to_pos": 26, "weight": 1.23}]'
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "discovered_features": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "layer": {"type": "integer"},
                        "feature_idx": {"type": "integer"},
                        "pos": {"type": "integer"},
                        "label": {
                            "type": "string",
                            "description": "Semantic label from inspect_feature",
                        },
                        "frac_nonzero": {
                            "type": "number",
                            "description": "Sparsity from inspect_feature",
                        },
                        "promoted_tokens": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Top promoted tokens from inspect_feature",
                        },
                    },
                    "required": ["layer", "feature_idx", "pos", "label"],
                },
                "description": "All features discovered during tracing",
            },
            "discovered_edges": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "from_layer": {"type": "integer"},
                        "from_feature_idx": {"type": "integer"},
                        "from_pos": {"type": "integer"},
                        "to_layer": {"type": "integer"},
                        "to_feature_idx": {"type": "integer"},
                        "to_pos": {"type": "integer"},
                        "weight": {
                            "type": "number",
                            "description": "Edge weight from get_upstream_features",
                        },
                    },
                    "required": [
                        "from_layer",
                        "from_feature_idx",
                        "from_pos",
                        "to_layer",
                        "to_feature_idx",
                        "to_pos",
                        "weight",
                    ],
                },
                "description": "All edges (connections) discovered during tracing",
            },
            "explanation": {
                "type": "string",
                "description": "Brief summary of what this path represents and key findings",
            },
        },
        "required": ["discovered_features", "discovered_edges", "explanation"],
    },
}
