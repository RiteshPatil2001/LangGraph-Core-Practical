from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from typing import TypedDict

load_dotenv()

model = ChatGroq(model="openai/gpt-oss-120b")

class SubgraphState(TypedDict):
    eng_statement: str
    mar_statement: str

def translate(state: SubgraphState) -> dict:
    prompt = f"You are a English to Marathi translator agent,\n translate the below given statement into marathi,\n Don't change meaning, sentence or the content\n\n statement = {state['eng_statement']}"
    translation = model.invoke(prompt).content
    return {"mar_statement":translation}

subflow = StateGraph(SubgraphState)

subflow.add_node("translate", translate)

subflow.add_edge(START, "translate")
subflow.add_edge("translate", END)

subgraph = subflow.compile()

class MainState(TypedDict):
    question: str
    eng_answer: str
    mar_answer: str

def generate_answer(state: MainState) -> dict:
    prompt = f"You are a helpful asistant,\n You answers the given question in short 4-5 sentenced english para\n\n Question = {state['question']}"
    answer = model.invoke(prompt).content
    return {"eng_answer":answer}

def traslator(state: MainState) -> dict:
    res = subgraph.invoke({"eng_statement": state["eng_answer"]})
    return {"mar_answer":res["mar_statement"]}

graph = StateGraph(MainState)

graph.add_node("generate_answer", generate_answer)
graph.add_node("traslator", traslator)

graph.add_edge(START, "generate_answer")
graph.add_edge("generate_answer", "traslator")
graph.add_edge("traslator", END)

workflow = graph.compile()

workflow.get_graph().draw_mermaid_png(output_file_path="Isolated_subgraph.png")

response = workflow.invoke({"question": "What is Quantum Computing"})

print(response)
