import chromadb
from langchain_core.tools import tool

MAX_DISTANCE = 1.0                     


@tool
def search_study_tips(query: str) -> dict:
    """Search the study-guide documents for advice on study methods, habits and learning strategies.

    - Use this when the user asks HOW to study, improve focus, prepare for exams, remember
      things, or manage time. Do NOT use it to predict a grade (use predict_student_grade for that).
    - Search for ONE specific topic per call (for example "exam anxiety" or "avoiding distractions"), not a broad request like "how to improve grades".
    - Input: query, a natural-language question or topic, for example "how to avoid distractions".
    - Returns the most relevant passages with their source and a distance score (smaller means more relevant).
    - Write the query about the study method or the situation (for example "how to practice solving problems"), not about the school subject. Do not put subject names like Trigonometry in the query.
    """
    if not query or not query.strip():
        return {"error": "query must not be empty"}
    try:
        client = chromadb.PersistentClient(path="chroma_db")
        collection = client.get_collection(name="study_docs")
        results = collection.query(query_texts=[query], n_results=2)
        items = [
            {"text": doc, "source": meta["source"], "distance": round(dist, 3)}
            for doc, meta, dist in zip(
                results["documents"][0], results["metadatas"][0], results["distances"][0]
            )
        ]
        strong = [item for item in items if item["distance"] <= MAX_DISTANCE]   
        if not strong:                                                           
            return {"results": [], "note": "No strong match found in the study guides. Tell the user you have no specific advice on this topic."}   
        return {"results": strong}                                               
    except Exception as e:
        return {"error": f"Search failed: {e}"}