"""Hybrid Retrieval (Dense + BM25) with Reciprocal Rank Fusion (RRF), Reranker, and Query Expansion."""

import math
import re
from collections import Counter
from typing import Any, Dict, List, Optional

from src.modules.m6_vectorstore.store import VectorStoreManager
from src.providers.base import (
    ChunkMetadata,
    EmbedderProvider,
    RerankerProvider,
    SearchResult,
)


class BM25Retriever:
    """Lightweight in-process BM25 lexical retriever for agricultural knowledge texts."""

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.corpus: List[Dict[str, Any]] = []
        self.doc_lengths: List[int] = []
        self.avg_doc_len: float = 0.0
        self.doc_freqs: Dict[str, int] = Counter()
        self.total_docs: int = 0

    @staticmethod
    def tokenize(text: str) -> List[str]:
        # Normalize and split on non-alphanumeric/indic characters
        text = text.lower()
        tokens = re.findall(r"[\w\u0900-\u097F]+", text)
        return [t for t in tokens if len(t) > 1]

    def index_corpus(self, chunks: List[Dict[str, Any]]):
        self.corpus = chunks
        self.total_docs = len(chunks)
        self.doc_lengths = []
        self.doc_freqs = Counter()

        for chunk in chunks:
            tokens = set(self.tokenize(chunk["content"]))
            self.doc_lengths.append(len(chunk["content"].split()))
            for t in tokens:
                self.doc_freqs[t] += 1

        self.avg_doc_len = sum(self.doc_lengths) / max(1, self.total_docs)

    def search(
        self,
        query: str,
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[SearchResult]:
        q_tokens = self.tokenize(query)
        if not q_tokens or not self.corpus:
            return []

        scores = []
        for idx, chunk in enumerate(self.corpus):
            meta: ChunkMetadata = chunk["metadata"]

            # Apply filters
            if filters:
                if "approval_status" in filters and meta.approval_status != filters["approval_status"]:
                    continue
                if "crop" in filters and filters["crop"]:
                    crop_f = filters["crop"].lower()
                    if not (meta.crop and crop_f in meta.crop.lower() or meta.crop == "All Crops"):
                        continue
                if "state" in filters and filters["state"]:
                    state_f = filters["state"].lower()
                    if not (meta.state and (state_f in meta.state.lower() or meta.state == "All India")):
                        continue

            doc_text = chunk["content"]
            doc_tokens = self.tokenize(doc_text)
            doc_len = len(doc_tokens)
            term_counts = Counter(doc_tokens)

            doc_score = 0.0
            for qt in q_tokens:
                if qt not in term_counts:
                    continue
                tf = term_counts[qt]
                df = self.doc_freqs.get(qt, 0)
                # BM25 IDF
                idf = math.log((self.total_docs - df + 0.5) / (df + 0.5) + 1.0)
                # Term score
                numerator = tf * (self.k1 + 1)
                denominator = tf + self.k1 * (1 - self.b + self.b * (doc_len / max(1, self.avg_doc_len)))
                doc_score += idf * (numerator / max(1e-9, denominator))

            if doc_score > 0.0:
                scores.append((doc_score, chunk))

        scores.sort(key=lambda x: x[0], reverse=True)
        top_results = scores[:top_k]

        results = []
        for score, chunk in top_results:
            results.append(
                SearchResult(
                    chunk_id=chunk["chunk_id"],
                    doc_id=chunk["metadata"].doc_id,
                    title=chunk["metadata"].title,
                    content=chunk["content"],
                    metadata=chunk["metadata"],
                    bm25_score=round(float(score), 4),
                )
            )
        return results


class HybridRetriever:
    """Combines Dense Vector Search + BM25 Lexical Search via Reciprocal Rank Fusion (RRF) and Reranking."""

    def __init__(
        self,
        vector_store: VectorStoreManager,
        embedder: EmbedderProvider,
        reranker: RerankerProvider,
        rrf_constant: int = 60,
    ):
        self.vector_store = vector_store
        self.embedder = embedder
        self.reranker = reranker
        self.rrf_constant = rrf_constant
        self.bm25 = BM25Retriever()

        # Domain query expansion synonyms
        self.synonyms = {
            "yellow leaves": ["peeli patti", "pivli pane", "chlorosis", "magnesium", "parawilt", "पीली पत्ती", "पिवळी पाने"],
            "pink bollworm": ["gulabi sundi", "gulabi bondali", "गुलाबी बोंडअळी", "गुलाबी सुंडी"],
            "rust": ["gerua", "ratua", "tambera", "तांबेरा", "गेरुआ"],
            "cotton": ["kapas", "kapus", "कपास", "कापूस"],
            "soybean": ["सोयाबीन"],
            "wheat": ["gehun", "gahu", "गेहूं", "गहू"],
            "paddy": ["dhan", "bhat", "चावल", "भात"],
            "chickpea": ["chana", "harbara", "चना", "हरभरा"],
        }

    def index_documents(self, chunks: List[Dict[str, Any]]):
        """Build both dense vector index and BM25 index."""
        texts = [c["content"] for c in chunks]
        vectors = self.embedder.embed_texts(texts)
        self.vector_store.index_chunks(chunks, vectors)
        self.bm25.index_corpus(chunks)

    def expand_query(self, query: str) -> str:
        """Enrich query with agricultural domain synonyms."""
        q_lower = query.lower()
        expanded_terms = []
        for key, syns in self.synonyms.items():
            if key in q_lower or any(s in q_lower for s in syns):
                expanded_terms.extend(syns[:2])
        if expanded_terms:
            return f"{query} {' '.join(expanded_terms)}"
        return query

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        filters: Optional[Dict[str, Any]] = None,
        use_query_expansion: bool = True,
        use_reranker: bool = True,
    ) -> List[SearchResult]:
        """Perform hybrid retrieval with RRF and cross-encoder reranking."""
        # Enforce approved content filter by default
        effective_filters = dict(filters or {})
        if "approval_status" not in effective_filters:
            effective_filters["approval_status"] = "APPROVED"

        expanded_query = self.expand_query(query) if use_query_expansion else query

        # 1. Dense retrieval
        q_vec = self.embedder.embed_query(expanded_query)
        dense_results = self.vector_store.search(q_vec, top_k=top_k * 2, filters=effective_filters)

        # 2. BM25 lexical retrieval
        bm25_results = self.bm25.search(expanded_query, top_k=top_k * 2, filters=effective_filters)

        # 3. Reciprocal Rank Fusion (RRF)
        rrf_scores: Dict[str, float] = Counter()
        doc_map: Dict[str, SearchResult] = {}

        for rank, res in enumerate(dense_results):
            cid = res.chunk_id
            rrf_scores[cid] += 1.0 / (self.rrf_constant + (rank + 1))
            doc_map[cid] = res

        for rank, res in enumerate(bm25_results):
            cid = res.chunk_id
            rrf_scores[cid] += 1.0 / (self.rrf_constant + (rank + 1))
            if cid not in doc_map:
                doc_map[cid] = res
            else:
                doc_map[cid].bm25_score = res.bm25_score

        # Combine candidates
        fused_candidates: List[SearchResult] = []
        for cid, score in rrf_scores.most_common(top_k * 2):
            doc = doc_map[cid]
            doc.rrf_score = round(score, 6)
            fused_candidates.append(doc)

        if not fused_candidates:
            return []

        # 4. Cross-encoder Reranking
        if use_reranker and self.reranker:
            doc_texts = [d.content for d in fused_candidates]
            rerank_scores = self.reranker.rerank(query, doc_texts)
            for doc, r_score in zip(fused_candidates, rerank_scores):
                doc.rerank_score = r_score
            # Sort by reranker score
            fused_candidates.sort(key=lambda x: x.rerank_score, reverse=True)

        return fused_candidates[:top_k]

    def benchmark_direct_vs_translate(
        self,
        indic_query: str,
        english_translated_query: str,
        top_k: int = 5,
    ) -> Dict[str, Any]:
        """Benchmark direct multilingual retrieval vs translate-then-retrieve."""
        direct_res = self.retrieve(indic_query, top_k=top_k, use_query_expansion=True)
        translate_res = self.retrieve(english_translated_query, top_k=top_k, use_query_expansion=True)

        direct_ids = [d.chunk_id for d in direct_res]
        translate_ids = [d.chunk_id for d in translate_res]
        overlap = len(set(direct_ids).intersection(set(translate_ids)))

        return {
            "indic_query": indic_query,
            "translated_query": english_translated_query,
            "direct_top_chunks": direct_ids,
            "translate_top_chunks": translate_ids,
            "jaccard_overlap": round(overlap / max(1, len(set(direct_ids).union(set(translate_ids)))), 4),
            "direct_avg_rerank_score": round(sum(d.rerank_score for d in direct_res) / max(1, len(direct_res)), 4),
            "translate_avg_rerank_score": round(sum(d.rerank_score for d in translate_res) / max(1, len(translate_res)), 4),
        }
