import glob
import os
import chromadb

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(name="study_docs")

ids, chunks, sources = [], [], []
for path in sorted(glob.glob("docs/*.txt")):
    name = os.path.splitext(os.path.basename(path))[0]
    with open(path, encoding="utf-8") as f:
        text = f.read()
    file_chunks = [c.strip() for c in text.split("\n\n") if c.strip()]
    for i, chunk in enumerate(file_chunks):
        ids.append(f"{name}_{i}")
        chunks.append(chunk)
        sources.append(name)

collection.upsert(documents=chunks, ids=ids, metadatas=[{"source": s} for s in sources])
print("chunks stored:", collection.count())