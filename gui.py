import streamlit as st
from agent import app, get_text

st.set_page_config(page_title="Student Performance Advisor", page_icon="🎓")
st.title("Student Performance Advisor")
st.caption("Predicts your grade, shows what to study and in which order, and gives study tips.")

EXAMPLES = [
    "What should I learn before Probability?",
    "How can I avoid distractions while studying?",
    "Predict my final grade.",
]


def use_example(text):
    st.session_state.pending = text


with st.sidebar:
    st.subheader("Try asking")
    for example in EXAMPLES:
        st.button(example, on_click=use_example, args=(example,))
    st.divider()
    if st.button("New chat"):
        st.session_state.messages = []
        st.session_state.chat = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []   # history sent to the agent
    st.session_state.chat = []       # what we show: (role, text, steps)


def shorten(text, limit=2000):
    text = str(text)
    return text if len(text) <= limit else text[:limit] + " ..."


def describe_steps(new_messages, iterations):
    steps = []
    for m in new_messages:
        if getattr(m, "tool_calls", None):
            for call in m.tool_calls:
                steps.append(f"Called {call['name']} with {shorten(call['args'])}")
        elif type(m).__name__ == "ToolMessage":
            steps.append(f"Result from {m.name}: {shorten(m.content)}")
    steps.append(f"Iterations used: {iterations}")
    return steps


def show(role, text, steps):
    with st.chat_message(role):
        st.markdown(text)
        if steps:
            with st.expander("Agent steps"):
                for s in steps:
                    st.text(s)


for role, text, steps in st.session_state.chat:
    show(role, text, steps)

question = st.chat_input("Ask about your grade, what to study, or how to study")
if question is None:
    question = st.session_state.pop("pending", None)
if question:
    show("user", question, [])
    st.session_state.chat.append(("user", question, []))
    st.session_state.messages.append(("user", question))
    before = len(st.session_state.messages)

    with st.spinner("Thinking..."):
        try:
            result = app.invoke({"messages": st.session_state.messages, "iterations": 0})
            st.session_state.messages = result["messages"]
            answer = get_text(result["messages"][-1])
            steps = describe_steps(result["messages"][before:-1], result["iterations"])
        except Exception as e:
            st.session_state.messages.pop()
            answer, steps = f"Agent error: {e}", []

    show("assistant", answer, steps)
    st.session_state.chat.append(("assistant", answer, steps))