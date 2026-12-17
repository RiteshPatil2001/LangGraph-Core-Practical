from langgraph.graph import StateGraph, START, END
from typing import TypedDict

class BatterState(TypedDict):
    runs: int
    balls: int
    fours: int
    sixes: int
    strike_rate: float
    ball_per_boundry: float
    boundry_contribution: float
    summary: str

def calc_strike_rate(state: BatterState) -> dict:
    runs = state['runs']
    balls = state['balls']
    sr = (runs/balls)*100
    return {'strike_rate': sr}

def calc_ball_per_boundry(state: BatterState) -> dict:
    fours = state['fours']
    sixes = state['sixes']
    balls = state['balls']
    bpb = balls/(fours+sixes)
    return {"ball_per_boundry": bpb}

def calc_boundry_contribution(state: BatterState) -> dict:
    fours = state['fours']
    sixes = state['sixes']
    runs = state['runs']
    bcalc = (((fours*4)+(sixes*6))/runs)*100
    return {"boundry_contribution": bcalc}

def summary(state: BatterState) -> dict:
    sr = state['strike_rate']
    bpb = state['ball_per_boundry']
    bcalc = state['boundry_contribution']
    complete_summary = f'As per above stats players has following records:\nStrike Rate: {sr}\n Ball per boundry: {bpb}\n Boundry percentage: {bcalc}%'
    return {"summary": complete_summary}

graph = StateGraph(BatterState)

graph.add_node("calc_strike_rate", calc_strike_rate)
graph.add_node("calc_ball_per_boundry", calc_ball_per_boundry)
graph.add_node("calc_boundry_contribution", calc_boundry_contribution)
graph.add_node("summary", summary)

graph.add_edge(START, "calc_strike_rate")
graph.add_edge(START, "calc_ball_per_boundry")
graph.add_edge(START, "calc_boundry_contribution")

graph.add_edge("calc_strike_rate", "summary")
graph.add_edge("calc_ball_per_boundry", "summary")
graph.add_edge("calc_boundry_contribution", "summary")

graph.add_edge("summary", END)

workflow = graph.compile()

workflow.get_graph().draw_mermaid_png(output_file_path="basic_workflow.png")

initial_state = {"runs": 100, "balls": 50, "fours": 5, "sixes": 5}

final_state = workflow.invoke(initial_state)

print(final_state)