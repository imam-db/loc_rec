"""Pengambilan data dari sumber luar, dengan cache di data/<city>/raw/.

Setiap unduhan disimpan apa adanya, sehingga tahap pipeline bisa diulang tanpa
mengunduh lagi. Gunakan refresh=True untuk memaksa unduh ulang.
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

import requests

log = logging.getLogger(__name__)

USER_AGENT = "loc-rec-pipeline/0.1 (portfolio project; data pipeline)"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"


def _get_with_retry(method: str, url: str, *, attempts: int = 5, **kwargs) -> requests.Response:
    wait = 10
    for attempt in range(1, attempts + 1):
        try:
            resp = requests.request(method, url, headers={"User-Agent": USER_AGENT}, timeout=300, **kwargs)
        except requests.RequestException as exc:
            if attempt == attempts:
                raise
            log.warning("Permintaan gagal (%s), coba lagi dalam %ss", exc, wait)
        else:
            if resp.status_code == 200:
                return resp
            if resp.status_code not in (429, 502, 503, 504) or attempt == attempts:
                resp.raise_for_status()
            log.warning("Server membalas %s, coba lagi dalam %ss", resp.status_code, wait)
        time.sleep(wait)
        wait *= 2
    raise RuntimeError("tidak tercapai")


def overpass(query: str, cache: Path, *, refresh: bool = False) -> dict:
    """Jalankan query Overpass (format JSON) dan simpan hasilnya di cache."""
    if cache.exists() and not refresh:
        return json.loads(cache.read_text(encoding="utf-8"))
    log.info("Overpass: mengambil %s", cache.name)
    resp = _get_with_retry("POST", OVERPASS_URL, data={"data": query})
    data = resp.json()
    if data.get("remark"):
        # Overpass mengembalikan 200 dengan "remark" bila query kehabisan waktu atau memori.
        raise RuntimeError(f"Overpass tidak lengkap untuk {cache.name}: {data['remark']}")
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(data), encoding="utf-8")
    return data


def download_stream(url: str, dest: Path) -> Path:
    """Unduh file besar langsung ke disk (tanpa cache; pemanggil yang mengurus)."""
    log.info("Mengunduh %s", url)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, headers={"User-Agent": USER_AGENT}, stream=True, timeout=300) as resp:
        resp.raise_for_status()
        size = 0
        with dest.open("wb") as f:
            for chunk in resp.iter_content(chunk_size=1 << 20):
                f.write(chunk)
                size += len(chunk)
    log.info("Selesai: %.1f MB", size / 1e6)
    return dest


def download(url: str, cache: Path, *, refresh: bool = False) -> Path:
    """Unduh file kecil apa adanya ke cache."""
    if cache.exists() and not refresh:
        return cache
    log.info("Mengunduh %s", url)
    resp = _get_with_retry("GET", url)
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_bytes(resp.content)
    return cache
