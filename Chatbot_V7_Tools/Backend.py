"""This is version 7 of chatbot. A new version with external tool access where LLM can fetch data fromm external data source and process operation on using it."""

from langgraph.graph import StateGraph, START
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from typing import TypedDict, Annotated
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage
import sqlite3
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode, tools_condition

import requests

load_dotenv()

model = ChatGroq(model="openai/gpt-oss-120b")

search_tool = DuckDuckGoSearchRun()

@tool
def calcultor(first_number: float, second_number: float, operation: str):
    """Perform arthmatic operations like add, substract, divide, multiply"""
    try:
        if operation == "add":
            result =  first_number+second_number
        elif operation == "sub":
            result = first_number-second_number
        elif operation == "mul":
            result = first_number*second_number
        elif operation == "div":
            if second_number==0:
                return {"error":"Divide by zero its not allowed"}
            else:
                result = first_number/second_number
        else:
            return {"error": f"Unsupported operation: {operation}"}
        return {"first_number": first_number, "second_number": second_number, "result": result}
    except Exception as e:
        return {"error":str(e)}

@tool
def get_stock_price(symbol: str):
    """Fetch realtime stock/share market data"""
    url = f'https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey=09UDCD3EOFW8G4EF'
    r = requests.get(url)
    return r.json()

tools = [get_stock_price, calcultor, search_tool]

tool_model = model.bind_tools(tools)

class ChatState(TypedDict):
    """State for Chatbot"""
    messages: Annotated[list[BaseMessage], add_messages]

def generate_response(state: ChatState) -> dict:
    """Invoke the model using user query"""
    result = tool_model.invoke(state['messages'])
    return {"messages":[result]}

tool_node = ToolNode(tools)

conn = sqlite3.connect(database="../Databases/chatbot.db", check_same_thread=False)
memory = SqliteSaver(conn=conn)

graph = StateGraph(ChatState)

graph.add_node("generate_response", generate_response)
graph.add_node("tools", tool_node)

graph.add_edge(START, "generate_response")
graph.add_conditional_edges("generate_response", tools_condition)
graph.add_edge("tools", "generate_response")

workflow = graph.compile(checkpointer=memory)

workflow.get_graph().draw_mermaid_png(output_file_path="Loop_in_tools.png")

def get_all_threads():
    all_threads = set()
    for thread in memory.list(None):
        all_threads.add(thread.config['configurable']['thread_id'])
    return list(all_threads)