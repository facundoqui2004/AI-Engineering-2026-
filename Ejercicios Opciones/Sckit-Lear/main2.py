import hashlib
import chromadb
from chromadb.utils import embedding_functions
from typing import List, Dict, Any, Optional


class VectorMemoryManager:
    def __init__(self, persist_path: str = "./chroma_db", collection_name: str = "documentos"):
        self.client = chromadb.PersistentClient(path=persist_path)
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=embedding_functions.DefaultEmbeddingFunction(),
        )

    @staticmethod
    def generate_id(document: str) -> str:
        """Genera un ID determinista (SHA-256) a partir del contenido del documento."""
        return hashlib.sha256(document.strip().encode("utf-8")).hexdigest()

    def upsert_documents(
        self,
        documents: List[str],
        ids: Optional[List[str]] = None,
        metadatas: Optional[List[Dict[str, Any]]] = None,
    ) -> List[str]:
        """Inserta o actualiza documentos. Si no se pasan IDs, genera hashes deterministas."""
        doc_ids = ids if ids is not None else [self.generate_id(doc) for doc in documents]
        try:
            self.collection.upsert(
                ids=doc_ids,
                documents=documents,
                metadatas=metadatas,
            )
            return doc_ids
        except Exception as e:
            print(f"Error en upsert_documents: {e}")
            raise

    def semantic_search(
        self,
        query_text: str,
        n_results: int = 3,
        where: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Realiza una búsqueda por similitud con filtro opcional por metadatos."""
        query_kwargs: Dict[str, Any] = {
            "query_texts": [query_text],
            "n_results": n_results,
        }
        if where:
            query_kwargs["where"] = where

        try:
            results = self.collection.query(**query_kwargs)
            docs = results.get("documents", [[]])[0]
            metas = results.get("metadatas", [[]])[0]
            dists = results.get("distances", [[]])[0]

            return [
                {"document": doc, "metadata": meta, "distance": dist}
                for doc, meta, dist in zip(docs, metas, dists)
            ]
        except Exception as e:
            print(f"Error en semantic_search: {e}")
            return []

    def delete_by_id(self, ids: List[str]) -> None:
        """Elimina documentos por su lista de IDs."""
        try:
            self.collection.delete(ids=ids)
        except Exception as e:
            print(f"Error en delete_by_id: {e}")
            raise


if __name__ == "__main__":
    manager = VectorMemoryManager("./chroma_db", "test_collection")

    docs = [
        "La memoria vectorial en agentes de IA permite recuperar contexto relevante.",
        "ChromaDB guarda embeddings en disco usando PersistentClient.",
        "PostgreSQL es una base de datos relacional muy usada en producción.",
    ]
    metas = [
        {"source": "tech_blog", "topic": "ia"},
        {"source": "docs", "topic": "ia"},
        {"source": "tech_blog", "topic": "db"},
    ]

    # Insertar generando IDs deterministas automáticamente
    generated_ids = manager.upsert_documents(documents=docs, metadatas=metas)
    print("IDs generados:", generated_ids)

    # 1. Prueba pedida en la devolución
    print("\n--- Filtro simple (source = tech_blog) ---")
    print(manager.semantic_search("memoria de IA", n_results=2, where={"source": "tech_blog"}))

    # 2. Filtro combinado ($and)
    print("\n--- Filtro combinado (source = tech_blog AND topic = ia) ---")
    print(
        manager.semantic_search(
            "memoria de IA",
            n_results=2,
            where={"$and": [{"source": "tech_blog"}, {"topic": "ia"}]},
        )
    )

    # 3. Borrado por ID
    manager.delete_by_id([generated_ids[-1]])
    print("\nDocumentos restantes:", manager.collection.count())