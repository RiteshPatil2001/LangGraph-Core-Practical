"""This is version 3 of chatbot. A new version with checkpointer system which gives answer to you general purpose query with UI with help of typing effect"""

from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from typing import TypedDict, Annotated
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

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

memory = InMemorySaver()

workflow = graph.compile(checkpointer=memory)