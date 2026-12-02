"""Small, explicit strategy extension example; this is not semantic search."""

from __future__ import annotations

from agentic_lab.core import Document, Retrieval


class FirstWordStrategy:
    id = "first-word-example"
    version = "1.0"
    capabilities = ["deterministic", "demonstration-only"]

    def __init__(self, documents: list[Document], config: dict[str, object]):
        self.documents = documents
        self.config = {"algorithm": "first query token exact word match", **config}

    def retrieve(self, query: str, top_k: int) -> list[Retrieval]:
        words = query.casefold().split()
        if not words:
            return []
        token = words[0].strip(".,?!:;")
        matches = [doc for doc in self.documents if token in {word.strip(".,?!:;") for word in doc.text.casefold().split()}]
        return [Retrieval(doc.id) for doc in matches[:top_k]]


def create(documents: list[Document], config: dict[str, object]) -> FirstWordStrategy:
    return FirstWordStrategy(documents, config)
