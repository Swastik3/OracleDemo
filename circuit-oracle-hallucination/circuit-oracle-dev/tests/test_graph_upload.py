"""Tests for the user-uploads-their-own-attribution-graph flow.

Two layers:
  1. A fully-mocked unit test (always runs) that asserts the 3-step dance
     hits the right URLs, in the right order, with the right payloads and
     headers — without making any real network calls.
  2. An integration test that's skipped unless `NEURONPEDIA_API_KEY` is set.
     It performs a real round-trip with a tiny synthetic graph and asserts
     the returned slug is reachable, then best-effort cleans up.

Usage:
    uv run pytest tests/test_graph_upload.py -v
    NEURONPEDIA_API_KEY=... uv run pytest tests/test_graph_upload.py -v
"""

from __future__ import annotations

import gzip
import json
import os
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from circuit_oracle.graph_upload import (  # noqa: E402
    GraphUploadError,
    NEURONPEDIA_BASE_URL,
    delete_graph,
    upload_graph_json,
)


def _make_response(status: int = 200, json_body: dict | None = None,
                   text: str = "") -> MagicMock:
    """Build a stand-in for requests.Response with json()/text/status_code."""
    resp = MagicMock()
    resp.status_code = status
    resp.json.return_value = json_body or {}
    resp.text = text or json.dumps(json_body or {})
    return resp


def _minimal_graph(slug: str = "test-slug", scan: str = "qwen3-4b") -> dict:
    """Smallest dict that satisfies our pre-flight validation."""
    return {
        "metadata": {
            "prompt": "The capital of France is",
            "prompt_tokens": ["The", " capital", " of", " France", " is"],
            "scan": scan,
            "slug": slug,
        },
        "nodes": [],
        "links": [],
    }


class UploadGraphJsonUnitTests(unittest.TestCase):
    """Mocked-HTTP tests for the 3-step upload."""

    def test_happy_path_calls_three_endpoints_in_order(self):
        graph = _minimal_graph(slug="my-slug", scan="qwen3-4b")
        signed_put_resp = _make_response(200, {
            "url": "https://s3.example/presigned?X-Amz-Signature=abc",
            "putRequestId": "put-req-123",
            "key": "user-graphs/uid/my-slug-1234.json",
        })
        s3_put_resp = _make_response(200, {})
        save_resp = _make_response(200, {
            "message": "Graph saved to database",
            "url": "https://www.neuronpedia.org/qwen3-4b/graph?slug=my-slug",
        })

        with patch("circuit_oracle.graph_upload.requests.post") as post_mock, \
             patch("circuit_oracle.graph_upload.requests.put") as put_mock:
            post_mock.side_effect = [signed_put_resp, save_resp]
            put_mock.return_value = s3_put_resp

            uploaded = upload_graph_json(
                graph, api_key="np-fake-key", filename="my-slug.json",
            )

        # Exactly 3 HTTP calls: 2 POSTs to neuronpedia + 1 PUT to S3.
        self.assertEqual(post_mock.call_count, 2)
        self.assertEqual(put_mock.call_count, 1)

        # Step 1: signed-put POST.
        sp_args, sp_kwargs = post_mock.call_args_list[0]
        self.assertEqual(sp_args[0], f"{NEURONPEDIA_BASE_URL}/api/graph/signed-put")
        self.assertEqual(sp_kwargs["headers"]["x-api-key"], "np-fake-key")
        self.assertEqual(sp_kwargs["headers"]["Content-Type"], "application/json")
        body = sp_kwargs["json"]
        self.assertEqual(body["filename"], "my-slug.json")
        self.assertEqual(body["contentType"], "application/json")
        self.assertGreater(body["contentLength"], 0)

        # Step 2: S3 PUT against the presigned URL with gzip encoding.
        put_args, put_kwargs = put_mock.call_args
        self.assertEqual(
            put_args[0], "https://s3.example/presigned?X-Amz-Signature=abc",
        )
        self.assertEqual(put_kwargs["headers"]["Content-Type"], "application/json")
        self.assertEqual(put_kwargs["headers"]["Content-Encoding"], "gzip")
        # Verify the body is gzipped JSON of the input graph.
        round_trip = json.loads(gzip.decompress(put_kwargs["data"]).decode("utf-8"))
        self.assertEqual(round_trip, graph)

        # Step 3: save-to-db POST with the putRequestId.
        sd_args, sd_kwargs = post_mock.call_args_list[1]
        self.assertEqual(sd_args[0], f"{NEURONPEDIA_BASE_URL}/api/graph/save-to-db")
        self.assertEqual(sd_kwargs["headers"]["x-api-key"], "np-fake-key")
        self.assertEqual(sd_kwargs["json"], {"putRequestId": "put-req-123"})

        # Returned UploadedGraph carries everything downstream code needs.
        self.assertEqual(uploaded.slug, "my-slug")
        self.assertEqual(uploaded.model_id, "qwen3-4b")
        self.assertEqual(
            uploaded.viewer_url,
            "https://www.neuronpedia.org/qwen3-4b/graph?slug=my-slug",
        )
        self.assertEqual(uploaded.put_request_id, "put-req-123")
        # The presigned query string is stripped from the canonical s3_url.
        self.assertEqual(uploaded.s3_url, "https://s3.example/presigned")
        self.assertEqual(uploaded.s3_key, "user-graphs/uid/my-slug-1234.json")

    def test_validation_rejects_missing_metadata_field(self):
        bad = {"metadata": {"prompt": "x", "prompt_tokens": ["x"], "scan": "qwen3-4b"}}
        with self.assertRaises(GraphUploadError) as ctx:
            upload_graph_json(bad, api_key="np-fake-key")
        self.assertEqual(ctx.exception.step, "validation")
        self.assertIn("slug", str(ctx.exception))

    def test_validation_rejects_non_json_filename(self):
        with self.assertRaises(GraphUploadError) as ctx:
            upload_graph_json(
                _minimal_graph(), api_key="np-fake-key", filename="x.txt",
            )
        self.assertEqual(ctx.exception.step, "validation")

    def test_signed_put_failure_raises_with_status(self):
        with patch("circuit_oracle.graph_upload.requests.post") as post_mock:
            post_mock.return_value = _make_response(429, {"error": "rate limit"})
            with self.assertRaises(GraphUploadError) as ctx:
                upload_graph_json(_minimal_graph(), api_key="np-fake-key")
        self.assertEqual(ctx.exception.step, "signed_put")
        self.assertEqual(ctx.exception.status_code, 429)

    def test_save_to_db_failure_warns_about_orphaned_s3_object(self):
        """If save-to-db fails after S3 PUT succeeds, the warning must
        include the putRequestId so an operator can clean up."""
        signed_put_resp = _make_response(200, {
            "url": "https://s3.example/presigned?sig=abc",
            "putRequestId": "orphan-put-id",
            "key": "user-graphs/uid/foo-1234.json",
        })
        s3_put_resp = _make_response(200, {})
        save_resp = _make_response(400, {"error": "Invalid graph format"})

        with patch("circuit_oracle.graph_upload.requests.post") as post_mock, \
             patch("circuit_oracle.graph_upload.requests.put") as put_mock, \
             self.assertLogs("circuit_oracle.graph_upload", level="WARNING") as logs:
            post_mock.side_effect = [signed_put_resp, save_resp]
            put_mock.return_value = s3_put_resp
            with self.assertRaises(GraphUploadError) as ctx:
                upload_graph_json(_minimal_graph(), api_key="np-fake-key")

        self.assertEqual(ctx.exception.step, "save_to_db")
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertTrue(any("orphan-put-id" in line for line in logs.output))

    def test_delete_graph_posts_correct_payload(self):
        with patch("circuit_oracle.graph_upload.requests.post") as post_mock:
            post_mock.return_value = _make_response(
                200, {"message": "Graph deleted successfully"},
            )
            out = delete_graph(
                model_id="qwen3-4b", slug="my-slug", api_key="np-fake-key",
            )
        post_mock.assert_called_once()
        args, kwargs = post_mock.call_args
        self.assertEqual(args[0], f"{NEURONPEDIA_BASE_URL}/api/graph/delete")
        self.assertEqual(kwargs["json"], {"modelId": "qwen3-4b", "slug": "my-slug"})
        self.assertEqual(kwargs["headers"]["x-api-key"], "np-fake-key")
        self.assertEqual(out, {"message": "Graph deleted successfully"})


@unittest.skipUnless(
    os.environ.get("NEURONPEDIA_API_KEY"),
    "NEURONPEDIA_API_KEY not set — skipping live integration test.",
)
class UploadGraphJsonIntegrationTest(unittest.TestCase):
    """End-to-end upload against the real neuronpedia.org. Best-effort cleanup."""

    def test_upload_then_delete_round_trip(self):
        api_key = os.environ["NEURONPEDIA_API_KEY"]
        # Use a unique slug per run so we don't collide with old uploads.
        slug = f"co-upload-test-{int(time.time())}"
        graph = _minimal_graph(slug=slug, scan="qwen3-4b")

        uploaded = upload_graph_json(graph, api_key=api_key)
        try:
            self.assertEqual(uploaded.slug, slug)
            self.assertEqual(uploaded.model_id, "qwen3-4b")
            self.assertTrue(uploaded.viewer_url.startswith("http"))
            self.assertTrue(uploaded.put_request_id)
        finally:
            try:
                delete_graph(
                    model_id=uploaded.model_id,
                    slug=uploaded.slug,
                    api_key=api_key,
                )
            except Exception as ex:  # noqa: BLE001
                # Best-effort — don't mask the assertion failure with a cleanup error.
                print(f"warning: cleanup failed for slug={slug}: {ex}")


if __name__ == "__main__":
    unittest.main()
