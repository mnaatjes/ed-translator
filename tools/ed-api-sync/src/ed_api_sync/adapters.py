"""Concrete AcquisitionAdapterPort implementations for ed-api-sync."""

from __future__ import annotations

import zlib
from pathlib import Path

import httpx
import orjson
from bs4 import BeautifulSoup
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from ed_api_sync.ports import AcquisitionAdapterPort, EndpointSpec, StagedPayload


@retry(
    retry=retry_if_exception_type(httpx.HTTPError),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    reraise=True,
)
def _http_get(url: str) -> bytes:
    with httpx.Client(headers={"User-Agent": "ed-api-sync/0.1"}, follow_redirects=True) as client:
        resp = client.get(url, timeout=20.0)
        resp.raise_for_status()
        return resp.content


class HttpJsonSchemaAdapter(AcquisitionAdapterPort):
    """Fetches a formal JSON Schema or OpenAPI JSON document via HTTP GET."""

    def fetch(
        self,
        spec: EndpointSpec,
        raw_dir: Path,
        *,
        max_rows: int = 1000,
    ) -> StagedPayload:
        raw_bytes = _http_get(spec.url)
        parsed = orjson.loads(raw_bytes)
        canonical = orjson.dumps(parsed, option=orjson.OPT_INDENT_2 | orjson.OPT_SORT_KEYS) + b"\n"
        return StagedPayload(
            filename=f"{spec.endpoint}.json",
            content=canonical,
            row_count=1,
        )


class HttpStreamSampleAdapter(AcquisitionAdapterPort):
    """Streams a bounded sample of .json.gz / .jsonl records into .jsonl."""

    def fetch(
        self,
        spec: EndpointSpec,
        raw_dir: Path,
        *,
        max_rows: int = 1000,
    ) -> StagedPayload:
        lines_out: list[bytes] = []
        decomp = zlib.decompressobj(16 + zlib.MAX_WBITS)
        buf = ""
        is_gz = spec.url.endswith(".gz")
        with (
            httpx.Client(
                headers={"User-Agent": "ed-api-sync/0.1"}, follow_redirects=True
            ) as client,
            client.stream("GET", spec.url, timeout=30.0) as resp,
        ):
            resp.raise_for_status()
            for chunk in resp.iter_bytes(chunk_size=16384):
                text = (
                    decomp.decompress(chunk).decode("utf-8", errors="replace")
                    if is_gz
                    else chunk.decode("utf-8", errors="replace")
                )
                buf += text
                while "\n" in buf:
                    line, buf = buf.split("\n", 1)
                    s = line.strip().rstrip(",")
                    if not s or s in {"[", "]"}:
                        continue
                    try:
                        obj = orjson.loads(s)
                    except orjson.JSONDecodeError:
                        continue
                    lines_out.append(orjson.dumps(obj))
                    if len(lines_out) >= max_rows:
                        break
                if len(lines_out) >= max_rows:
                    break

        content = b"\n".join(lines_out) + (b"\n" if lines_out else b"")
        return StagedPayload(
            filename=f"{spec.endpoint}.jsonl",
            content=content,
            row_count=len(lines_out),
        )


class LocalHtmlScrapeAdapter(AcquisitionAdapterPort):
    """Parses browser-saved HTML from .local/data/raw/<provider>/ into .jsonl."""

    def fetch(
        self,
        spec: EndpointSpec,
        raw_dir: Path,
        *,
        max_rows: int = 1000,
    ) -> StagedPayload:
        html_files = sorted(raw_dir.glob("*.html"))
        if not html_files:
            raise FileNotFoundError(f"No .html files in {raw_dir}; save browser HTML there first.")
        html_path = html_files[-1]
        soup = BeautifulSoup(html_path.read_text(encoding="utf-8", errors="replace"), "lxml")
        records: list[bytes] = []
        for pre in soup.find_all("pre"):
            txt = pre.get_text(strip=True)
            if "{" not in txt:
                continue
            try:
                obj = orjson.loads(txt)
            except orjson.JSONDecodeError:
                continue
            records.append(orjson.dumps(obj))
            if len(records) >= max_rows:
                break

        content = b"\n".join(records) + (b"\n" if records else b"")
        return StagedPayload(
            filename=f"{spec.endpoint}.jsonl",
            content=content,
            row_count=len(records),
            raw_path=html_path,
        )


class CapiOAuthCaptureAdapter(AcquisitionAdapterPort):
    """Fetches CAPI JSON via ED_CAPI_TOKEN or stages sanitized .json from raw/<provider>/."""

    def fetch(
        self,
        spec: EndpointSpec,
        raw_dir: Path,
        *,
        max_rows: int = 1000,
    ) -> StagedPayload:
        import os

        token = os.environ.get("ED_CAPI_TOKEN", "").strip()
        if token:
            with httpx.Client(
                headers={
                    "Authorization": f"Bearer {token}",
                    "User-Agent": "ed-api-sync/0.1",
                },
                follow_redirects=True,
            ) as client:
                resp = client.get(spec.url, timeout=20.0)
                resp.raise_for_status()
                parsed = orjson.loads(resp.content)
            canonical = (
                orjson.dumps(parsed, option=orjson.OPT_INDENT_2 | orjson.OPT_SORT_KEYS) + b"\n"
            )
            return StagedPayload(filename=f"{spec.endpoint}.json", content=canonical, row_count=1)

        json_files = sorted(raw_dir.glob("*.json"))
        if not json_files:
            raise FileNotFoundError(
                f"Set ED_CAPI_TOKEN or place a sanitized .json capture in {raw_dir}."
            )
        raw_path = json_files[-1]
        parsed = orjson.loads(raw_path.read_bytes())
        canonical = orjson.dumps(parsed, option=orjson.OPT_INDENT_2 | orjson.OPT_SORT_KEYS) + b"\n"
        return StagedPayload(
            filename=f"{spec.endpoint}.json",
            content=canonical,
            row_count=1,
            raw_path=raw_path,
        )
