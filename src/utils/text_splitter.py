import re
from typing import Callable


class TextSplitter:
    """Split text into chunks for embedding."""

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        length_function: Callable[[str], int] = len,
        separators: list[str] | None = None,
    ):
        """
        Initialize the text splitter.

        Args:
            chunk_size: Maximum size of each chunk
            chunk_overlap: Number of characters to overlap between chunks
            length_function: Function to measure text length
            separators: List of separators to use for splitting (in order of preference)
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.length_function = length_function
        self.separators = separators or ["\n\n", "\n", ". ", " ", ""]

    def split_text(self, text: str) -> list[str]:
        """
        Split text into chunks.

        Args:
            text: Text to split

        Returns:
            List of text chunks
        """
        if not text:
            return []

        # Clean up the text
        text = self._clean_text(text)

        # If text is small enough, return as is
        if self.length_function(text) <= self.chunk_size:
            return [text]

        # Split using separators
        chunks = self._split_recursive(text, self.separators)

        # Merge small chunks
        chunks = self._merge_chunks(chunks)

        return chunks

    def _clean_text(self, text: str) -> str:
        """Clean up text for processing."""
        # Replace multiple newlines with double newline
        text = re.sub(r"\n{3,}", "\n\n", text)
        # Replace multiple spaces with single space
        text = re.sub(r" {2,}", " ", text)
        # Strip whitespace
        text = text.strip()
        return text

    def _split_recursive(self, text: str, separators: list[str]) -> list[str]:
        """Recursively split text using separators."""
        if not separators:
            return [text]

        separator = separators[0]
        remaining_separators = separators[1:]

        if separator == "":
            # Character-level split
            return [
                text[i : i + self.chunk_size]
                for i in range(0, len(text), self.chunk_size - self.chunk_overlap)
            ]

        splits = text.split(separator)

        chunks = []
        current_chunk = ""

        for split in splits:
            # Add separator back (except for first split)
            if current_chunk:
                test_chunk = current_chunk + separator + split
            else:
                test_chunk = split

            if self.length_function(test_chunk) <= self.chunk_size:
                current_chunk = test_chunk
            else:
                # Current chunk is full
                if current_chunk:
                    chunks.append(current_chunk)

                # Check if split itself is too large
                if self.length_function(split) > self.chunk_size:
                    # Recursively split with remaining separators
                    sub_chunks = self._split_recursive(split, remaining_separators)
                    chunks.extend(sub_chunks)
                    current_chunk = ""
                else:
                    current_chunk = split

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def _merge_chunks(self, chunks: list[str]) -> list[str]:
        """Merge small chunks together."""
        if not chunks:
            return []

        merged = []
        current = chunks[0]

        for chunk in chunks[1:]:
            test = current + "\n" + chunk
            if self.length_function(test) <= self.chunk_size:
                current = test
            else:
                merged.append(current)
                # Add overlap from previous chunk
                if self.chunk_overlap > 0 and self.length_function(current) > self.chunk_overlap:
                    overlap_text = current[-self.chunk_overlap :]
                    # Find a good break point
                    space_idx = overlap_text.find(" ")
                    if space_idx > 0:
                        overlap_text = overlap_text[space_idx + 1 :]
                    chunk = overlap_text + " " + chunk
                current = chunk

        if current:
            merged.append(current)

        return merged

    def split_documents(
        self, documents: list[dict], text_key: str = "content"
    ) -> list[dict]:
        """
        Split a list of documents.

        Args:
            documents: List of document dicts
            text_key: Key containing the text to split

        Returns:
            List of chunk dicts with original metadata
        """
        result = []

        for doc in documents:
            text = doc.get(text_key, "")
            chunks = self.split_text(text)

            for i, chunk in enumerate(chunks):
                chunk_doc = {
                    **doc,
                    text_key: chunk,
                    "chunk_index": i,
                    "chunk_count": len(chunks),
                }
                result.append(chunk_doc)

        return result
