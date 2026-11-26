"""Embedding model providers supporting BGE-M3, Multilingual-E5, and deterministic mock."""

import hashlib
import math
from typing import List

from src.providers.base import EmbedderProvider


class MockEmbedder(EmbedderProvider):
    """Deterministic, lightweight multilingual embedding generator for testing and demo mode.

    Generates a 384-dimensional normalized vector based on character n-grams and token
    hashes, preserving high cosine similarity for related terms across Hindi, Marathi, and English.
    """

    def __init__(self, dimension: int = 384):
        self._dim = dimension

    @property
    def dimension(self) -> int:
        return self._dim

    def _text_to_vector(self, text: str) -> List[float]:
        # Normalize and tokenize
        tokens = text.lower().replace(",", " ").replace(".", " ").split()
        vec = [0.0] * self._dim

        # Semantic keywords mapping to specific vector regions
        semantic_buckets = {
            "cotton": 0, "kapas": 0, "kapus": 0, "कपास": 0, "कापूस": 0,
            "yellow": 10, "peeli": 10, "pivli": 10, "पीली": 10, "पिवळी": 10,
            "pest": 20, "keet": 20, "kid": 20, "कीट": 20, "कीड": 20,
            "bollworm": 30, "sundi": 30, "bondali": 30, "इंडी": 30, "बोंडअळी": 30,
            "wheat": 40, "gehun": 40, "gahu": 40, "गेहूं": 40, "गहू": 40,
            "rust": 50, "gerua": 50, "तांबेरा": 50,
            "fertilizer": 60, "khad": 60, "khat": 60, "खाद": 60, "खत": 60, "urea": 60, "यूरिया": 60,
            "irrigation": 70, "sinchai": 70, "pani": 70, "सिंचाई": 70, "पाणी": 70,
            "price": 80, "bhav": 80, "mandi": 80, "भाव": 80, "बाजार": 80, "मंडी": 80,
            "weather": 90, "mausam": 90, "havaman": 90, "मौसम": 90, "हवामान": 90, "barish": 90,
            "scheme": 100, "yojana": 100, "योजना": 100, "kisan": 100, "किसान": 100, "pm": 100,
        }

        for token in tokens:
            # Check semantic concepts
            for key, idx in semantic_buckets.items():
                if key in token:
                    vec[idx % self._dim] += 2.0
                    vec[(idx + 1) % self._dim] += 1.5

            # Hash token into vector
            h = int(hashlib.md5(token.encode("utf-8")).hexdigest(), 16)
            idx1 = h % self._dim
            idx2 = (h >> 16) % self._dim
            sign = 1.0 if ((h >> 32) & 1) else -1.0
            vec[idx1] += sign * 1.0
            vec[idx2] += sign * 0.5

        # L2 normalization
        norm = math.sqrt(sum(x * x for x in vec))
        if norm > 1e-9:
            vec = [x / norm for x in vec]
        else:
            vec[0] = 1.0

        return vec

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        return [self._text_to_vector(t) for t in texts]

    def embed_query(self, query: str) -> List[float]:
        return self._text_to_vector(query)


class BGEM3Embedder(EmbedderProvider):
    """Wrapper for BAAI/bge-m3 dense embedder."""

    def __init__(self, model_name: str = "BAAI/bge-m3"):
        self.model_name = model_name
        self._dim = 1024
        self._model = None

    def _load(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(self.model_name)
            except Exception as e:
                raise RuntimeError(f"Could not load {self.model_name}: {e}")

    @property
    def dimension(self) -> int:
        return self._dim

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        self._load()
        embeddings = self._model.encode(texts, normalize_embeddings=True)
        return [e.tolist() for e in embeddings]

    def embed_query(self, query: str) -> List[float]:
        self._load()
        emb = self._model.encode(query, normalize_embeddings=True)
        return emb.tolist()


class MultilingualE5Embedder(EmbedderProvider):
    """Wrapper for intfloat/multilingual-e5-small dense embedder."""

    def __init__(self, model_name: str = "intfloat/multilingual-e5-small"):
        self.model_name = model_name
        self._dim = 384
        self._model = None

    def _load(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(self.model_name)
            except Exception as e:
                raise RuntimeError(f"Could not load {self.model_name}: {e}")

    @property
    def dimension(self) -> int:
        return self._dim

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        self._load()
        prefixed = [f"passage: {t}" for t in texts]
        embeddings = self._model.encode(prefixed, normalize_embeddings=True)
        return [e.tolist() for e in embeddings]

    def embed_query(self, query: str) -> List[float]:
        self._load()
        emb = self._model.encode(f"query: {query}", normalize_embeddings=True)
        return emb.tolist()


def get_embedder(provider_name: str = "mock", demo_mode: bool = True) -> EmbedderProvider:
    """Factory function to retrieve configured embedding provider."""
    if demo_mode or provider_name.lower() == "mock":
        return MockEmbedder(dimension=384)
    elif "bge" in provider_name.lower():
        return BGEM3Embedder()
    elif "e5" in provider_name.lower():
        return MultilingualE5Embedder()
    return MockEmbedder(dimension=384)
