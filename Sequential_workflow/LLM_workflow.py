from langgraph.graph import StateGraph, START, END
from typing import TypedDict
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

model = ChatGroq(model="openai/gpt-oss-120b")

class QAState(TypedDict):
    question: str
    answer: str

def question_generation(state: QAState) -> QAState:
    question = input("Enter your question: ")
    state['question'] = question
    return state

def llm_invokation(state: QAState) -> QAState:
    question = state['question']
    prompt = f'Answer the following question in one line:-\n{question}'
    answer = model.invoke(prompt).content
    state['answer'] = answer
    return state

graph = StateGraph(QAState)

graph.add_node("question_generation", question_generation)
graph.add_node("llm_invokation", llm_invokation)

graph.add_edge(START, "question_generation")
graph.add_edge("question_generation", "llm_invokation")
graph.add_edge("llm_invokation", END)

workflow = graph.compile()

initial_state = {}

final_state = workflow.invoke(initial_state)

workflow.get_graph().draw_mermaid_png(output_file_path="LLM_workflow.png")

print(final_state)
