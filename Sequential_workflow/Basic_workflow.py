from langgraph.graph import StateGraph, START, END
from typing import TypedDict

class BMIState(TypedDict):
    height_m: float
    weight_kg: float
    bmi: float
    classfication: str

def calculate_bmi(state: BMIState) -> BMIState:
    height = state['height_m']
    weight = state['weight_kg']

    bmi = weight/(height**2)

    state['bmi'] = bmi

    return state


def classify_category(state: BMIState) -> BMIState:
    bmi = state['bmi']

    if bmi > 25:
        state['classfication'] = "Overweight"
    elif bmi > 18 and bmi < 25:
        state['classfication'] = "Normal"
    else:
        state['classfication'] = "Weak"

    return state

graph = StateGraph(BMIState)

graph.add_node("calculate_bmi", calculate_bmi)
graph.add_node("classify_category", classify_category)

graph.add_edge(START, "calculate_bmi")
graph.add_edge("calculate_bmi", "classify_category")
graph.add_edge("classify_category", END)

workflow = graph.compile()

initial_state = {"height_m":1.78, "weight_kg":78}

final_state = workflow.invoke(initial_state)

workflow.get_graph().draw_mermaid_png(output_file_path="basic_workflow.png")

print(final_state)