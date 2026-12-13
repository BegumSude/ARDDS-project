"""Local semantic HPO search (R1): sentence embeddings + fusion with the lexical index.

Lexical search (``ardds.search``) only finds terms that share word stems with the query, so lay or
clinical paraphrases ("hole between heart ventricles" -> Ventricular septal defect) are missed.
This module embeds every non-obsolete HPO term (label, synonyms and definition) once with a local
general-purpose embedding model (nomic-embed-text-v1.5, GGUF, run by llama.cpp on the CPU/GPU of
the laptop) and, at query time, embeds the typed finding and ranks terms by cosine similarity.
The lexical and semantic rankings are merged with reciprocal rank fusion (RRF, k = 60, the
standard default; no parameter was fitted to the R1 phrases). Nothing leaves the computer.

The model is optional. If the model file or ``llama_cpp`` is missing, ``load_semantic_index``
returns ``None`` and the application falls back to lexical search only.

Build the term embeddings once with ``scripts/setup_embeddings.py``.
"""

from __future__ import annotations

import atexit
import hashlib
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Sequence

import numpy as np

from ardds.ontology import Ontology
from ardds.search import normalize_text, search_terms

ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_MODEL = ROOT / "data" / "models" / "nomic-embed-text-v1.5.Q4_K_M.gguf"
DEFAULT_CACHE = ROOT / "data" / "cache" / "hpo_embeddings.npz"
MODEL_URL = (
    "https://huggingface.co/nomic-ai/nomic-embed-text-v1.5-GGUF/resolve/main/"
    "nomic-embed-text-v1.5.Q4_K_M.gguf"
)
BIOLORD_DIR = ROOT / "data" / "models" / "BioLORD-2023"
BIOLORD_CACHE = ROOT / "data" / "cache" / "hpo_embeddings_biolord.npz"
BIOLORD_REPO = "FremyCompany/BioLORD-2023"
DOC_PREFIX = "search_document: "
QUERY_PREFIX = "search_query: "
RRF_K = 60
POOL = 50  # candidates taken from each ranking before fusion
MAX_DOC_CHARS = 600

Embedder = Callable[[Sequence[str]], np.ndarray]


def term_document(info: dict[str, Any]) -> str:
    """Text embedded for one HPO term: label, synonyms and definition."""
    parts = [info["name"]]
    syns = [s for s in info["synonyms"] if s and s != info["name"]]
    if syns:
        parts.append("Also called: " + "; ".join(syns[:8]))
    if info.get("definition"):
        parts.append(info["definition"])
    return (". ".join(parts))[:MAX_DOC_CHARS]


def _unit(rows: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(rows, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return rows / norms


def model_path() -> Path:
    return Path(os.environ.get("ARDDS_EMBED_MODEL", DEFAULT_MODEL))


def llama_embedder(path: Path, n_threads: int | None = None) -> Embedder:
    """Return a function that embeds a batch of texts with llama.cpp (mean pooling)."""
    from llama_cpp import Llama  # imported lazily: optional dependency

    llm = Llama(
        model_path=str(path),
        embedding=True,
        n_gpu_layers=-1,  # use the GPU (Metal on Apple Silicon) when llama.cpp was built with it
        n_ctx=512,
        n_batch=512,
        n_threads=n_threads or max(1, (os.cpu_count() or 2) - 1),
        verbose=False,
    )
    # Free the model before interpreter shutdown; otherwise ggml's Metal backend can abort at exit.
    atexit.register(llm.close)

    def embed(texts: Sequence[str]) -> np.ndarray:
        out = llm.create_embedding(list(texts))
        return np.asarray([d["embedding"] for d in out["data"]], dtype=np.float32)

    return embed


def _ontology_key(onto: Ontology, ids: list[str]) -> str:
    h = hashlib.sha256()
    for tid in ids:
        h.update(tid.encode())
        h.update(term_document(onto.terms[tid]).encode())
    return h.hexdigest()


@dataclass
class SemanticIndex:
    ids: list[str]  # one row per vector; a term may own several rows (label and synonyms)
    matrix: np.ndarray  # unit-normalised embeddings, float32
    embed: Embedder
    query_prefix: str = QUERY_PREFIX

    def rank(self, query: str, k: int = POOL) -> list[tuple[str, float]]:
        q = self.embed([self.query_prefix + query])
        q = _unit(q.astype(np.float32))[0]
        sims = self.matrix @ q
        n = min(len(self.ids), k * 8)
        top = np.argpartition(-sims, n - 1)[:n]
        top = top[np.argsort(-sims[top], kind="stable")]
        out: list[tuple[str, float]] = []
        seen: set[str] = set()
        for i in top:  # best-matching row per term
            tid = self.ids[i]
            if tid not in seen:
                seen.add(tid)
                out.append((tid, float(sims[i])))
                if len(out) == k:
                    break
        return out


def build_embeddings(onto: Ontology, embed: Embedder, batch: int = 64,
                     progress: Callable[[int, int], None] | None = None) -> tuple[list[str], np.ndarray]:
    ids = sorted(tid for tid, info in onto.terms.items() if not info["obsolete"] and info["name"])
    rows = []
    for start in range(0, len(ids), batch):
        chunk = ids[start:start + batch]
        rows.append(embed([DOC_PREFIX + term_document(onto.terms[t]) for t in chunk]))
        if progress:
            progress(min(start + batch, len(ids)), len(ids))
    return ids, _unit(np.vstack(rows).astype(np.float32))


def term_names(info: dict[str, Any]) -> list[str]:
    """Label and distinct synonyms of a term (each embedded separately for BioLORD)."""
    out, seen = [], set()
    for s in [info["name"], *info["synonyms"]]:
        key = normalize_text(s)
        if key and key not in seen:
            seen.add(key)
            out.append(s)
    return out


def st_embedder(path: Path, device: str | None = None) -> Embedder:
    """Sentence-transformers model (BioLORD-2023). Bulk embedding uses the Apple GPU (MPS) when
    available; single queries run on the CPU, which avoids GPU re-compilation for every new
    query length and keeps latency steady."""
    import torch
    from sentence_transformers import SentenceTransformer

    device = device or ("mps" if torch.backends.mps.is_available() else "cpu")
    model = SentenceTransformer(str(path), device=device)

    def embed(texts: Sequence[str]) -> np.ndarray:
        return model.encode(list(texts), batch_size=256, convert_to_numpy=True, normalize_embeddings=True)

    return embed


def build_name_embeddings(onto: Ontology, embed: Embedder, batch: int = 2048,
                          progress: Callable[[int, int], None] | None = None) -> tuple[list[str], np.ndarray]:
    ids: list[str] = []
    texts: list[str] = []
    for tid in sorted(t for t, info in onto.terms.items() if not info["obsolete"] and info["name"]):
        for name in term_names(onto.terms[tid]):
            ids.append(tid)
            texts.append(name)
    rows = []
    for start in range(0, len(texts), batch):
        rows.append(embed(texts[start:start + batch]))
        if progress:
            progress(min(start + batch, len(texts)), len(texts))
    return ids, _unit(np.vstack(rows).astype(np.float32))


def save_embeddings(path: Path, onto: Ontology, ids: list[str], matrix: np.ndarray, model: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, ids=np.array(ids), matrix=matrix.astype(np.float16),
                        key=np.array(_ontology_key(onto, sorted(set(ids)))), model=np.array(model.name))


def load_semantic_index(onto: Ontology, cache: Path | None = None,
                        embedder: Embedder | None = None, backend: str | None = None) -> SemanticIndex | None:
    """Load the cached term embeddings and the query model; ``None`` if either is unavailable.

    Backend: ``ARDDS_EMBED_BACKEND`` (``biolord``, ``nomic`` or ``none``); by default BioLORD when its
    model and embeddings are present, otherwise nomic.
    """
    backend = backend or os.environ.get("ARDDS_EMBED_BACKEND")
    if backend == "none":  # semantic search switched off: lexical search only
        return None
    if backend is None and cache is None:
        backend = "biolord" if BIOLORD_CACHE.exists() and BIOLORD_DIR.exists() else "nomic"
    if backend == "biolord":
        cache = cache or BIOLORD_CACHE
        if not cache.exists():
            return None
        data = np.load(cache, allow_pickle=False)
        ids = [str(x) for x in data["ids"]]
        if str(data["key"]) != _ontology_key(onto, sorted(set(ids))):
            return None
        if embedder is None:
            if not BIOLORD_DIR.exists():
                return None
            try:
                embedder = st_embedder(BIOLORD_DIR, device="cpu")
            except Exception:  # missing torch / sentence-transformers: lexical search only
                return None
        return SemanticIndex(ids=ids, matrix=data["matrix"].astype(np.float32), embed=embedder, query_prefix="")
    cache = cache or DEFAULT_CACHE
    if not cache.exists():
        return None
    data = np.load(cache, allow_pickle=False)
    ids = [str(x) for x in data["ids"]]
    if str(data["key"]) != _ontology_key(onto, sorted(set(ids))):
        return None  # embeddings were built for another HPO release
    if embedder is None:
        path = model_path()
        if not path.exists():
            return None
        try:
            embedder = llama_embedder(path)
        except Exception:  # missing llama_cpp or unreadable model: fall back to lexical search
            return None
    return SemanticIndex(ids=ids, matrix=data["matrix"].astype(np.float32), embed=embedder)


def hybrid_search(onto: Ontology, query: str, sem: SemanticIndex | None, k: int = 10) -> list[dict[str, Any]]:
    """Lexical search fused with semantic search (reciprocal rank fusion).

    An exact label or synonym match always stays first. Results found only by the semantic
    ranking are returned with ``kind = "semantic"``.
    """
    lexical = search_terms(onto, query, k=POOL)
    if sem is None or not normalize_text(query):
        return lexical[:k]
    semantic = sem.rank(query, k=POOL)

    scores: dict[str, float] = {}
    for r, hit in enumerate(lexical, 1):
        scores[hit["id"]] = scores.get(hit["id"], 0.0) + 1.0 / (RRF_K + r)
    for r, (tid, _) in enumerate(semantic, 1):
        scores[tid] = scores.get(tid, 0.0) + 1.0 / (RRF_K + r)

    lex_by_id = {hit["id"]: hit for hit in lexical}
    norm_q = normalize_text(query)
    exact = [h["id"] for h in lexical if normalize_text(h["matched_text"]) == norm_q]
    order = sorted(scores, key=lambda t: (t not in exact, -scores[t], t))[:k]
    out = []
    for tid in order:
        if tid in lex_by_id:
            out.append(lex_by_id[tid])
        else:
            name = onto.terms[tid]["name"]
            out.append({"id": tid, "name": name, "matched_text": name, "kind": "semantic"})
    return out
