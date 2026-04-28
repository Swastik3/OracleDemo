"""Upload a user-supplied attribution-graph JSON to Neuronpedia.

This is the counterpart to `neuronpedia_graph.generate_graph` for the case
where the user already has a graph (e.g. produced by running circuit-tracer
locally on a custom prompt). The 3-step flow mirrors Neuronpedia's documented
contract (see `apps/webapp/app/api/graph/{signed-put,save-to-db}/route.ts`
in the open-source neuronpedia repo):

    1. POST /api/graph/signed-put  -> { url, key, putRequestId }
    2. PUT  <presigned S3 url>     (body = the graph JSON, optionally gzipped)
    3. POST /api/graph/save-to-db  -> { message, url }   (url = viewer URL)

After a successful upload the rest of circuit-oracle treats the graph just
like one generated server-side: the JSON sits at the same S3 location, the
viewer URL is a normal `https://www.neuronpedia.org/<modelId>/graph?...`
link, and `inspect_feature` keeps working because the model_id (== scan)
matches the existing Neuronpedia source-set lookups.

API key: read from `NEURONPEDIA_API_KEY` env var by callers and passed in
explicitly. This module never touches the env directly so tests stay clean.
"""

from __future__ import annotations

import gzip
import json
import logging
from dataclasses import dataclass
from typing import Optional

import requests


NEURONPEDIA_BASE_URL = "https://www.neuronpedia.org"

# Neuronpedia's signed-put route caps individual files at 200 MiB
# (MAX_GRAPH_UPLOAD_SIZE_BYTES in apps/webapp/app/[modelId]/graph/utils.ts);
# the python client uses 100 MiB. We use the smaller limit to be safe.
MAX_UPLOAD_BYTES = 100 * 1024 * 1024

# Fields the save-to-db endpoint validates on metadata (see
# `apps/webapp/app/api/graph/save-to-db/route.ts`). Match these to the
# python client's pre-flight check so we fail fast with a clear error
# instead of getting a 400 from Neuronpedia.
REQUIRED_METADATA_FIELDS = ("prompt", "prompt_tokens", "scan", "slug")

logger = logging.getLogger(__name__)


class GraphUploadError(RuntimeError):
    """Raised when any leg of the upload (signed-put / S3 PUT / save-to-db) fails.

    Attributes:
        step: which leg failed ("signed_put", "s3_put", "save_to_db", "validation").
        status_code: HTTP status (None for non-HTTP failures).
        payload: server response body (json or text), truncated to 1 KiB.
    """

    def __init__(
        self,
        step: str,
        message: str,
        *,
        status_code: int | None = None,
        payload: object | None = None,
    ):
        self.step = step
        self.status_code = status_code
        self.payload = payload
        super().__init__(message)


@dataclass
class UploadedGraph:
    """Return shape of `upload_graph_json`. Mirrors the legacy
    `GraphGenResponse` field names where possible so callers can mostly
    treat the two interchangeably.

    Fields:
        slug:           graph slug (== metadata.slug from the input JSON).
        model_id:       Neuronpedia model id (== metadata.scan).
        viewer_url:     public viewer URL returned by save-to-db.
        s3_url:         the presigned S3 URL the JSON was PUT to (with query
                        params; strip them to get the public bucket path).
        s3_key:         the bucket key the file lives at on S3.
        put_request_id: the id of the put-request row, for orphan cleanup.
    """
    slug: str
    model_id: str
    viewer_url: str
    s3_url: str
    s3_key: str
    put_request_id: str


def _validate_graph_dict(graph: dict) -> tuple[str, str]:
    """Pre-flight check on the graph JSON. Returns (model_id, slug).

    Raises GraphUploadError(step="validation") on any missing field. We mirror
    the open-source python client's required-fields list so the error surfaces
    here rather than as an opaque 400 from save-to-db.
    """
    if not isinstance(graph, dict):
        raise GraphUploadError(
            "validation", f"Graph JSON must be a dict, got {type(graph).__name__}"
        )
    metadata = graph.get("metadata")
    if not isinstance(metadata, dict):
        raise GraphUploadError(
            "validation", "Graph JSON must contain a `metadata` dict (got missing or non-dict)"
        )
    missing = [f for f in REQUIRED_METADATA_FIELDS if not metadata.get(f)]
    if missing:
        raise GraphUploadError(
            "validation",
            f"Graph metadata missing required field(s): {', '.join(missing)}. "
            f"Need: {', '.join(REQUIRED_METADATA_FIELDS)}",
        )
    return str(metadata["scan"]), str(metadata["slug"])


def _truncate_payload(resp: requests.Response, limit: int = 1024) -> object:
    """Best-effort response body extraction for error messages."""
    try:
        body: object = resp.json()
    except ValueError:
        body = resp.text
    if isinstance(body, str) and len(body) > limit:
        body = body[:limit] + f"... (+{len(body) - limit} bytes)"
    return body


def _post_signed_put(
    *,
    api_key: str,
    base_url: str,
    filename: str,
    content_length: int,
    content_type: str,
    timeout: float,
) -> dict:
    url = f"{base_url.rstrip('/')}/api/graph/signed-put"
    body = {
        "filename": filename,
        "contentLength": content_length,
        "contentType": content_type,
    }
    try:
        resp = requests.post(
            url,
            json=body,
            headers={"Content-Type": "application/json", "x-api-key": api_key},
            timeout=timeout,
        )
    except requests.RequestException as ex:
        raise GraphUploadError(
            "signed_put", f"signed-put request failed: {ex!r}"
        ) from ex
    if resp.status_code != 200:
        raise GraphUploadError(
            "signed_put",
            f"signed-put returned HTTP {resp.status_code}",
            status_code=resp.status_code,
            payload=_truncate_payload(resp),
        )
    try:
        data = resp.json()
    except ValueError as ex:
        raise GraphUploadError(
            "signed_put", f"signed-put returned non-JSON body: {ex!r}",
            payload=resp.text[:1024],
        ) from ex
    if not data.get("url") or not data.get("putRequestId"):
        raise GraphUploadError(
            "signed_put",
            "signed-put response missing required fields (url, putRequestId)",
            payload=data,
        )
    return data


def _put_to_s3(
    *,
    presigned_url: str,
    body: bytes,
    content_type: str,
    content_encoding: str | None,
    timeout: float,
) -> None:
    headers = {"Content-Type": content_type}
    if content_encoding:
        headers["Content-Encoding"] = content_encoding
    try:
        resp = requests.put(presigned_url, data=body, headers=headers, timeout=timeout)
    except requests.RequestException as ex:
        raise GraphUploadError("s3_put", f"S3 PUT failed: {ex!r}") from ex
    if resp.status_code not in (200, 204):
        raise GraphUploadError(
            "s3_put",
            f"S3 PUT returned HTTP {resp.status_code}",
            status_code=resp.status_code,
            payload=_truncate_payload(resp),
        )


def _post_save_to_db(
    *,
    api_key: str,
    base_url: str,
    put_request_id: str,
    timeout: float,
) -> dict:
    url = f"{base_url.rstrip('/')}/api/graph/save-to-db"
    try:
        resp = requests.post(
            url,
            json={"putRequestId": put_request_id},
            headers={"Content-Type": "application/json", "x-api-key": api_key},
            timeout=timeout,
        )
    except requests.RequestException as ex:
        raise GraphUploadError(
            "save_to_db", f"save-to-db request failed: {ex!r}"
        ) from ex
    if resp.status_code != 200:
        raise GraphUploadError(
            "save_to_db",
            f"save-to-db returned HTTP {resp.status_code}",
            status_code=resp.status_code,
            payload=_truncate_payload(resp),
        )
    try:
        return resp.json()
    except ValueError as ex:
        raise GraphUploadError(
            "save_to_db", f"save-to-db returned non-JSON body: {ex!r}",
            payload=resp.text[:1024],
        ) from ex


def upload_graph_json(
    graph_dict: dict,
    *,
    api_key: str,
    filename: Optional[str] = None,
    base_url: str = NEURONPEDIA_BASE_URL,
    use_gzip: bool = True,
    timeout: float = 120.0,
) -> UploadedGraph:
    """Upload a user-supplied graph JSON to Neuronpedia (3-step flow).

    Args:
        graph_dict:   the parsed graph JSON. Must contain `metadata.{prompt,
                      prompt_tokens, scan, slug}` (validated upfront).
        api_key:      Neuronpedia API key (NEURONPEDIA_API_KEY). Sent as
                      `x-api-key` on the two webapp calls; never logged.
        filename:     S3-side filename. Defaults to `<slug>.json`. Must end
                      in `.json` (signed-put rejects anything else).
        base_url:     Neuronpedia origin. Override for staging.
        use_gzip:     gzip-compress the body before the S3 PUT. Matches the
                      open-source python client's behavior, so save-to-db
                      can transparently fetch + parse it back.
        timeout:      per-request HTTP timeout in seconds.

    Returns:
        UploadedGraph (slug, model_id, viewer_url, s3_url, s3_key, put_request_id).

    Raises:
        GraphUploadError: any leg failed. Inspect `.step` to localize.
    """
    if not api_key:
        raise GraphUploadError(
            "validation", "Neuronpedia api_key is required (NEURONPEDIA_API_KEY)"
        )

    model_id, slug = _validate_graph_dict(graph_dict)
    filename = filename or f"{slug}.json"
    if not filename.endswith(".json"):
        raise GraphUploadError(
            "validation", f"filename must end in .json (got {filename!r})"
        )

    raw_body = json.dumps(graph_dict).encode("utf-8")
    if use_gzip:
        body = gzip.compress(raw_body)
        content_encoding: str | None = "gzip"
    else:
        body = raw_body
        content_encoding = None

    if len(body) > MAX_UPLOAD_BYTES:
        raise GraphUploadError(
            "validation",
            f"Graph payload is {len(body)} bytes, exceeds {MAX_UPLOAD_BYTES}-byte limit",
        )

    # Step 1: get the presigned URL.
    sp = _post_signed_put(
        api_key=api_key,
        base_url=base_url,
        filename=filename,
        content_length=len(body),
        content_type="application/json",
        timeout=timeout,
    )
    presigned_url: str = sp["url"]
    put_request_id: str = sp["putRequestId"]
    s3_key: str = sp.get("key", "")
    logger.info(
        "neuronpedia signed-put granted: putRequestId=%s key=%s",
        put_request_id, s3_key or "<unknown>",
    )

    # Step 2: PUT to S3. If this leg succeeds but step 3 fails, the file is
    # orphaned in S3 (no DB row, no slug, no way to reach it through
    # /api/graph/delete). Surface the putRequestId in the warning so an
    # operator can manually clean it up via the Neuronpedia admin UI.
    try:
        _put_to_s3(
            presigned_url=presigned_url,
            body=body,
            content_type="application/json",
            content_encoding=content_encoding,
            timeout=timeout,
        )
    except GraphUploadError:
        # Failure before S3 accepted the body — nothing to leak.
        raise

    # Step 3: register in the DB.
    try:
        save = _post_save_to_db(
            api_key=api_key,
            base_url=base_url,
            put_request_id=put_request_id,
            timeout=timeout,
        )
    except GraphUploadError as ex:
        logger.warning(
            "neuronpedia save-to-db failed after S3 PUT succeeded — orphaned "
            "S3 object. putRequestId=%s key=%s. Manually clean up via the "
            "Neuronpedia admin UI. Underlying error: %s",
            put_request_id, s3_key or "<unknown>", ex,
        )
        raise

    viewer_url: str = save.get("url", "")
    return UploadedGraph(
        slug=slug,
        model_id=model_id,
        viewer_url=viewer_url,
        # Strip query string so callers get a stable canonical S3 URL.
        s3_url=presigned_url.split("?", 1)[0],
        s3_key=s3_key,
        put_request_id=put_request_id,
    )


def delete_graph(
    *,
    model_id: str,
    slug: str,
    api_key: str,
    base_url: str = NEURONPEDIA_BASE_URL,
    timeout: float = 30.0,
) -> dict:
    """Delete a user-uploaded graph (best-effort cleanup).

    Mirrors `POST /api/graph/delete` from the open-source neuronpedia repo:
    body `{ modelId, slug }`, returns `{ message }` on success. Only graphs
    owned by the API-key holder are deletable; anything else returns 403.

    Args:
        model_id: graph's `metadata.scan` value.
        slug:     graph's `metadata.slug` value.
        api_key:  Neuronpedia API key.

    Returns:
        Parsed JSON body of the delete response (`{message: str}`).

    Raises:
        GraphUploadError(step="delete"): on any non-2xx. Callers that treat
        cleanup as best-effort should catch this and log a warning rather
        than aborting the run.
    """
    if not api_key:
        raise GraphUploadError(
            "delete", "Neuronpedia api_key is required (NEURONPEDIA_API_KEY)"
        )
    url = f"{base_url.rstrip('/')}/api/graph/delete"
    try:
        resp = requests.post(
            url,
            json={"modelId": model_id, "slug": slug},
            headers={"Content-Type": "application/json", "x-api-key": api_key},
            timeout=timeout,
        )
    except requests.RequestException as ex:
        raise GraphUploadError("delete", f"delete request failed: {ex!r}") from ex
    if resp.status_code != 200:
        raise GraphUploadError(
            "delete",
            f"delete returned HTTP {resp.status_code}",
            status_code=resp.status_code,
            payload=_truncate_payload(resp),
        )
    try:
        return resp.json()
    except ValueError:
        return {"message": resp.text[:256]}
