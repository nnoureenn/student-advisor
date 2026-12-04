import chromadb

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_collection(name="study_docs")

results = collection.query(
    query_texts=["I'm nervous before my exam"],
    n_results=2,
)

for doc, dist in zip(results["documents"][0], results["distances"][0]):
    print(round(dist, 3), "->", doc[:80])