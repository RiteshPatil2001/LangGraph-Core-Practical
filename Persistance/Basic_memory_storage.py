from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from typing import TypedDict
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()

model = ChatGroq(model="openai/gpt-oss-120b")

class JokeState(TypedDict):
    topic: str
    joke: str
    explanation: str

def generate_joke(state: JokeState) -> dict:
    response = model.invoke(f"Hi, Please generate a funny one line joke on the topic: {state['topic']}").content
    return {'joke':response}

def generate_explanation(state: JokeState) -> dict:
    response = model.invoke(f"Please explanation this joke in one line: {state['joke']}").content
    return {'explanation':response}

graph = StateGraph(JokeState)

graph.add_node("generate_joke", generate_joke)
graph.add_node("generate_explanation", generate_explanation)

graph.add_edge(START, "generate_joke")
graph.add_edge("generate_joke", "generate_explanation")
graph.add_edge("generate_explanation", END)

memory = InMemorySaver()

config = {"configurable": {"thread_id":1}}

workflow = graph.compile(checkpointer=memory)

initial_state = ({"topic":"Pizza"})

final_state = workflow.invoke(initial_state, config=config)

print(final_state)
print("\n\n\n--------------------------------------------------------------\n")
print(workflow.get_state(config))
print("\n\n\n--------------------------------------------------------------\n")
print(list(workflow.get_state_history(config)))