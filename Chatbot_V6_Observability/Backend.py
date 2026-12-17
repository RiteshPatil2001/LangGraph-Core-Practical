"""This is version 6 of chatbot. A new version tracing system using LangSmith, where you can see traces, logs, token, spenfing, failure of you workflow as well as can try with each and every step with each and every output."""

from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from typing import TypedDict, Annotated
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage
import sqlite3

load_dotenv()

model = ChatGroq(model="openai/gpt-oss-120b")

class ChatState(TypedDict):
    """State for Chatbot"""
    message: Annotated[list[BaseMessage], add_messages]

def generate_response(state: ChatState) -> dict:
    """Invoke the model using user query"""
    result = model.invoke(state['message'])
    return {"message":[result]}

graph = StateGraph(ChatState)

graph.add_node("generate_response", generate_response)

graph.add_edge(START, "generate_response")
graph.add_edge("generate_response", END)

conn = sqlite3.connect(database="../Databases/chatbot.db", check_same_thread=False)
memory = SqliteSaver(conn=conn)

workflow = graph.compile(checkpointer=memory)

def get_all_threads():
    all_threads = set()
    for thread in memory.list(None):
        all_threads.add(thread.config['configurable']['thread_id'])
    return list(all_threads)