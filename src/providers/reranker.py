"""Cross-encoder reranker providers supporting cross-encoders and deterministic mock."""

from typing import List

from src.providers.base import RerankerProvider


class MockReranker(RerankerProvider):
    """Deterministic reranker based on token intersection and semantic keyword scoring."""

    def rerank(self, query: str, documents: List[str]) -> List[float]:
        query_terms = set(query.lower().replace(",", " ").replace(".", " ").split())
        scores = []

        for doc in documents:
            doc_lower = doc.lower()
            doc_terms = set(doc_lower.replace(",", " ").replace(".", " ").split())

            # Token overlap score
            overlap = len(query_terms.intersection(doc_terms))
            overlap_score = min(1.0, overlap / max(1, len(query_terms)))

            # Key domain phrase boosting
            boost = 0.0
            for term in query_terms:
                if len(term) > 3 and term in doc_lower:
                    boost += 0.15

            final_score = min(0.98, max(0.1, 0.4 * overlap_score + boost + 0.2))
            scores.append(round(final_score, 4))

        return scores


class CrossEncoderReranker(RerankerProvider):
    """Wrapper for HuggingFace cross-encoder models."""

    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.model_name = model_name
        self._model = None

    def _load(self):
        if self._model is None:
            try:
                from sentence_transformers import CrossEncoder
                self._model = CrossEncoder(self.model_name)
            except Exception as e:
                raise RuntimeError(f"Could not load cross-encoder {self.model_name}: {e}")

    def rerank(self, query: str, documents: List[str]) -> List[float]:
        self._load()
        pairs = [[query, doc] for doc in documents]
        scores = self._model.predict(pairs)
        # Normalize with sigmoid if needed
        return [float(s) for s in scores]


def get_reranker(provider_name: str = "mock", demo_mode: bool = True) -> RerankerProvider:
    """Factory function for reranker provider."""
    if demo_mode or provider_name.lower() == "mock":
        return MockReranker()
    elif "cross" in provider_name.lower():
        return CrossEncoderReranker()
    return MockReranker()
