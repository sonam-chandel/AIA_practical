from typing import TypedDict
from langgraph.graph import StateGraph
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from supabase import create_client, Client
from datetime import datetime

# -----------------------
# Supabase Setup
# -----------------------

SUPABASE_URL = "https://ipjjuyjjbmtcixcpvevs.supabase.co"
SUPABASE_KEY = "sb_publishable_hYC61hOVUM5reBrjYMi0Ow_ZR9z3dqt"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# -----------------------
# FREE AI model
# -----------------------

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key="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"
)

# -----------------------
# State Schema
# -----------------------

class StudentState(TypedDict, total=False):
    question: str
    answer: str

# -----------------------
# Node 1
# -----------------------

def get_question(state):
    question = input("Ask your question: ")
    return {"question": question}

# -----------------------
# Node 2
# -----------------------

def ask_ai(state):
    response = llm.invoke([HumanMessage(content=state["question"])])
    return {"answer": response.content}

# -----------------------
# Node 3
# -----------------------

def show_answer(state):
    print("\n📘 AI Teacher Says:\n")
    print(state["answer"])

    # Save to Supabase
    supabase.table("student_ai_logs").insert({
        "question": state["question"],
        "answer": state["answer"]
    }).execute()

    print("\n✅ Saved to Supabase!")
    return {}

# -----------------------
# LangGraph Setup
# -----------------------

builder = StateGraph(StudentState)

builder.add_node("input", get_question)
builder.add_node("chatgpt", ask_ai)
builder.add_node("output", show_answer)

builder.add_edge("input", "chatgpt")
builder.add_edge("chatgpt", "output")

builder.set_entry_point("input")

graph = builder.compile()

while True:
    graph.invoke({})