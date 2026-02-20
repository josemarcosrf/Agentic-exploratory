"""In-memory vector store using FAISS with Ollama embeddings."""

import uuid
from typing import Any

import faiss
import numpy as np
import ollama
from pydantic import BaseModel, Field


class MemoryEntry(BaseModel):
    """A single entry in the memory store."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    embedding: list[float] | None = None


class MemoryStore:
    """In-memory vector store using FAISS with Ollama embeddings.

    Provides a simple interface for storing, searching, and retrieving
    knowledge entries using semantic similarity.
    """

    def __init__(
        self,
        ollama_model: str = "nomic-embed-text",
        embedding_dim: int = 768,
    ) -> None:
        """Initialize the memory store.

        Args:
            ollama_model: Ollama model to use for embeddings (default: nomic-embed-text)
            embedding_dim: Dimension of embeddings (768 for nomic-embed-text)
        """
        self.ollama_model = ollama_model
        self.embedding_dim = embedding_dim

        # Initialize FAISS index (using L2 distance)
        self.index = faiss.IndexFlatL2(embedding_dim)

        # Store entries by ID for retrieval
        self._entries: dict[str, MemoryEntry] = {}
        # Map FAISS index position to entry ID
        self._index_to_id: list[str] = []

    async def _get_embedding(self, text: str) -> list[float]:
        """Get embedding for a text using Ollama.

        Args:
            text: Text to embed

        Returns:
            Embedding vector as list of floats
        """
        response = ollama.embed(model=self.ollama_model, input=text)
        return response["embeddings"][0]

    async def add(
        self,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> str:
        """Add a new entry to the memory store.

        Args:
            content: Text content to store
            metadata: Optional metadata dict

        Returns:
            ID of the created entry
        """
        # Get embedding
        embedding = await self._get_embedding(content)

        # Create entry
        entry = MemoryEntry(
            content=content,
            metadata=metadata or {},
            embedding=embedding,
        )

        # Add to FAISS index
        embedding_np = np.array([embedding], dtype=np.float32)
        self.index.add(embedding_np)

        # Store entry
        self._entries[entry.id] = entry
        self._index_to_id.append(entry.id)

        return entry.id

    async def search(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[MemoryEntry]:
        """Search for similar entries.

        Args:
            query: Search query text
            top_k: Number of results to return

        Returns:
            List of matching MemoryEntry objects (most similar first)
        """
        if self.index.ntotal == 0:
            return []

        # Get query embedding
        query_embedding = await self._get_embedding(query)
        query_np = np.array([query_embedding], dtype=np.float32)

        # Search FAISS index
        k = min(top_k, self.index.ntotal)
        distances, indices = self.index.search(query_np, k)

        # Retrieve entries
        results = []
        for idx in indices[0]:
            if idx >= 0 and idx < len(self._index_to_id):
                entry_id = self._index_to_id[idx]
                if entry_id in self._entries:
                    results.append(self._entries[entry_id])

        return results

    async def get(self, entry_id: str) -> MemoryEntry | None:
        """Get an entry by ID.

        Args:
            entry_id: ID of the entry to retrieve

        Returns:
            MemoryEntry if found, None otherwise
        """
        return self._entries.get(entry_id)

    async def delete(self, entry_id: str) -> bool:
        """Delete an entry by ID.

        Note: Due to FAISS limitations, this only removes from the entries dict.
        The embedding remains in the index but won't be returned in searches.

        Args:
            entry_id: ID of the entry to delete

        Returns:
            True if entry was deleted, False if not found
        """
        if entry_id in self._entries:
            del self._entries[entry_id]
            return True
        return False

    async def list_all(self) -> list[MemoryEntry]:
        """List all entries in the memory store.

        Returns:
            List of all MemoryEntry objects
        """
        return list(self._entries.values())

    def __len__(self) -> int:
        """Return number of entries in the store."""
        return len(self._entries)
