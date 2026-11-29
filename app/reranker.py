
"""Cross-encoder document reranking."""

import importlib

import numpy as np


class CrossEncoderReranker:
    """Score query-document pairs using a pretrained cross-encoder."""

    def __init__(
        self,
        model_name="cross-encoder/ms-marco-MiniLM-L-6-v2",
        batch_size=32,
    ):
        self.model_name = model_name
        self.batch_size = batch_size
        self._model = None

    def _load_model(self):
        if self._model is None:
            try:
                CrossEncoder = importlib.import_module(
                    "sentence_transformers"
                ).CrossEncoder
                self._model = CrossEncoder(self.model_name)
            except ImportError as exc:
                raise RuntimeError(
                    "Cross-encoder dependencies are missing. "
                    "Run: pip install -r requirements-embeddings.txt"
                ) from exc

        return self._model

    def score(self, question: str, documents: list[str]) -> list[float]:
        """Return one relevance score for each document."""

        if not documents:
            return []

        model = self._load_model()

        pairs = [
            (question, document)
            for document in documents
        ]

        scores = model.predict(
            pairs,
            batch_size=self.batch_size,
            show_progress_bar=False,
        )

        scores = np.asarray(scores).reshape(-1)

        if len(scores) != len(documents):
            raise ValueError(
                "Cross-encoder returned an unexpected number of scores."
            )

        return [float(score) for score in scores]
