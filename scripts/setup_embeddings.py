#!/usr/bin/env python3
"""Prepare local semantic HPO search (R1): get the embedding model and embed all HPO terms once.

1. Model file data/models/nomic-embed-text-v1.5.Q4_K_M.gguf (84 MB, Apache-2.0):
   copied from a local LM Studio installation if present, otherwise downloaded from Hugging Face.
2. Term embeddings data/cache/hpo_embeddings.npz (one vector per non-obsolete HPO term).

Usage:
    .venv/bin/python scripts/setup_embeddings.py                    # BioLORD-2023 (default search model)
    .venv/bin/python scripts/setup_embeddings.py --backend nomic    # general-purpose GGUF model
Requires the optional packages in requirements-semantic.txt.
"""

from __future__ import annotations

import shutil
import sys
import time
import urllib.request
from pathlib import Path

from ardds.ontology import load_ontology
import argparse

from ardds.semantic import (BIOLORD_CACHE, BIOLORD_DIR, BIOLORD_REPO, DEFAULT_CACHE, MODEL_URL,
                            build_embeddings, build_name_embeddings, llama_embedder, model_path,
                            save_embeddings, st_embedder)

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
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=("biolord", "nomic"), default="biolord")
    args = ap.parse_args()
    onto = load_ontology(ROOT / "data" / "hp.obo")
    t0 = time.perf_counter()
    if args.backend == "biolord":
        if not BIOLORD_DIR.exists():
            from huggingface_hub import snapshot_download
            print(f"model: downloading {BIOLORD_REPO} -> {BIOLORD_DIR.relative_to(ROOT)}")
            snapshot_download(BIOLORD_REPO, local_dir=BIOLORD_DIR,
                              allow_patterns=["*.json", "*.txt", "model.safetensors", "1_Pooling/*", "*.model"])
        embed = st_embedder(BIOLORD_DIR)
        ids, matrix = build_name_embeddings(
            onto, embed, progress=lambda d, n: print(f"  embedded {d:,}/{n:,} names ({time.perf_counter() - t0:.0f} s)", flush=True))
        save_embeddings(BIOLORD_CACHE, onto, ids, matrix, BIOLORD_DIR)
        print(f"embeddings: {BIOLORD_CACHE.relative_to(ROOT)} | {len(set(ids)):,} terms, {len(ids):,} names x {matrix.shape[1]} dims")
        return 0
    path = ensure_model()
    embed = llama_embedder(path)

    def progress(done: int, total: int) -> None:
        if done % 2048 < 64 or done == total:
            print(f"  embedded {done:,}/{total:,} terms ({time.perf_counter() - t0:.0f} s)", flush=True)

    ids, matrix = build_embeddings(onto, embed, progress=progress)
    save_embeddings(DEFAULT_CACHE, onto, ids, matrix, path)
    print(f"embeddings: {DEFAULT_CACHE.relative_to(ROOT)} | {len(ids):,} terms x {matrix.shape[1]} dims")
    return 0


if __name__ == "__main__":
    sys.exit(main())
