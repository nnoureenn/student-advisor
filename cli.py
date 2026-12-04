from agent import app, get_text

print("Student Performance Advisor (type 'quit' to exit)")
messages = []

while True:
    user_input = input("\nYou: ").strip()
    if not user_input:
        continue
    if user_input.lower() in ("quit", "exit"):
        break

    messages.append(("user", user_input))
    try:
        result = app.invoke({"messages": messages, "iterations": 0})
    except Exception as e:
        print(f"\nAgent error: {e}")
        messages.pop()
        continue

    messages = result["messages"]
    print(f"\nAdvisor: {get_text(messages[-1])}")