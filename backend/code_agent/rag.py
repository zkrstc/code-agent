from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import ast
import re

try:
    import chromadb
except Exception:  # pragma: no cover - optional dependency behavior
    chromadb = None


@dataclass(frozen=True)
class CodeChunk:
    file_path: str
    start_line: int
    end_line: int
    symbol: str
    content: str


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-zA-Z_][a-zA-Z0-9_]+", text.lower()))


def _build_python_chunks(source: str, rel_path: str) -> list[CodeChunk]:
    chunks: list[CodeChunk] = []
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return chunks

    lines = source.splitlines()
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if not hasattr(node, "lineno") or not hasattr(node, "end_lineno"):
            continue

        start = int(node.lineno)
        end = int(node.end_lineno)
        snippet = "\n".join(lines[start - 1 : end])
        chunks.append(
            CodeChunk(
                file_path=rel_path,
                start_line=start,
                end_line=end,
                symbol=getattr(node, "name", "module"),
                content=snippet,
            )
        )
    return chunks


def _build_fallback_chunks(source: str, rel_path: str, window: int = 80, overlap: int = 20) -> list[CodeChunk]:
    chunks: list[CodeChunk] = []
    lines = source.splitlines()
    if not lines:
        return chunks

    step = max(window - overlap, 1)
    for start in range(0, len(lines), step):
        end = min(start + window, len(lines))
        snippet = "\n".join(lines[start:end])
        chunks.append(
            CodeChunk(
                file_path=rel_path,
                start_line=start + 1,
                end_line=end,
                symbol=f"block_{start + 1}_{end}",
                content=snippet,
            )
        )
        if end == len(lines):
            break
    return chunks


class CodeIndex:
    def __init__(self, workspace_root: Path, chroma_dir: Path) -> None:
        self.workspace_root = workspace_root
        self.chroma_dir = chroma_dir
        self._chunks: list[CodeChunk] = []
        self._collection = None

    @property
    def chunk_count(self) -> int:
        return len(self._chunks)

    def rebuild(self) -> int:
        self._chunks.clear()

        for path in self.workspace_root.rglob("*"):
            if not path.is_file():
                continue
            if ".git" in path.parts or ".code-agent" in path.parts or "node_modules" in path.parts:
                continue
            if path.suffix.lower() not in {".py", ".ts", ".tsx", ".js", ".jsx", ".vue", ".md"}:
                continue
            if path.stat().st_size > 512_000:
                continue

            rel_path = str(path.relative_to(self.workspace_root)).replace("\\", "/")
            source = path.read_text(encoding="utf-8", errors="ignore")

            if path.suffix.lower() == ".py":
                chunks = _build_python_chunks(source, rel_path)
            else:
                chunks = []

            if not chunks:
                chunks = _build_fallback_chunks(source, rel_path)

            self._chunks.extend(chunks)
            if len(self._chunks) % 50 == 0:
                print(f"Index progress: {len(self._chunks)} chunks processed...")

        print(f"Total chunks: {len(self._chunks)}. Building ChromaDB index...")
        self._rebuild_chroma_index()
        print("ChromaDB index ready.")
        return len(self._chunks)

    def _rebuild_chroma_index(self) -> None:
        self._collection = None
        if chromadb is None:
            return

        self.chroma_dir.mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(path=str(self.chroma_dir))
        collection_name = "code_chunks"

        try:
            client.delete_collection(collection_name)
        except Exception:
            pass

        collection = client.get_or_create_collection(collection_name)
        if not self._chunks:
            self._collection = collection
            return

        ids = [f"chunk_{index}" for index in range(len(self._chunks))]
        if not ids:
            print("No new chunks to add to ChromaDB.")
            self._collection = collection
            return

        print(f"Adding {len(ids)} chunks to ChromaDB...")
        try:
            collection.add(
            ids=ids,
            documents=[chunk.content for chunk in self._chunks],
            metadatas=[
                {
                    "file_path": chunk.file_path,
                    "start_line": chunk.start_line,
                    "end_line": chunk.end_line,
                    "symbol": chunk.symbol,
                }
                for chunk in self._chunks
            ],
            )
        except Exception as e:
            print(f"Warning: Failed to add chunks to ChromaDB: {e}")
        self._collection = collection

    def query(self, user_query: str, k: int = 8) -> list[CodeChunk]:
        expanded_queries = [
            user_query,
            f"{user_query} implementation",
            f"{user_query} tests",
        ]

        if self._collection is not None:
            return self._query_chroma(expanded_queries, k)
        return self._query_lexical(expanded_queries, k)

    def _query_chroma(self, queries: list[str], k: int) -> list[CodeChunk]:
        assert self._collection is not None
        unique: dict[tuple[str, int, int], CodeChunk] = {}

        for item in queries:
            result = self._collection.query(query_texts=[item], n_results=min(k, max(len(self._chunks), 1)))
            metadatas = result.get("metadatas", [[]])[0]
            documents = result.get("documents", [[]])[0]
            for metadata, document in zip(metadatas, documents):
                chunk = CodeChunk(
                    file_path=str(metadata.get("file_path", "")),
                    start_line=int(metadata.get("start_line", 1)),
                    end_line=int(metadata.get("end_line", 1)),
                    symbol=str(metadata.get("symbol", "unknown")),
                    content=str(document),
                )
                unique[(chunk.file_path, chunk.start_line, chunk.end_line)] = chunk

        return list(unique.values())[:k]

    def _query_lexical(self, queries: list[str], k: int) -> list[CodeChunk]:
        query_tokens = set()
        for query in queries:
            query_tokens.update(_tokenize(query))

        scored: list[tuple[int, CodeChunk]] = []
        for chunk in self._chunks:
            overlap = len(query_tokens.intersection(_tokenize(chunk.content)))
            if overlap > 0:
                scored.append((overlap, chunk))

        scored.sort(key=lambda item: item[0], reverse=True)
        return [chunk for _, chunk in scored[:k]]


def chunks_to_context(chunks: list[CodeChunk], max_chars: int = 5000) -> str:
    parts: list[str] = []
    size = 0

    for chunk in chunks:
        block = (
            f"FILE: {chunk.file_path}:{chunk.start_line}-{chunk.end_line}\n"
            f"SYMBOL: {chunk.symbol}\n"
            f"{chunk.content}\n"
        )
        if size + len(block) > max_chars:
            break
        parts.append(block)
        size += len(block)

    return "\n".join(parts)
