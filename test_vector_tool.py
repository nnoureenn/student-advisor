from vector_tool.tool import search_study_tips

print(search_study_tips.invoke({"query": "how can I focus better?"}))
print(search_study_tips.invoke({"query": "   "}))