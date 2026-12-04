with open("docs/study_habits.txt", encoding="utf-8") as f:
    text = f.read()

chunks = [chunk.strip() for chunk in text.split("\n\n") if chunk.strip()]

print("number of chunks:", len(chunks))
for i, chunk in enumerate(chunks):
    print(i, "->", chunk[:60])