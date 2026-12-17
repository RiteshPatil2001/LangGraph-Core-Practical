"""This is version 4 of chatbot. A new version with checkpointer system and manager multiple chat feature which gives answer to you general purpose query with UI"""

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
    title: str

def generate_response(state: ChatState) -> dict:
    """Invoke the model using user query"""
    result = model.invoke(state['message'])
    return {"message":[result]}

def generate_title(state: ChatState) -> dict:
    """Generate title of chat to display on UI"""
    current_title = state.get('title', '')
    if not current_title or current_title == 'New Chat':
        messages = state.get('message', [])
        prompt = f"Summarize this user chat into a concise, 4 to 7-word title. Do not use quotes, punctuation, or filler words.\nchat: {messages}"
        new_title = model.invoke(prompt).content.strip()
        return {'title': new_title}
    return {'title': current_title}

graph = StateGraph(ChatState)

graph.add_node("generate_response", generate_response)
graph.add_node("generate_title", generate_title)

graph.add_edge(START, "generate_response")
graph.add_edge("generate_response", "generate_title")
graph.add_edge("generate_title", END)

memory = InMemorySaver()

workflow = graph.compile(checkpointer=memory)