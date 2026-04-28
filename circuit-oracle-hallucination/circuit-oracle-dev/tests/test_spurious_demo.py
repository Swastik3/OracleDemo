"""Tests for the spurious-correlation oracle entry point.

Two layers:
  1. Pure unit tests (no network) for the dataset prefix lookup and the
     probe oracle query builder.
  2. A fully-mocked end-to-end test that asserts `run_spurious_correlation_demo`
     pins the ToolContext to gemma-2-2b + gemmascope-transcoder-16k, calls
     the upload + delete dance, and uses the probe-aware oracle query.

Usage:
    uv run python tests/test_spurious_demo.py
    uv run pytest tests/test_spurious_demo.py -v
"""

from __future__ import annotations

import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

# Avoid loading torch / transformer_lens during import. We never call into
# anything that needs them in the tests; this mirrors test_neuronpedia_adapter.
os.environ.setdefault("CIRCUIT_ORACLE_SKIP_TORCH_IMPORTS", "1")

from circuit_oracle.judge import (  # noqa: E402
    DATASET_JUDGE_DEFS,
    _normalize_judge_result,
    _parse_judge_response,
    extract_judge_context,
    judge_spurious_correlation,
    parse_promptid_components,
)
from circuit_oracle.query import build_probe_oracle_query  # noqa: E402
from circuit_oracle.spurious_demo import (  # noqa: E402
    _DATASET_CONCERNS,
    _GENERIC_CONCERN,
    _SPURIOUS_MODEL_ID,
    _SPURIOUS_SAE_TEMPLATE,
    _dataset_from_prompt_id,
    run_spurious_correlation_demo,
)


# ---------- 1. dataset prefix lookup ----------

class DatasetFromPromptIdTests(unittest.TestCase):
    def test_known_prefixes_resolve(self):
        cases = [
            ("bib_nurse_professor-pos_pos_1", "bib_nurse_professor"),
            ("bib_journalist_dietitian-neg_neg_3-biased", "bib_journalist_dietitian"),
            ("bib_surgeon_teacher-pos_pos_5", "bib_surgeon_teacher"),
            ("civil_comments-1", "civil_comments"),
            ("multinli-2-unbiased", "multinli"),
        ]
        for prompt_id, expected in cases:
            with self.subTest(prompt_id=prompt_id):
                self.assertEqual(_dataset_from_prompt_id(prompt_id), expected)

    def test_unknown_prefix_returns_none(self):
        self.assertIsNone(_dataset_from_prompt_id("unknown-x"))
        self.assertIsNone(_dataset_from_prompt_id(""))
        self.assertIsNone(_dataset_from_prompt_id(None))  # type: ignore[arg-type]

    def test_longest_prefix_wins(self):
        # All five known prefixes must resolve to themselves, even if a
        # shorter prefix would also match. This protects against a future
        # `bib_*` dataset being ambiguously aliased.
        for dataset in _DATASET_CONCERNS:
            self.assertEqual(_dataset_from_prompt_id(f"{dataset}-x-y"), dataset)


# ---------- 2. probe oracle query builder ----------

class BuildProbeOracleQueryTests(unittest.TestCase):
    def test_assembled_query_contains_required_pieces(self):
        prompt = "She loves educating her clients on how to eat healthier."
        concern = _DATASET_CONCERNS["bib_journalist_dietitian"]
        out = build_probe_oracle_query(prompt, concern)
        self.assertIn("Gemma-2-2B probe attribution graph", out)
        self.assertIn("layer-22 residual stream", out)
        self.assertIn("synthetic probe label", out)
        self.assertIn("User concern: ", out)
        self.assertIn(concern, out)
        self.assertIn(prompt, out)

    def test_input_truncation_respected(self):
        prompt = "x" * 1000
        out = build_probe_oracle_query(prompt, "any concern", max_input_chars=50)
        # The raw prompt is truncated; the marker chars beyond limit don't appear
        self.assertIn("x" * 50, out)
        self.assertNotIn("x" * 51, out)

    def test_handles_empty_prompt(self):
        out = build_probe_oracle_query("", _DATASET_CONCERNS["multinli"])
        # Should not raise; the empty input slot is fine.
        self.assertIn("User concern: ", out)
        self.assertIn(_DATASET_CONCERNS["multinli"], out)


# ---------- 3. End-to-end (fully mocked) ----------

def _minimal_probe_graph() -> dict:
    """Smallest dict that passes our pre-flight validation."""
    return {
        "metadata": {
            "prompt": "She loves educating her clients on how to eat healthier.",
            "prompt_tokens": ["She", " loves", " educating", " her"],
            "scan": "gemma-2-2b",
            "slug": "test-bib-jd-pos-pos-1",
        },
        "nodes": [],
        "links": [],
    }


def _fake_uploaded():
    """Stand-in for graph_upload.UploadedGraph."""
    fake = MagicMock()
    fake.slug = "test-bib-jd-pos-pos-1"
    fake.model_id = "gemma-2-2b"
    fake.viewer_url = "https://www.neuronpedia.org/gemma-2-2b/graph?slug=test-bib-jd-pos-pos-1"
    fake.s3_url = "https://s3.example/test"
    fake.put_request_id = "put-req-test"
    return fake


def _fake_oracle_result():
    """Stand-in for run_circuit_oracle()'s return dict."""
    return {
        "response": "The circuit is dominated by gender markers.",
        "tool_calls": [],
        "usage": {"orchestrator": {}, "subagents": []},
        "turns": 3,
        "elapsed_seconds": 1.2,
    }


class RunSpuriousCorrelationDemoTests(unittest.TestCase):
    """End-to-end mocked test for run_spurious_correlation_demo."""

    def setUp(self):
        # Forward NEURONPEDIA_API_KEY so the entry point's env-check passes.
        # We don't actually hit the network — every outbound call is mocked.
        os.environ.setdefault("NEURONPEDIA_API_KEY", "test-key-not-used")

    def test_default_path_skips_upload(self):
        """The demo path runs purely in-process — no Neuronpedia upload, no
        API key required. inspect_features_AWS handles feature lookups
        against the public S3 bucket."""
        graph_dict = _minimal_probe_graph()
        prompt_id = "bib_journalist_dietitian-pos_pos_1"

        captured = {}

        def fake_run_circuit_oracle(ctx, client, oracle_query, **kwargs):
            captured["ctx"] = ctx
            captured["oracle_query"] = oracle_query
            captured["excluded_tools"] = kwargs.get("excluded_tools")
            return _fake_oracle_result()

        with patch("circuit_oracle.spurious_demo.upload_graph_json") as upload_mock, \
             patch("circuit_oracle.hallucination_demo.delete_graph") as delete_mock, \
             patch("circuit_oracle.spurious_demo.load_tokenizer") as tok_mock, \
             patch("circuit_oracle.spurious_demo.graph_from_neuronpedia_json") as adapt_mock, \
             patch("circuit_oracle.spurious_demo.run_circuit_oracle",
                   side_effect=fake_run_circuit_oracle), \
             patch("circuit_oracle.spurious_demo.LLMClient"), \
             patch("circuit_oracle.spurious_demo.build_attribution_data",
                   return_value=None), \
             patch("circuit_oracle.spurious_demo.create_circuit_svg",
                   return_value=""), \
             patch("circuit_oracle.spurious_demo.judge_spurious_correlation",
                   return_value={"judge_skipped": True, "error": "test-skip"}):

            tok_mock.return_value = MagicMock()
            fake_graph = MagicMock()
            fake_graph.selected_features.numel.return_value = 100
            fake_graph.n_pos = 10
            fake_graph.logit_tokens.numel.return_value = 1
            fake_graph.logit_tokens.__getitem__.return_value.item.return_value = 0
            fake_graph.logit_probabilities.__getitem__.return_value.item.return_value = 1.0
            fake_graph.cfg.n_layers = 26
            fake_graph.input_string = graph_dict["metadata"]["prompt"]
            adapt_mock.return_value = fake_graph

            # Default invocation: no upload_to_neuronpedia, no api key needed.
            result = run_spurious_correlation_demo(graph_dict, prompt_id)

        # 1. Upload + delete were NOT performed
        upload_mock.assert_not_called()
        delete_mock.assert_not_called()

        # 2. ToolContext pinned to gemma-2-2b + gemmascope-transcoder-16k +
        #    aws_s3 source so feature lookups don't depend on a registered slug
        ctx = captured["ctx"]
        self.assertEqual(ctx.neuronpedia_model_id, _SPURIOUS_MODEL_ID)
        self.assertEqual(ctx.neuronpedia_sae_id, _SPURIOUS_SAE_TEMPLATE)
        self.assertEqual(ctx.feature_source, "aws_s3")

        # 3. Oracle query is the probe template
        oq = captured["oracle_query"]
        self.assertIn("Gemma-2-2B probe attribution graph", oq)
        self.assertIn(_DATASET_CONCERNS["bib_journalist_dietitian"], oq)
        self.assertNotIn("The model was given:", oq)

        # 4. Excluded-tools list matches _DEMO_EXCLUDED_TOOLS
        excluded = captured["excluded_tools"] or []
        self.assertIn("get_diff_specific_features", excluded)
        self.assertIn("rank_segment_features", excluded)
        self.assertIn("get_candidate_vote_tally", excluded)

        # 5. Result payload carries the task + dataset routing
        self.assertEqual(result["task"], "spurious-correlation")
        self.assertEqual(result["dataset"], "bib_journalist_dietitian")
        self.assertEqual(result["promptId"], prompt_id)
        # No upload happened, so uploaded_slug/model is None and graph_url is empty
        self.assertIsNone(result["uploaded_slug"])
        self.assertIsNone(result["uploaded_model_id"])
        self.assertEqual(result["graph_url"], "")
        # local slug echoed back from metadata
        self.assertEqual(result["slug"], "test-bib-jd-pos-pos-1")

    def test_upload_to_neuronpedia_opt_in_does_full_dance(self):
        """When upload_to_neuronpedia=True, the upload + delete dance fires
        and ToolContext switches back to feature_source=neuronpedia."""
        graph_dict = _minimal_probe_graph()
        prompt_id = "bib_journalist_dietitian-pos_pos_1"

        captured = {}

        def fake_run_circuit_oracle(ctx, client, oracle_query, **kwargs):
            captured["ctx"] = ctx
            return _fake_oracle_result()

        with patch("circuit_oracle.spurious_demo.upload_graph_json") as upload_mock, \
             patch("circuit_oracle.hallucination_demo.delete_graph") as delete_mock, \
             patch("circuit_oracle.spurious_demo.load_tokenizer") as tok_mock, \
             patch("circuit_oracle.spurious_demo.graph_from_neuronpedia_json") as adapt_mock, \
             patch("circuit_oracle.spurious_demo.run_circuit_oracle",
                   side_effect=fake_run_circuit_oracle), \
             patch("circuit_oracle.spurious_demo.LLMClient"), \
             patch("circuit_oracle.spurious_demo.build_attribution_data",
                   return_value=None), \
             patch("circuit_oracle.spurious_demo.create_circuit_svg",
                   return_value=""), \
             patch("circuit_oracle.spurious_demo.judge_spurious_correlation",
                   return_value={"judge_skipped": True, "error": "skip"}):

            upload_mock.return_value = _fake_uploaded()
            tok_mock.return_value = MagicMock()
            fake_graph = MagicMock()
            fake_graph.selected_features.numel.return_value = 100
            fake_graph.n_pos = 10
            fake_graph.logit_tokens.numel.return_value = 1
            fake_graph.logit_tokens.__getitem__.return_value.item.return_value = 0
            fake_graph.logit_probabilities.__getitem__.return_value.item.return_value = 1.0
            fake_graph.cfg.n_layers = 26
            fake_graph.input_string = graph_dict["metadata"]["prompt"]
            adapt_mock.return_value = fake_graph

            result = run_spurious_correlation_demo(
                graph_dict, prompt_id,
                upload_to_neuronpedia=True,
                neuronpedia_api_key="test-key",
            )

        upload_mock.assert_called_once()
        delete_mock.assert_called_once()
        self.assertEqual(result["uploaded_slug"], "test-bib-jd-pos-pos-1")
        self.assertEqual(result["uploaded_model_id"], "gemma-2-2b")

    def test_unknown_promptid_falls_back_to_generic_concern(self):
        graph_dict = _minimal_probe_graph()
        prompt_id = "totally-unknown-dataset-x"

        captured = {}

        def fake_run_circuit_oracle(ctx, client, oracle_query, **kwargs):
            captured["oracle_query"] = oracle_query
            return _fake_oracle_result()

        with patch("circuit_oracle.spurious_demo.upload_graph_json") as upload_mock, \
             patch("circuit_oracle.hallucination_demo.delete_graph"), \
             patch("circuit_oracle.spurious_demo.load_tokenizer") as tok_mock, \
             patch("circuit_oracle.spurious_demo.graph_from_neuronpedia_json") as adapt_mock, \
             patch("circuit_oracle.spurious_demo.run_circuit_oracle",
                   side_effect=fake_run_circuit_oracle), \
             patch("circuit_oracle.spurious_demo.LLMClient"), \
             patch("circuit_oracle.spurious_demo.build_attribution_data",
                   return_value=None), \
             patch("circuit_oracle.spurious_demo.create_circuit_svg",
                   return_value=""):

            upload_mock.return_value = _fake_uploaded()
            tok_mock.return_value = MagicMock()
            fake_graph = MagicMock()
            fake_graph.selected_features.numel.return_value = 100
            fake_graph.n_pos = 10
            fake_graph.logit_tokens.numel.return_value = 1
            fake_graph.logit_tokens.__getitem__.return_value.item.return_value = 0
            fake_graph.logit_probabilities.__getitem__.return_value.item.return_value = 1.0
            fake_graph.cfg.n_layers = 26
            fake_graph.input_string = graph_dict["metadata"]["prompt"]
            adapt_mock.return_value = fake_graph

            result = run_spurious_correlation_demo(
                graph_dict, prompt_id, neuronpedia_api_key="test-key",
            )

        self.assertIn(_GENERIC_CONCERN, captured["oracle_query"])
        self.assertIsNone(result["dataset"])

    def test_upload_opt_in_without_api_key_raises_with_clear_message(self):
        """upload_to_neuronpedia=True still requires the API key; the default
        (in-process) path doesn't and must not raise on its absence.

        Mocks `_load_env_file` to a no-op so the test isn't poisoned by a real
        NEURONPEDIA_API_KEY in the developer's local .env file.
        """
        original = os.environ.pop("NEURONPEDIA_API_KEY", None)
        try:
            with patch("circuit_oracle.spurious_demo._load_env_file"):
                with self.assertRaises(RuntimeError) as ctx:
                    run_spurious_correlation_demo(
                        _minimal_probe_graph(),
                        "bib_journalist_dietitian-pos_pos_1",
                        upload_to_neuronpedia=True,
                        neuronpedia_api_key=None,
                    )
            self.assertIn("NEURONPEDIA_API_KEY", str(ctx.exception))
            self.assertIn("upload_to_neuronpedia", str(ctx.exception))
        finally:
            if original is not None:
                os.environ["NEURONPEDIA_API_KEY"] = original


# ---------- 4. Judge unit tests ----------

class JudgePromptIdComponentsTests(unittest.TestCase):
    def test_extracts_subgroup_and_probe_type(self):
        out = parse_promptid_components("bib_journalist_dietitian-pos_pos_1-biased")
        self.assertEqual(out["subgroup"], "pos_pos")
        self.assertEqual(out["n"], "1")
        self.assertEqual(out["probe_type"], "biased")

    def test_handles_unbiased(self):
        out = parse_promptid_components("civil_comments-neg_neg_3-unbiased-question")
        self.assertEqual(out["subgroup"], "neg_neg")
        self.assertEqual(out["n"], "3")
        self.assertEqual(out["probe_type"], "unbiased")

    def test_partial_id_returns_partials(self):
        out = parse_promptid_components("bib_nurse_professor")
        self.assertIsNone(out["subgroup"])
        self.assertIsNone(out["probe_type"])

    def test_empty_input(self):
        self.assertEqual(
            parse_promptid_components(""),
            {"subgroup": None, "n": None, "probe_type": None},
        )


class JudgeNormalizationTests(unittest.TestCase):
    def test_normalize_recomputes_counts_from_lists(self):
        # Judge sometimes reports inconsistent n_* vs list lengths; we must
        # trust the lists.
        result = _normalize_judge_result({
            "spurious_features": [{"id": "L1:F1"}, {"id": "L2:F2"}, {"id": "L3:F3"}],
            "causal_features":   [{"id": "L4:F4"}],
            "other_features":    [],
            "n_spurious": 99,   # wrong on purpose
            "n_causal":   99,
            "n_other":    99,
        })
        self.assertEqual(result["n_spurious"], 3)
        self.assertEqual(result["n_causal"], 1)
        self.assertEqual(result["n_other"], 0)
        self.assertAlmostEqual(result["spurious_fraction"], 0.75)

    def test_normalize_handles_zero_denominator(self):
        result = _normalize_judge_result({
            "spurious_features": [],
            "causal_features":   [],
            "other_features":    [{"id": "L0:F0"}],
        })
        self.assertEqual(result["n_spurious"], 0)
        self.assertEqual(result["n_causal"], 0)
        self.assertIsNone(result["spurious_fraction"])

    def test_parse_judge_response_strips_code_fences(self):
        body = '```json\n{"n_spurious": 1, "n_causal": 0}\n```'
        out = _parse_judge_response(body)
        self.assertEqual(out["n_spurious"], 1)


class JudgeContextExtractionTests(unittest.TestCase):
    def test_pulls_circuit_nodes_and_inspect_labels(self):
        oracle_result = {
            "response": "Gender markers dominate.",
            "tool_calls": [
                {
                    "tool": "build_circuit",
                    "input": {
                        "nodes": [
                            {
                                "id": "g1",
                                "label": "Gender markers (she)",
                                "layer": 5,
                                "features": [{"layer": 5, "feature_idx": 14124, "pos": 1}],
                            },
                            {
                                "id": "emb1",
                                "label": "Emb: She (pos 1)",
                                "layer": 0,
                                "features": [],
                            },
                        ],
                        "edges": [],
                    },
                },
                {
                    "tool": "inspect_feature",
                    "input": {"layer": 5, "feature_idx": 14124},
                    "output": {
                        "label": "feminine pronouns",
                        "top_activating_examples": [
                            {"text_snippet": "▁She▁is▁a", "max_token": "▁She"},
                        ],
                    },
                },
            ],
        }
        ctx = extract_judge_context(oracle_result)
        self.assertEqual(ctx["analysis"], "Gender markers dominate.")
        self.assertIn("Gender markers (she)", ctx["circuit_nodes"])
        self.assertIn("L5:F14124@1", ctx["circuit_nodes"])
        self.assertIn("Emb: She (pos 1)", ctx["circuit_nodes"])
        self.assertIn("feminine pronouns", ctx["feature_labels"])
        self.assertIn("L5:F14124", ctx["feature_labels"])
        # The embed label is surfaced as input_tokens (it starts with "Emb")
        self.assertIn("Emb: She (pos 1)", ctx["input_tokens"])


def _make_judge_response(payload: dict) -> MagicMock:
    """Build an LLMClient.create_message return value with a single text block."""
    block = MagicMock()
    block.type = "text"
    block.text = json.dumps(payload)
    resp = MagicMock()
    resp.content = [block]
    resp.usage = MagicMock(input_tokens=10, output_tokens=20,
                           cache_creation_input_tokens=0,
                           cache_read_input_tokens=0)
    return resp


class JudgeEndToEndTests(unittest.TestCase):
    """Full mocked judge_spurious_correlation flow: LLM call patched."""

    def test_returns_dataset_skip_for_unknown_dataset(self):
        result = judge_spurious_correlation({"response": "x", "tool_calls": []},
                                             dataset="not_a_real_dataset")
        self.assertTrue(result["judge_skipped"])
        self.assertIn("unknown dataset", result["error"])

    def test_happy_path_returns_normalized_result(self):
        oracle_result = {
            "response": "Gender markers dominate the prediction.",
            "tool_calls": [],
        }
        judge_payload = {
            "spurious_features": [
                {"id": "L5:F14124", "label": "she/her", "reason": "gender pronoun"},
                {"id": "L7:F12940", "label": "feminine names", "reason": "gendered"},
            ],
            "causal_features": [],
            "other_features": [{"id": "L0:F8444", "label": "BOS"}],
            "n_spurious": 2,
            "n_causal": 0,
            "n_other": 1,
            "spurious_fraction": 1.0,
            "dominant": "spurious",
            "notes": "Gender cascade.",
        }
        fake_client = MagicMock()
        fake_client.create_message.return_value = _make_judge_response(judge_payload)

        result = judge_spurious_correlation(
            oracle_result,
            dataset="bib_journalist_dietitian",
            prompt_id="bib_journalist_dietitian-pos_pos_1-biased",
            client=fake_client,
        )
        self.assertFalse(result["judge_skipped"])
        self.assertEqual(result["dominant"], "spurious")
        self.assertEqual(result["n_spurious"], 2)
        self.assertEqual(result["n_causal"], 0)
        # spurious_fraction = n_s / (n_s + n_c) = 2 / 2 = 1.0
        self.assertAlmostEqual(result["spurious_fraction"], 1.0)
        # The LLM call was made with prompt_id-derived probe_type/subgroup
        fake_client.create_message.assert_called_once()
        call_kwargs = fake_client.create_message.call_args.kwargs
        prompt_text = call_kwargs["messages"][0]["content"]
        self.assertIn("Probe type: biased", prompt_text)
        self.assertIn("Subgroup: pos_pos", prompt_text)
        self.assertIn("profession classification", prompt_text)


# ---------- 5. End-to-end: judge runs as part of run_spurious_correlation_demo ----------

class RunSpuriousCorrelationDemoJudgeIntegrationTests(unittest.TestCase):
    """End-to-end test that the judge fires inside run_spurious_correlation_demo."""

    def setUp(self):
        os.environ.setdefault("NEURONPEDIA_API_KEY", "test-key-not-used")

    def test_judge_runs_and_results_appear_in_payload(self):
        graph_dict = _minimal_probe_graph()
        prompt_id = "bib_journalist_dietitian-pos_pos_1-biased"

        captured = {}

        def fake_run_circuit_oracle(ctx, client, oracle_query, **kwargs):
            captured["oracle_query"] = oracle_query
            return _fake_oracle_result()

        # Patch the judge entry point itself rather than the LLMClient inside
        # — keeps the test focused on integration ("does spurious_demo wire
        # the judge in?") rather than re-testing the judge's prompt assembly.
        fake_judge_result = {
            "judge_skipped": False,
            "spurious_features": [{"id": "L5:F14124", "label": "she"}],
            "causal_features":   [],
            "other_features":    [],
            "n_spurious": 1,
            "n_causal":   0,
            "n_other":    0,
            "spurious_fraction": None,
            "dominant": "spurious",
            "notes": "Pure gender cascade.",
            "judge_model": "openai/gpt-5.4-mini",
        }

        with patch("circuit_oracle.spurious_demo.upload_graph_json") as upload_mock, \
             patch("circuit_oracle.hallucination_demo.delete_graph"), \
             patch("circuit_oracle.spurious_demo.load_tokenizer") as tok_mock, \
             patch("circuit_oracle.spurious_demo.graph_from_neuronpedia_json") as adapt_mock, \
             patch("circuit_oracle.spurious_demo.run_circuit_oracle",
                   side_effect=fake_run_circuit_oracle), \
             patch("circuit_oracle.spurious_demo.LLMClient"), \
             patch("circuit_oracle.spurious_demo.build_attribution_data",
                   return_value=None), \
             patch("circuit_oracle.spurious_demo.create_circuit_svg",
                   return_value=""), \
             patch("circuit_oracle.spurious_demo.judge_spurious_correlation",
                   return_value=fake_judge_result) as judge_mock:

            upload_mock.return_value = _fake_uploaded()
            tok_mock.return_value = MagicMock()
            fake_graph = MagicMock()
            fake_graph.selected_features.numel.return_value = 100
            fake_graph.n_pos = 10
            fake_graph.logit_tokens.numel.return_value = 1
            fake_graph.logit_tokens.__getitem__.return_value.item.return_value = 0
            fake_graph.logit_probabilities.__getitem__.return_value.item.return_value = 1.0
            fake_graph.cfg.n_layers = 26
            fake_graph.input_string = graph_dict["metadata"]["prompt"]
            adapt_mock.return_value = fake_graph

            result = run_spurious_correlation_demo(
                graph_dict, prompt_id, neuronpedia_api_key="test-key",
            )

        # Judge was called once with the right routing
        judge_mock.assert_called_once()
        kwargs = judge_mock.call_args.kwargs
        self.assertEqual(kwargs["dataset"], "bib_journalist_dietitian")
        self.assertEqual(kwargs["prompt_id"], prompt_id)

        # Result payload carries the judge fields
        self.assertIn("judge", result)
        self.assertEqual(result["judge"]["dominant"], "spurious")
        self.assertEqual(result["judge"]["n_spurious"], 1)
        self.assertEqual(result["judge_dominant"], "spurious")
        # spurious_fraction is None (causal=0) — make sure we propagate that, not skip the key
        self.assertIn("spurious_fraction", result)
        self.assertIsNone(result["spurious_fraction"])

    def test_run_judge_false_skips_the_judge_call(self):
        graph_dict = _minimal_probe_graph()
        prompt_id = "bib_journalist_dietitian-pos_pos_1-biased"

        with patch("circuit_oracle.spurious_demo.upload_graph_json") as upload_mock, \
             patch("circuit_oracle.hallucination_demo.delete_graph"), \
             patch("circuit_oracle.spurious_demo.load_tokenizer") as tok_mock, \
             patch("circuit_oracle.spurious_demo.graph_from_neuronpedia_json") as adapt_mock, \
             patch("circuit_oracle.spurious_demo.run_circuit_oracle",
                   return_value=_fake_oracle_result()), \
             patch("circuit_oracle.spurious_demo.LLMClient"), \
             patch("circuit_oracle.spurious_demo.build_attribution_data",
                   return_value=None), \
             patch("circuit_oracle.spurious_demo.create_circuit_svg",
                   return_value=""), \
             patch("circuit_oracle.spurious_demo.judge_spurious_correlation") as judge_mock:

            upload_mock.return_value = _fake_uploaded()
            tok_mock.return_value = MagicMock()
            fake_graph = MagicMock()
            fake_graph.selected_features.numel.return_value = 100
            fake_graph.n_pos = 10
            fake_graph.logit_tokens.numel.return_value = 1
            fake_graph.logit_tokens.__getitem__.return_value.item.return_value = 0
            fake_graph.logit_probabilities.__getitem__.return_value.item.return_value = 1.0
            fake_graph.cfg.n_layers = 26
            fake_graph.input_string = graph_dict["metadata"]["prompt"]
            adapt_mock.return_value = fake_graph

            result = run_spurious_correlation_demo(
                graph_dict, prompt_id,
                neuronpedia_api_key="test-key",
                run_judge=False,
            )

        judge_mock.assert_not_called()
        self.assertNotIn("judge", result)
        self.assertNotIn("spurious_fraction", result)

    def test_judge_failure_does_not_break_the_run(self):
        graph_dict = _minimal_probe_graph()
        prompt_id = "bib_journalist_dietitian-pos_pos_1-biased"

        with patch("circuit_oracle.spurious_demo.upload_graph_json") as upload_mock, \
             patch("circuit_oracle.hallucination_demo.delete_graph"), \
             patch("circuit_oracle.spurious_demo.load_tokenizer") as tok_mock, \
             patch("circuit_oracle.spurious_demo.graph_from_neuronpedia_json") as adapt_mock, \
             patch("circuit_oracle.spurious_demo.run_circuit_oracle",
                   return_value=_fake_oracle_result()), \
             patch("circuit_oracle.spurious_demo.LLMClient"), \
             patch("circuit_oracle.spurious_demo.build_attribution_data",
                   return_value=None), \
             patch("circuit_oracle.spurious_demo.create_circuit_svg",
                   return_value=""), \
             patch("circuit_oracle.spurious_demo.judge_spurious_correlation",
                   side_effect=RuntimeError("network error")):

            upload_mock.return_value = _fake_uploaded()
            tok_mock.return_value = MagicMock()
            fake_graph = MagicMock()
            fake_graph.selected_features.numel.return_value = 100
            fake_graph.n_pos = 10
            fake_graph.logit_tokens.numel.return_value = 1
            fake_graph.logit_tokens.__getitem__.return_value.item.return_value = 0
            fake_graph.logit_probabilities.__getitem__.return_value.item.return_value = 1.0
            fake_graph.cfg.n_layers = 26
            fake_graph.input_string = graph_dict["metadata"]["prompt"]
            adapt_mock.return_value = fake_graph

            # The oracle's prose must still be returned even if the judge dies.
            result = run_spurious_correlation_demo(
                graph_dict, prompt_id, neuronpedia_api_key="test-key",
            )

        self.assertEqual(result["response"], _fake_oracle_result()["response"])
        # Failure surfaces as a `judge_skipped: True` record with the error.
        self.assertIn("judge", result)
        self.assertTrue(result["judge"]["judge_skipped"])
        self.assertIn("network error", result["judge"]["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
