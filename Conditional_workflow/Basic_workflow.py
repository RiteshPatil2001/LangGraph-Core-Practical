from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Literal

class MathState(TypedDict):
    operation: Literal["divide", "multiply", "add", "substract"]
    first_digit: int
    second_digit:int
    answer: float

def user_input(state: MathState) -> dict:
    op = input("Enter a operation you want to perform among divide, multiply, add, substract: ")
    fd = int(input("Enter a first digit: "))
    sd = int(input("Enter a second digit: "))
    return {"operation":op, "first_digit":fd, "second_digit":sd}

def divide(state: MathState) -> dict:
    fd = state['first_digit']
    sd = state['second_digit']
    return{"answer": fd/sd}

def multiply(state: MathState) -> dict:
    fd = state['first_digit']
    sd = state['second_digit']
    return{"answer": fd*sd}

def add(state: MathState) -> dict:
    fd = state['first_digit']
    sd = state['second_digit']
    return{"answer": fd+sd}

def substract(state: MathState) -> dict:
    fd = state['first_digit']
    sd = state['second_digit']
    return{"answer": fd-sd}

def display(state: MathState):
    op = state['operation']
    fd = state['first_digit']
    sd = state['second_digit']
    ans = state['answer']
    print(f'Final answer of {op} of {fd} and {sd} is {ans}.')

def routing(state: MathState) -> Literal["divide", "multiply", "add", "substract"]:
    op = state['operation']
    if op in ["divide", "multiply", "add", "substract"]:
        return op
    else:
        print("Invalid operator please retry with a valid operator.")
        return "add"

graph = StateGraph(MathState)

graph.add_node("user_input", user_input)
graph.add_node("divide", divide)
graph.add_node("multiply", multiply)
graph.add_node("add", add)
graph.add_node("substract", substract)
graph.add_node("display", display)

graph.add_edge(START, "user_input")
graph.add_conditional_edges("user_input", routing)
graph.add_edge("divide", "display")
graph.add_edge("multiply", "display")
graph.add_edge("add", "display")
graph.add_edge("substract", "display")
graph.add_edge("display", END)

workflow = graph.compile()

workflow.get_graph().draw_mermaid_png(output_file_path="basic_workflow.png")

initial_state = {}

final_state = workflow.invoke(initial_state)

print(final_state)