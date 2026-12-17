from langgraph.graph import StateGraph, START
from typing import TypedDict, Annotated
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langgraph.types import interrupt, Command
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.graph.message import add_messages
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode, tools_condition
import requests
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()

model = ChatGroq(model="openai/gpt-oss-120b")

class ChatState(TypedDict):
    """State for Chatbot"""
    messages: Annotated[list[BaseMessage], add_messages]

@tool
def get_stock_price(symbol: str):
    """Fetch realtime stock/share market data"""
    url = f'https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey=09UDCD3EOFW8G4EF'
    r = requests.get(url)
    return r.json()

@tool
def purchase_stock(symbol: str, quantity: int) -> dict:
    """
    Simulate purchasing a given quantity of a stock symbol.

    HUMAN-IN-THE-LOOP:
    Before confirming the purchase, this tool will interrupt
    and wait for a human decision ("yes" / anything else).
    """
    # This pauses the graph and returns control to the caller
    decision = interrupt(f"Approve buying {quantity} shares of {symbol}? (yes/no)")

    if isinstance(decision, str) and decision.lower() == "yes":
        return {
            "status": "success",
            "message": f"Purchase order placed for {quantity} shares of {symbol}.",
            "symbol": symbol,
            "quantity": quantity,
        }
    else:
        return {
            "status": "cancelled",
            "message": f"Purchase of {quantity} shares of {symbol} was declined by human.",
            "symbol": symbol,
            "quantity": quantity,
        }

tools = [get_stock_price, purchase_stock]
model_with_tool = model.bind_tools(tools)

def generate_response(state: ChatState) -> dict:
    """Invoke the model using user query"""
    res = model_with_tool.invoke(state['messages'])
    return {"messages":[res]}

tool_node = ToolNode(tools)
memory = MemorySaver()

graph = StateGraph(ChatState)

graph.add_node("generate_response", generate_response)
graph.add_node("tools", tool_node)

graph.add_edge(START, "generate_response")
graph.add_conditional_edges("generate_response", tools_condition)
graph.add_edge("tools", "generate_response")

workflow = graph.compile(checkpointer=memory)

workflow.get_graph().draw_mermaid_png(output_file_path="HITL.png")

if __name__ == "__main__":
    thread_id = "default_thread"

    while True:
        user_input = input("You: ")
        if user_input.lower().strip() in {"exit", "quit"}:
            print("Goodbye")
            break

        state = {"messages": [HumanMessage(content=user_input)]}

        result = workflow.invoke(
            state, 
            config={"configurable": {"thread_id": thread_id}}
        )

        interrupts = result.get("__interrupt__", [])

        if interrupts:
            prompt_to_human = interrupts[0].value
            print(f"HITL: {prompt_to_human}")
            decision = input("Your decision: ").strip().lower()

            result = workflow.invoke(
                Command(resume=decision),
                config={"configurable": {"thread_id": thread_id}}
            ) 

        messages  = result["messages"]
        last_msg = messages[-1]
        print(f"Bot: {last_msg.content}\n")