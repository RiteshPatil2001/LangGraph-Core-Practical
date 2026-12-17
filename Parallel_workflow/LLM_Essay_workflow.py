from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
import operator

load_dotenv()

model = ChatGroq(model="openai/gpt-oss-120b")

class feedbacks(BaseModel):
    detailed_feedback: str = Field(..., description="Detailed feedback of given creteria")
    rating: int = Field(..., lt=10, gt=0, description="Numeric feedback of on the basis of given creteria out of 10")

structure_model = model.with_structured_output(feedbacks, method="json_schema", strict=True)

class EssayState(TypedDict):
    topic: str
    essay: str
    language_feedback: str
    topic_coverage_feedback: str
    detaling_feedback: str
    all_ratings: Annotated[list[int], operator.add]
    feedback_summary: str
    feedback_rating: float

def essay_generator(state: EssayState) -> dict:
    topic = state["topic"]
    prompt = f"Please generate 400 words essay on the topic {topic}"
    essay = model.invoke(prompt).content
    return {"essay":essay}

def language_feedback(state: EssayState) -> dict:
    topic = state['topic']
    essay = state['essay']
    prompt = f'Please give a 100 words feedback for following essay on the basis of language used in the essay on topic {topic}\n\nEssay - {essay}'
    feedback = structure_model.invoke(prompt)
    return {"language_feedback":feedback.detailed_feedback, "all_ratings":[feedback.rating]}

def topic_coverage_feedback(state: EssayState) -> dict:
    topic = state['topic']
    essay = state['essay']
    prompt = f'Please give a 100 words feedback for following essay on the basis of topic coverage in the essay on topic {topic}\n\nEssay - {essay}'
    feedback = structure_model.invoke(prompt)
    return {"topic_coverage_feedback":feedback.detailed_feedback, "all_ratings":[feedback.rating]}

def detaling_feedback(state: EssayState) -> dict:
    topic = state['topic']
    essay = state['essay']
    prompt = f'Please give a 100 words  feedback for following essay on the basis of deatling convered in the essay on topic {topic}\n\nEssay - {essay}'
    feedback = structure_model.invoke(prompt)
    return {"detaling_feedback":feedback.detailed_feedback, "all_ratings":[feedback.rating]}

def feedback_summary(state: EssayState) -> dict:
    lf = state['language_feedback']
    tcf = state['topic_coverage_feedback']
    df = state['detaling_feedback']
    all_ratings = state['all_ratings']
    prompt = f'Please summarise these three feedback into one single paragraph feedback\nlanguage_feedback - {lf}\ntopic_coverage_feedback - {tcf}\ndetaling_feedback - {df}'
    summary = model.invoke(prompt).content
    return {"feedback_summary":summary, "feedback_rating": sum(all_ratings) / len(all_ratings)}

graph = StateGraph(EssayState)

graph.add_node("essay_generator", essay_generator)
graph.add_node("language_feedback", language_feedback)
graph.add_node("topic_coverage_feedback", topic_coverage_feedback)
graph.add_node("detaling_feedback", detaling_feedback)
graph.add_node("feedback_summary", feedback_summary)

graph.add_edge(START, "essay_generator")
graph.add_edge("essay_generator", "language_feedback")
graph.add_edge("essay_generator", "topic_coverage_feedback")
graph.add_edge("essay_generator", "detaling_feedback")
graph.add_edge("language_feedback", "feedback_summary")
graph.add_edge("topic_coverage_feedback", "feedback_summary")
graph.add_edge("detaling_feedback", "feedback_summary")
graph.add_edge("feedback_summary", END)

workflow = graph.compile()

workflow.get_graph().draw_mermaid_png(output_file_path="LLM_Essay_workflow.png")

initial_state = {"topic": "Evolution of AI in India"}

final_state = workflow.invoke(initial_state)

print(final_state['essay'])
print("\n\n\n--------------------------------------------------------------\n")
print(final_state['language_feedback'])
print("\n\n\n--------------------------------------------------------------\n")
print(final_state['topic_coverage_feedback'])
print("\n\n\n--------------------------------------------------------------\n")
print(final_state['detaling_feedback'])
print("\n\n\n--------------------------------------------------------------\n")
print(final_state['all_ratings'])
print("\n\n\n--------------------------------------------------------------\n")
print(final_state['feedback_summary'])
print("\n\n\n--------------------------------------------------------------\n")
print(final_state['feedback_rating'])