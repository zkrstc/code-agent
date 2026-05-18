import chromadb
from pathlib import Path
import time

def check_chroma():
    print("Checking ChromaDB...")
    try:
        start = time.time()
        print("Initializing PersistentClient...")
        client = chromadb.PersistentClient(path=".code-agent/chroma_test")
        print(f"Client initialized in {time.time() - start:.2f}s")
        
        start = time.time()
        print("Getting/Creating collection...")
        collection = client.get_or_create_collection("test_collection")
        print(f"Collection ready in {time.time() - start:.2f}s")
        
        print("Adding a test document...")
        collection.add(ids=["1"], documents=["test document"])
        print("Document added.")
        
        print("Querying test document...")
        res = collection.query(query_texts=["test"], n_results=1)
        print(f"Query result: {res['documents']}")
        print("ChromaDB check PASSED.")
    except Exception as e:
        print(f"ChromaDB check FAILED: {e}")

if __name__ == "__main__":
    check_chroma()
