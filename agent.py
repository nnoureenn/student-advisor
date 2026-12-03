from typing import Annotated, TypedDict
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph.message import add_messages
from ml_tool.tool import predict_student_grade
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, SystemMessage

MAX_ITERATIONS = 5

SYSTEM_PROMPT = """You are a Student Performance Advisor.
Rules:
- To predict a final grade you need ALL 8 values: studytime, failures, absences, freetime, goout, health, famrel, G1.
  If any are missing, ASK the user for them in plain text. Do NOT call the tool and do NOT guess or invent values.
- If the tool returns an error, explain it to the user and ask for a corrected value.
- Base your answers only on tool results. Never invent grades or sources.
- Predictions are estimates from patterns in one dataset, not guarantees."""

load_dotenv()


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    iterations: int


llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
tools = [predict_student_grade]
llm_with_tools = llm.bind_tools(tools)




def llm_node(state: AgentState):
    response = llm_with_tools.invoke([SystemMessage(content=SYSTEM_PROMPT)] + state["messages"])
    return {"messages": [response], "iterations": state["iterations"] + 1}

def final_node(state: AgentState):
    instruction = HumanMessage(content=(
        "You have run out of steps. Using ONLY the tool results above, write a final answer "
        "that says what you found and what is still unresolved. Do not invent values."
    ))
    response = llm.invoke([SystemMessage(content=SYSTEM_PROMPT)] + state["messages"] + [instruction])
    return {"messages": [response]}

def get_text(message):
    content = message.content
    if isinstance(content, str):
        return content
    return "".join(block.get("text", "") for block in content if isinstance(block, dict))


def should_continue(state: AgentState):
    last_message = state["messages"][-1]
    return "tools" if last_message.tool_calls else END


def after_tools(state: AgentState):
    return "final" if state["iterations"] >= MAX_ITERATIONS else "llm"


graph = StateGraph(AgentState)
graph.add_node("llm", llm_node)
graph.add_node("tools", ToolNode(tools))
graph.add_node("final", final_node)
graph.set_entry_point("llm")
graph.add_conditional_edges("llm", should_continue, {"tools": "tools", END: END})
graph.add_conditional_edges("tools", after_tools, {"llm": "llm", "final": "final"})
graph.add_edge("final", END)
app = graph.compile()

if __name__ == "__main__":
    question = ("Studytime 2, 0 failures, 4 absences, freetime 3, goout 3, health 3, famrel 4, "
                "and G1 is 25. Predict my final grade.")
    result = app.invoke({"messages": [("user", question)], "iterations": 0})

    for message in result["messages"]:
        print(type(message).__name__, "->", get_text(message) or getattr(message, "tool_calls", ""))
    print("iterations:", result["iterations"])