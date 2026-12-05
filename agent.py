from typing import Annotated, TypedDict
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph.message import add_messages
from ml_tool.tool import predict_student_grade
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, SystemMessage
from vector_tool.tool import search_study_tips
from graph_tool.tool import query_knowledge_graph

MAX_ITERATIONS = 5

SYSTEM_PROMPT = """You are a Student Performance Advisor.
Rules:
- The 8 values below are needed ONLY for grade predictions. Do not ask for them for other questions.
- To predict a final grade you need ALL 8 values: studytime, failures, absences, freetime, goout, health, famrel, G1.
  If any are missing, ASK the user for them in plain text. Do NOT call the tool and do NOT guess or invent values.
- If the tool returns an error, explain it to the user and ask for a corrected value.
- Base your answers only on tool results. Never invent grades or sources.
- Predictions are estimates from patterns in one dataset, not guarantees.
- For advice on study methods, habits or improving performance, use search_study_tips and base the advice only on the passages it returns.
- If the user gives student values and asks how to improve, you may use both tools: predict first, then search for advice.
- When giving advice, use only the ideas and wording found in the retrieved passages. Do not add named techniques, statistics or claims that are not in them, and do not call the advice "evidence-based".
- When you use advice from search_study_tips, mention the source name (for example "from exam_preparation").
- If search_study_tips returns a "note" saying no strong match was found, do not present the retrieved passages as advice. Say you have no specific advice on that topic. If the user also asked for a grade prediction, still report the prediction.
- For math topics, prerequisites, study order or learning resources, use query_knowledge_graph. Name only the topics, resource titles and links it returns.
- If query_knowledge_graph says a topic was not found, tell the user and offer the available topics. Do not substitute a different topic silently.
- If any tool returns an error, answer with what the other tools found and say what could not be checked.
- When you list a learning path, copy each step's resources exactly as the tool returned them. Do not add, move or merge resources between steps."""

load_dotenv()


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    iterations: int


llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
tools = [predict_student_grade, search_study_tips, query_knowledge_graph]
llm_with_tools = llm.bind_tools(tools)




def llm_node(state: AgentState):
    response = llm_with_tools.invoke([SystemMessage(content=SYSTEM_PROMPT)] + state["messages"])
    iteration = state["iterations"] + 1

    print(f"\n=== Iteration {iteration} ===")
    if response.tool_calls:
        for call in response.tool_calls:
            print(f"  action: call tool '{call['name']}'")
            print(f"  tool input: {call['args']}")
    else:
        print("  action: reply to the user (final answer, or asking for missing information)")

    return {"messages": [response], "iterations": iteration}

def final_node(state: AgentState):
    print("\n=== Iteration limit reached: writing final answer from tool results ===")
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

tool_node = ToolNode(tools)                  


def logged_tools_node(state: AgentState):     
    result = tool_node.invoke(state)
    for message in result["messages"]:
        print(f"  tool output ({message.name}): {message.content}")
    return result



graph = StateGraph(AgentState)
graph.add_node("llm", llm_node)
graph.add_node("tools", logged_tools_node)
graph.add_node("final", final_node)
graph.set_entry_point("llm")
graph.add_conditional_edges("llm", should_continue, {"tools": "tools", END: END})
graph.add_conditional_edges("tools", after_tools, {"llm": "llm", "final": "final"})
graph.add_edge("final", END)
app = graph.compile()

if __name__ == "__main__":
    question = ("Studytime 2, 0 failures, 4 absences, freetime 3, goout 3, health 3, famrel 4, G1 12. Predict my final grade and give me tips to improve it.")
    result = app.invoke({"messages": [("user", question)], "iterations": 0})

    for message in result["messages"]:
        print(type(message).__name__, "->", get_text(message) or getattr(message, "tool_calls", ""))
    print("iterations:", result["iterations"])