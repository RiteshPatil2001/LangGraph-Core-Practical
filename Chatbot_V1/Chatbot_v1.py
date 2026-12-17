"""This is version 1 of chatbot. A very basic version with simple checkpointer system which gives answer to you general purpose query."""

from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from typing import TypedDict, Annotated
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, BaseMessage

load_dotenv()

model = ChatGroq(model="openai/gpt-oss-120b")

class ChatState(TypedDict):
    message: Annotated[list[BaseMessage], add_messages]

def generate_response(state: ChatState) -> dict:
    result = model.invoke(state['message'])
    return {"message":[result]}

graph = StateGraph(ChatState)

graph.add_node("generate_response", generate_response)

graph.add_edge(START, "generate_response")
graph.add_edge("generate_response", END)

memory = InMemorySaver()

workflow = graph.compile(checkpointer=memory)

workflow.get_graph().draw_mermaid_png(output_file_path="Chatbot_v1.png")

config = {"configurable": {"thread_id":1}}

while(True):
    question = input("You: ")
    if question in ['stop','exit','bye']:
        break
    else:
        response = workflow.invoke({"message": [HumanMessage(content=question)]}, config=config)
        print("AI: ", response['message'][-1].content)