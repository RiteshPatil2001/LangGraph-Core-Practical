from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
from typing import TypedDict, Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

model = ChatGroq(model="openai/gpt-oss-120b")

class SentimentSchema(BaseModel):
    sentiment: Literal['Positive', 'Negative'] = Field(..., description="Sentiment of given review either Positive or Negative")

class Review_breakdown_scheme(BaseModel):
    issue_type: Literal['IT service', 'Finnacial service', 'Support service', 'Product Service'] = Field(..., description="Exact category of issue mentioned in review")
    tone: Literal['Angry', 'disappointed', 'Normal', 'Happy'] = Field(..., description="Tone of the review")
    urgency: Literal['Very important', 'Important', 'Moderate', 'low'] = Field(..., description="How urjent this issue need to be resolved")

sentiment_model = model.with_structured_output(SentimentSchema, method="json_schema", strict=True)

review_breakdown_model = model.with_structured_output(Review_breakdown_scheme, method="json_schema", strict=True)

class SentimentState(TypedDict):
    review: str
    sentiment: Literal['Positive', 'Negative']
    dignosis: dict
    response: str

def find_sentiment(state: SentimentState) -> dict:
    review = state['review']
    prompt = f"Please find the sentiment of following review:\n {review}"
    result = sentiment_model.invoke(prompt)
    return {"sentiment":result.sentiment}

def run_dignosis(state: SentimentState) -> dict:
    review = state['review']
    prompt = f"please find out the issue type, tone and urgency of following negative review: \n{review}"
    result = review_breakdown_model.invoke(prompt)
    return {'dignosis': result.model_dump()}

def negative_response(state: SentimentState) -> dict:
    dignosis = state['dignosis']
    review = state['review']
    prompt = f'Please write a proper respoonse for the following negative user review wwhich is written in {dignosis['tone']} tone by used and needs to solved by {dignosis['urgency']} priory. Please ensure the user that will will resolved soon.\nReview : {review}'
    response = model.invoke(prompt).content
    return {'response':response}

def positive_response(state: SentimentState) -> dict:
    review = state['review']
    prompt = f'Please write a proper respoonse for the following postive user review. Please thank you user of valuable review and consideration.\nReview : {review}'
    response = model.invoke(prompt).content
    return {'response':response}

def router(state: SentimentState) -> Literal['run_dignosis', 'positive_response']:
    sentiment = state['sentiment']
    if sentiment == 'Positive':
        return "positive_response"
    elif sentiment == 'Negative':
        return "run_dignosis"

graph = StateGraph(SentimentState)

graph.add_node("find_sentiment", find_sentiment)
graph.add_node("run_dignosis", run_dignosis)
graph.add_node("negative_response", negative_response)
graph.add_node("positive_response", positive_response)

graph.add_edge(START, "find_sentiment")
graph.add_conditional_edges("find_sentiment", router)
graph.add_edge("run_dignosis", "negative_response")
graph.add_edge("negative_response", END)
graph.add_edge("positive_response", END)

workflow = graph.compile()

workflow.get_graph().draw_mermaid_png(output_file_path="LLM_Sentiment_analysis.png")

initial_state = {
    'review': "This network service is absolutely atrocious! I’ve been suffering from non-stop dropped calls, nonexistent customer support, and useless data speeds for weeks. Paying ridiculous monthly fees for a service that completely fails when you need it most is unacceptable. Fix your garbage infrastructure immediately or I’m canceling for good!", 
    'dignosis':""
}

final_state = workflow.invoke(initial_state)

print(final_state)
print("\n\n\n--------------------------------------------------------------\n")
print(final_state['review'])
print("\n\n\n--------------------------------------------------------------\n")
print(final_state['sentiment'])
print("\n\n\n--------------------------------------------------------------\n")
print(final_state['dignosis'])
print("\n\n\n--------------------------------------------------------------\n")
print(final_state['response'])