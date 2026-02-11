"""
rag_engine.py
--------------
RAG (Retrieval-Augmented Generation) engine for AgriAdvisor Pro.

Features:
- Text RAG over agricultural knowledge base using FAISS + Sentence-BioBERT embeddings
- 500-token chunking via LlamaIndex token text splitter
- Simple hybrid search (semantic + keyword overlap re-ranking)
- Optional multimodal support: CLIP-based image embeddings combined with text queries

This module is designed to be imported by the FastAPI backend (`main.py`)
and higher-level LLM orchestration (`llm_advisor.py`).
"""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

try:
    import faiss  # type: ignore
except ImportError as e:  # pragma: no cover - runtime dependency check
    faiss = None  # type: ignore

try:
    from sentence_transformers import SentenceTransformer
except ImportError:  # pragma: no cover
    SentenceTransformer = None  # type: ignore

try:
    from transformers import CLIPModel, CLIPProcessor
except ImportError:  # pragma: no cover
    CLIPModel = None  # type: ignore
    CLIPProcessor = None  # type: ignore

try:
    from llama_index.core import Document, StorageContext, VectorStoreIndex
    from llama_index.core.node_parser import TokenTextSplitter
    from llama_index.vector_stores.faiss import FaissVectorStore
except ImportError as e:  # pragma: no cover
    raise ImportError(
        "llama_index and llama_index.vector_stores.faiss are required for rag_engine. "
        "Install with: pip install llama-index llama-index-vector-stores-faiss"
    ) from e


logger = logging.getLogger("agriadvisor.rag_engine")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


DEFAULT_TEXT_EMBED_MODEL = os.getenv(
    "AGRIADVISOR_TEXT_EMBED_MODEL", "all-MiniLM-L6-v2"
)
DEFAULT_CLIP_MODEL = os.getenv("AGRIADVISOR_CLIP_MODEL", "openai/clip-vit-base-patch32")

BASE_DATA_DIR = Path(os.getenv("AGRIADVISOR_DATA_DIR", "data")).resolve()
KNOWLEDGE_BASE_DIR = BASE_DATA_DIR / "knowledge_base"
INDEX_DIR = BASE_DATA_DIR / "indices"
INDEX_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class RagConfig:
    """Configuration for the RAG engine."""

    text_embed_model_name: str = DEFAULT_TEXT_EMBED_MODEL
    clip_model_name: str = DEFAULT_CLIP_MODEL
    faiss_index_path: Path = INDEX_DIR / "text_faiss.index"
    metadata_path: Path = INDEX_DIR / "text_metadata.json"
    chunk_size_tokens: int = 500
    chunk_overlap_tokens: int = 50
    top_k: int = 5
    max_docs: Optional[int] = None  # Limit docs during experimentation


class TextEmbedder:
    """Sentence-BioBERT based text embedding wrapper."""

    def __init__(self, model_name: str) -> None:
        if SentenceTransformer is None:  # pragma: no cover
            raise ImportError(
                "sentence-transformers is required for TextEmbedder. "
                "Install with: pip install sentence-transformers"
            )
        logger.info("Loading SentenceTransformer model: %s", model_name)
        self._model = SentenceTransformer(model_name)

    def encode(self, texts: List[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self._model.get_sentence_embedding_dimension()), dtype="float32")
        embeddings = self._model.encode(
            texts,
            batch_size=32,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return embeddings.astype("float32")


class ImageEmbedder:
    """CLIP-based image embedding wrapper for multimodal RAG."""

    def __init__(self, model_name: str) -> None:
        if CLIPModel is None or CLIPProcessor is None:  # pragma: no cover
            raise ImportError(
                "transformers[torch] with CLIPModel and CLIPProcessor is required for ImageEmbedder. "
                "Install with: pip install 'transformers[torch]'"
            )
        logger.info("Loading CLIP model: %s", model_name)
        self._model = CLIPModel.from_pretrained(model_name)
        self._processor = CLIPProcessor.from_pretrained(model_name)

    def encode_image(self, image: Any) -> np.ndarray:
        """
        Encode an image into an embedding vector.

        Parameters
        ----------
        image : Any
            A PIL.Image.Image or numpy array compatible with CLIPProcessor.
        """
        inputs = self._processor(images=image, return_tensors="pt")
        with np.errstate(all="ignore"):  # silence potential numerical warnings
            outputs = self._model.get_image_features(**inputs)
        emb = outputs.detach().cpu().numpy().astype("float32")
        return emb


class RagEngine:
    """
    Core RAG engine for AgriAdvisor Pro.

    Responsibilities:
    - Build and persist FAISS index over chunked documents
    - Expose semantic + hybrid search
    - Provide multimodal query support (text + image)
    """

    def __init__(self, config: Optional[RagConfig] = None) -> None:
        self.config = config or RagConfig()
        logger.info("Initializing RagEngine with config: %s", asdict(self.config))

        if faiss is None:  # pragma: no cover
            raise ImportError(
                "faiss is required for RagEngine. "
                "Install with: pip install faiss-cpu"
            )

        self.text_embedder = TextEmbedder(self.config.text_embed_model_name)
        self.image_embedder: Optional[ImageEmbedder] = None  # Lazy init

        self._faiss_index: Optional[faiss.IndexFlatIP] = None  # type: ignore
        self._documents: List[Document] = []
        self._metadata: List[Dict[str, Any]] = []

        # Attempt to load existing index/metadata
        self._load_index_if_available()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def ensure_image_embedder(self) -> None:
        """Lazy-load the CLIP-based image embedder."""
        if self.image_embedder is None:
            self.image_embedder = ImageEmbedder(self.config.clip_model_name)

    def ingest_directory(self, directory: Path = KNOWLEDGE_BASE_DIR, rebuild: bool = False) -> None:
        """
        Ingest all supported files from a directory tree into the FAISS index.

        Supported (for now):
        - .txt, .md
        - .json (expects {'text': ..., 'meta': {...}} records or list of such)
        - PDFs and CSVs can be added later in data_pipeline.py using dedicated ETL
        """
        directory = directory.resolve()
        if not directory.exists():
            raise FileNotFoundError(f"Knowledge base directory does not exist: {directory}")

        logger.info("Ingesting documents from %s (rebuild=%s)", directory, rebuild)

        documents: List[Document] = []
        for path in directory.rglob("*"):
            if not path.is_file():
                continue
            suffix = path.suffix.lower()
            try:
                if suffix in {".txt", ".md"}:
                    documents.extend(self._load_text_file(path))
                elif suffix == ".json":
                    documents.extend(self._load_json_file(path))
                else:
                    # PDF/CSV ingestion will be handled via ETL in data_pipeline.py
                    logger.debug("Skipping unsupported file type for now: %s", path)
            except Exception as exc:  # pragma: no cover - defensive logging
                logger.exception("Failed to load %s: %s", path, exc)

            if self.config.max_docs is not None and len(documents) >= self.config.max_docs:
                logger.warning(
                    "Reached max_docs limit (%d); stopping ingestion early.",
                    self.config.max_docs,
                )
                break

        if not documents:
            logger.warning("No documents loaded from directory: %s", directory)
            return

        self._build_index(documents, rebuild=rebuild)

    def query(
        self,
        query_text: Optional[str] = None,
        query_image: Optional[Any] = None,
        top_k: Optional[int] = None,
        hybrid: bool = True,
    ) -> List[Dict[str, Any]]:
        """
        Query the RAG index.

        Parameters
        ----------
        query_text : Optional[str]
            Farmer's natural language question or context.
        query_image : Optional[Any]
            Optional pest/disease image (PIL.Image or ndarray) for multimodal queries.
        top_k : Optional[int]
            Number of documents to retrieve (defaults to config.top_k).
        hybrid : bool
            If True, apply simple hybrid re-ranking (semantic + keyword overlap).

        Returns
        -------
        List[Dict[str, Any]]
            List of retrieved chunks with scores and metadata.
        """
        if self._faiss_index is None or not self._documents:
            raise RuntimeError("RAG index is not initialized. Call ingest_directory() first.")

        if query_text is None and query_image is None:
            raise ValueError("At least one of query_text or query_image must be provided.")

        k = top_k or self.config.top_k

        # Build query embedding
        query_vector = self._build_query_embedding(query_text=query_text, query_image=query_image)

        # Perform semantic search
        scores, indices = self._semantic_search(query_vector, k=k)

        # Build candidate results
        candidates = []
        for score, idx in zip(scores, indices):
            if idx < 0 or idx >= len(self._documents):
                continue
            doc = self._documents[idx]
            meta = self._metadata[idx] if idx < len(self._metadata) else {}
            candidates.append(
                {
                    "score_semantic": float(score),
                    "text": doc.text,
                    "metadata": meta,
                }
            )

        # Hybrid re-ranking
        if hybrid and query_text:
            candidates = self._hybrid_rerank(query_text, candidates)

        # Attach overall score
        for c in candidates:
            c["score"] = float(c.get("score_hybrid", c["score_semantic"]))

        # Sort by final score desc
        candidates.sort(key=lambda x: x["score"], reverse=True)

        return candidates[:k]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _load_index_if_available(self) -> None:
        """Load existing FAISS index and metadata if present."""
        if not self.config.faiss_index_path.exists() or not self.config.metadata_path.exists():
            logger.info("No existing RAG index found; a new one will be built on first ingestion.")
            return

        logger.info("Loading existing FAISS index from %s", self.config.faiss_index_path)
        self._faiss_index = faiss.read_index(str(self.config.faiss_index_path))

        logger.info("Loading metadata from %s", self.config.metadata_path)
        with self.config.metadata_path.open("r", encoding="utf-8") as f:
            meta_json = json.load(f)

        self._metadata = meta_json.get("metadata", [])
        texts = meta_json.get("texts", [])

        if len(texts) != len(self._metadata):
            logger.warning(
                "Metadata/text length mismatch (texts=%d, metadata=%d). "
                "Some entries may be misaligned.",
                len(texts),
                len(self._metadata),
            )

        self._documents = [Document(text=t, metadata=m) for t, m in zip(texts, self._metadata)]
        logger.info(
            "Loaded RAG index with %d documents from disk.",
            len(self._documents),
        )

    def _build_index(self, documents: List[Document], rebuild: bool = False) -> None:
        """Build (or rebuild) the FAISS index from documents."""
        logger.info("Building FAISS index over %d raw documents", len(documents))

        splitter = TokenTextSplitter(
            chunk_size=self.config.chunk_size_tokens,
            chunk_overlap=self.config.chunk_overlap_tokens,
        )

        # Chunk documents
        nodes = splitter.get_nodes_from_documents(documents)
        texts = [n.get_content() for n in nodes]
        metadata = [n.metadata for n in nodes]

        if not texts:
            raise ValueError("No text chunks produced from documents; check your data.")

        logger.info("Created %d text chunks from %d documents", len(texts), len(documents))

        # Compute embeddings
        embeddings = self.text_embedder.encode(texts)
        dim = embeddings.shape[1]

        if rebuild or self._faiss_index is None:
            logger.info("Initializing a new FAISS index (dim=%d)", dim)
            index = faiss.IndexFlatIP(dim)
        else:
            index = self._faiss_index
            if index.d != dim:  # pragma: no cover
                raise ValueError(
                    f"Existing FAISS index dimension {index.d} does not match embedding dim {dim}"
                )

        # Normalize embeddings for inner product similarity
        faiss.normalize_L2(embeddings)
        index.add(embeddings)

        # Persist to disk
        logger.info("Saving FAISS index to %s", self.config.faiss_index_path)
        faiss.write_index(index, str(self.config.faiss_index_path))

        meta_json = {
            "texts": texts,
            "metadata": metadata,
        }
        logger.info("Saving metadata to %s", self.config.metadata_path)
        with self.config.metadata_path.open("w", encoding="utf-8") as f:
            json.dump(meta_json, f, ensure_ascii=False)

        # Update in-memory state
        self._faiss_index = index
        self._documents = [Document(text=t, metadata=m) for t, m in zip(texts, metadata)]
        self._metadata = metadata

        logger.info("FAISS index built with %d chunks.", len(self._documents))

    def _semantic_search(self, query_vector: np.ndarray, k: int) -> Tuple[np.ndarray, np.ndarray]:
        """Perform semantic search against FAISS index."""
        if self._faiss_index is None:
            raise RuntimeError("FAISS index is not initialized.")

        # Normalize query vector
        faiss.normalize_L2(query_vector)
        scores, indices = self._faiss_index.search(query_vector, k)
        scores = scores[0]
        indices = indices[0]
        return scores, indices

    def _build_query_embedding(
        self,
        query_text: Optional[str],
        query_image: Optional[Any],
    ) -> np.ndarray:
        """
        Build a unified query embedding, optionally combining text and image.
        """
        text_vec: Optional[np.ndarray] = None
        image_vec: Optional[np.ndarray] = None

        if query_text:
            text_vec = self.text_embedder.encode([query_text])

        if query_image is not None:
            self.ensure_image_embedder()
            assert self.image_embedder is not None  # for type checkers
            image_vec = self.image_embedder.encode_image(query_image)

        if text_vec is not None and image_vec is not None:
            # Simple fusion: average text and image vectors
            if text_vec.shape[1] != image_vec.shape[1]:  # pragma: no cover
                logger.warning(
                    "Text and image embedding dims differ (%d vs %d); using text only.",
                    text_vec.shape[1],
                    image_vec.shape[1],
                )
                return text_vec
            combined = (text_vec + image_vec) / 2.0
            return combined

        if text_vec is not None:
            return text_vec
        if image_vec is not None:
            return image_vec

        raise ValueError("At least one of query_text or query_image must be provided.")

    @staticmethod
    def _tokenize_for_overlap(text: str) -> List[str]:
        return [t.lower() for t in text.split() if t.isalpha() or t.isalnum()]

    def _hybrid_rerank(
        self, query_text: str, candidates: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Simple hybrid re-ranking: combine semantic score with keyword overlap.

        This is intentionally lightweight; a more advanced BM25 re-ranker
        (e.g., rank_bm25) can be plugged in later.
        """
        query_tokens = set(self._tokenize_for_overlap(query_text))
        if not query_tokens:
            return candidates

        max_semantic = max((c["score_semantic"] for c in candidates), default=1.0) or 1.0

        for c in candidates:
            doc_tokens = set(self._tokenize_for_overlap(c["text"]))
            if not doc_tokens:
                overlap_score = 0.0
            else:
                overlap = len(query_tokens & doc_tokens)
                overlap_score = overlap / (len(query_tokens) + 1e-6)

            semantic_norm = c["score_semantic"] / max_semantic
            # Weighted combination: semantic 0.7, lexical 0.3
            hybrid_score = 0.7 * semantic_norm + 0.3 * overlap_score
            c["score_hybrid"] = float(hybrid_score)

        return candidates

    # ------------------------------------------------------------------
    # File loaders
    # ------------------------------------------------------------------
    @staticmethod
    def _load_text_file(path: Path) -> List[Document]:
        with path.open("r", encoding="utf-8") as f:
            text = f.read()
        if not text.strip():
            logger.warning("Empty text file skipped: %s", path)
            return []
        meta = {"source": str(path), "type": "text"}
        return [Document(text=text, metadata=meta)]

    @staticmethod
    def _load_json_file(path: Path) -> List[Document]:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)

        docs: List[Document] = []

        def _make_doc(record: Dict[str, Any]) -> Optional[Document]:
            text = record.get("text") or record.get("content")
            if not text:
                return None
            meta = record.get("meta", {})
            meta.update({"source": str(path), "type": "json"})
            return Document(text=text, metadata=meta)

        if isinstance(data, list):
            for rec in data:
                if isinstance(rec, dict):
                    doc = _make_doc(rec)
                    if doc:
                        docs.append(doc)
        elif isinstance(data, dict):
            doc = _make_doc(data)
            if doc:
                docs.append(doc)
        else:
            logger.warning("Unsupported JSON structure in %s; expected dict or list of dicts.", path)

        if not docs:
            logger.warning("No valid text entries found in JSON file: %s", path)

        return docs


__all__ = ["RagConfig", "RagEngine", "TextEmbedder", "ImageEmbedder"]


if __name__ == "__main__":
    # Test run
    print("Initializing RAG Engine...")
    engine = RagEngine()
    
    print("Ingesting knowledge base...")
    engine.ingest_directory(rebuild=True)
    
    query = "What diseases affect Banana?"
    print(f"\nQuerying: {query}")
    results = engine.query(query_text=query, top_k=3)
    
    for i, res in enumerate(results):
        print(f"\nResult {i+1} (Score: {res['score']:.4f}):")
        print(f"Text: {res['text'][:200]}...")
        print(f"Source: {res['metadata'].get('source', 'Unknown')}")

