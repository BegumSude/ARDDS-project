#!/usr/bin/env python3
"""Prepare local semantic HPO search (R1): get the embedding model and embed all HPO terms once.

1. Model file data/models/nomic-embed-text-v1.5.Q4_K_M.gguf (84 MB, Apache-2.0):
   copied from a local LM Studio installation if present, otherwise downloaded from Hugging Face.
2. Term embeddings data/cache/hpo_embeddings.npz (one vector per non-obsolete HPO term).

Usage:
    .venv/bin/python scripts/setup_embeddings.py
Requires the optional package llama-cpp-python (see requirements.txt).
"""

from __future__ import annotations

import shutil
import sys
import time
import urllib.request
from pathlib import Path

from ardds.ontology import load_ontology
from ardds.semantic import (DEFAULT_CACHE, MODEL_URL, build_embeddings, llama_embedder, model_path,
                            save_embeddings)

ROOT = Path(__file__).resolve().parent.parent
LMSTUDIO_COPY = (Path.home() / ".lmstudio" / ".internal" / "bundled-models" / "nomic-ai"
                 / "nomic-embed-text-v1.5-GGUF" / "nomic-embed-text-v1.5.Q4_K_M.gguf")


def ensure_model() -> Path:
    path = model_path()
    if path.exists():
        print(f"model: {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path} (present)")
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    if LMSTUDIO_COPY.exists():
        shutil.copy2(LMSTUDIO_COPY, path)
        print(f"model: copied from LM Studio -> {path.relative_to(ROOT)}")
    else:
        print(f"model: downloading {MODEL_URL}")
        urllib.request.urlretrieve(MODEL_URL, path)
    return path


def main() -> int:
    path = ensure_model()
    onto = load_ontology(ROOT / "data" / "hp.obo")
    embed = llama_embedder(path)
    t0 = time.perf_counter()

    def progress(done: int, total: int) -> None:
        if done % 2048 < 64 or done == total:
            print(f"  embedded {done:,}/{total:,} terms ({time.perf_counter() - t0:.0f} s)", flush=True)

    ids, matrix = build_embeddings(onto, embed, progress=progress)
    save_embeddings(DEFAULT_CACHE, onto, ids, matrix, path)
    print(f"embeddings: {DEFAULT_CACHE.relative_to(ROOT)} | {len(ids):,} terms x {matrix.shape[1]} dims")
    return 0


if __name__ == "__main__":
    sys.exit(main())
