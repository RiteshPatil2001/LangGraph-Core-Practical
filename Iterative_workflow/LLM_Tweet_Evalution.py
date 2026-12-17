from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Literal, Annotated
from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage
import operator

load_dotenv()

model = ChatGroq(model="openai/gpt-oss-120b")

class TweetState(TypedDict):
    topic: str
    tweet: str
    evaluation_remark: Literal['Approved', "needs_improvement"]
    evaluation_feedback: str
    iteration: int
    max_iteration: int
    tweet_history: Annotated[list[str], operator.add]
    feedback_history: Annotated[list[str], operator.add]

class evaluationSchema(BaseModel):
    evaluation_remark: Literal['approved', "needs_improvement"] = Field(..., description="Remark of evaluation")
    evaluation_feedback: str = Field(..., description="One paragraph explaining the strengths and weaknesses")

evaluation_model = model.with_structured_output(evaluationSchema, method="json_schema", strict=True)

def tweet_generation(state: TweetState) -> dict:
    message = [
        SystemMessage(content="You are a funny and clever Twitter/X influencer."),
        HumanMessage(content=f"""
            Write a short, original, and hilarious tweet on the topic: "{state['topic']}".
            Rules:
            - Do NOT use question-answer format.
            - Max 280 characters.
            - Use observational humor, irony, sarcasm, or cultural references.
            - Think in meme logic, punchlines, or relatable takes.
            - Use simple, day to day english
            - This is version {state['iteration'] + 1}.
        """)
    ]
    response = model.invoke(message).content
    return{'tweet':response}

def tweet_evaluation(state: TweetState) -> dict:
    message = [
        SystemMessage(content="You are a ruthless, no-laugh-given Twitter critic. You evaluate tweets based on humor, originality, virality, and tweet format."),
        HumanMessage(content=f"""
            Evaluate the following tweet:

            Tweet: "{state['tweet']}"

            Use the criteria below to evaluate the tweet:

            1. Originality - Is this fresh, or have you seen it a hundred times before?
            2. Humor - Did it genuinely make you smile, laugh, or chuckle?
            3. Punchiness - Is it short, sharp, and scroll-stopping?
            4. Virality Potential - Would people retweet or share it?
            5. Format - Is it a well-formed tweet (not a setup-punchline joke, not a Q&A joke, and under 280 characters)?

            Auto-reject if:
            - It's written in question-answer format (e.g., "Why did..." or "What happens when...")
            - It exceeds 280 characters
            - It reads like a traditional setup-punchline joke
            - Dont end with generic, throwaway, or deflating lines that weaken the humor (e.g., "Masterpieces of the auntie-uncle universe" or vague summaries)

            ### Respond ONLY in structured format:
            - evaluation_remark: "approved" or "needs_improvement"
            - evaluation_feedback: One paragraph explaining the strengths and weaknesses
        """)
    ]
    response = evaluation_model.invoke(message)
    return {'evaluation_remark':response.evaluation_remark, 'evaluation_feedback':response.evaluation_feedback, 'tweet_history':[state['tweet']], 'feedback_history':[response.evaluation_feedback]}

def tweet_optimization(state: TweetState) -> dict:
    iteration = state['iteration']
    message = [
        SystemMessage(content="You punch up tweets for virality and humor based on given feedback."),
        HumanMessage(content=f"""
            Improve the tweet based on this feedback:
            "{state['evaluation_feedback']}"

            Topic: "{state['topic']}"
            Original Tweet:
            {state['tweet']}

            Re-write it as a short, viral-worthy tweet. Avoid Q&A style and stay under 280 characters.
        """)
    ]
    response = model.invoke(message).content
    return {'tweet':response, 'iteration':iteration+1}

def router(state: TweetState) -> Literal["approved", "needs_improvement"]:
    if state['evaluation_feedback'] == "approved" or state['iteration'] >= state['max_iteration']:
        return "approved"
    else:
        return "needs_improvement"

graph = StateGraph(TweetState)

graph.add_node("tweet_generation", tweet_generation)
graph.add_node("tweet_evaluation", tweet_evaluation)
graph.add_node("tweet_optimization", tweet_optimization)

graph.add_edge(START, "tweet_generation")
graph.add_edge("tweet_generation", "tweet_evaluation")
graph.add_conditional_edges(
    "tweet_evaluation",
    router,
        {
            "approved":END,
            "needs_improvement":"tweet_optimization"
        }
    )
graph.add_edge("tweet_optimization", "tweet_evaluation")

workflow = graph.compile()

workflow.get_graph().draw_mermaid_png(output_file_path="LLM_Tweet_Evaluation.png")

initial_state = {
    'topic':'AI in india',
    'iteration': 1,
    'max_iteration': 5,
}

final_state = workflow.invoke(initial_state)

print(final_state)
print("\n\n\n--------------------------------------------------------------\n")
for tweet in final_state['tweet_history']:
    print(tweet,"\n")
print("\n\n\n--------------------------------------------------------------\n")
for feedback in final_state['feedback_history']:
    print(feedback,"\n")