
import re
from collections import Counter

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def tokens(text):
    return re.findall(r"[a-z0-9]+", str(text).lower())


class HybridRetriever:

    def __init__(self, keyword_weight=0.55, semantic_weight=0.45):
        if keyword_weight < 0 or semantic_weight < 0:
            raise ValueError("Retrieval weights cannot be negative.")

        if keyword_weight + semantic_weight == 0:
            raise ValueError("At least one retrieval weight must be positive.")

        total = keyword_weight + semantic_weight
        self.keyword_weight = keyword_weight / total
        self.semantic_weight = semantic_weight / total

        self.docs = []
        self.vectorizer = None
        self.matrix = None

    def add(self, text, metadata=None):
        text = str(text).strip()

        if text:
            self.docs.append({
                "text": text,
                "metadata": metadata or {}
            })

            # New documents require rebuilding the index.
            self.matrix = None

    def build(self):
        self.vectorizer = None
        self.matrix = None

        if not self.docs:
            return

        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            sublinear_tf=True
        )

        try:
            self.matrix = self.vectorizer.fit_transform(
                [doc["text"] for doc in self.docs]
            )
        except ValueError:
            self.matrix = None

    def search(self, query, top_k=5, filters=None):

        if not self.docs:
            return []

        if not str(query).strip():
            return []

        if top_k <= 0:
            return []

        query = str(query)
        query_tokens = set(tokens(query))

        if not query_tokens:
            return []

        if self.matrix is None:
            self.build()

        similarities = [0.0] * len(self.docs)

        if self.matrix is not None:
            try:
                query_vector = self.vectorizer.transform([query])

                similarities = cosine_similarity(
                    query_vector,
                    self.matrix
                )[0].tolist()

            except Exception:
                similarities = [0.0] * len(self.docs)

        scored = []

        for index, document in enumerate(self.docs):

            metadata = document["metadata"]

            # Apply exact, case-insensitive metadata filters.
            if filters:
                matches = all(
                    str(metadata.get(key, "")).strip().lower()
                    == str(value).strip().lower()
                    for key, value in filters.items()
                )

                if not matches:
                    continue

            document_tokens = Counter(tokens(document["text"]))

            keyword_score = (
                sum(document_tokens[token] for token in query_tokens)
                / max(len(query_tokens), 1)
            )

            semantic_score = similarities[index]

            final_score = (
                self.keyword_weight * keyword_score
                + self.semantic_weight * semantic_score
            )

            if final_score > 0:

                scored.append({
                    "score": round(final_score, 4),
                    "keyword_score": round(keyword_score, 4),
                    "semantic_score": round(semantic_score, 4),
                    "text": document["text"],
                    "metadata": metadata
                })

        return sorted(
            scored,
            key=lambda item: item["score"],
            reverse=True
        )[:top_k]
