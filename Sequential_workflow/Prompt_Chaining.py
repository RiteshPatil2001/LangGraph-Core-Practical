from langgraph.graph import StateGraph, START, END
from typing import TypedDict
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

model = ChatGroq(model="openai/gpt-oss-120b")

class BlogState(TypedDict):
    topic: str
    outline: str
    blog: str
    rating: str

def define_outline(state: BlogState) -> BlogState:
    topic = state['topic']
    prompt = f"Please generate a short outline for the {topic} to create blog"
    outline = model.invoke(prompt).content
    state['outline'] = outline
    return state

def generate_blog(state: BlogState) -> BlogState:
    topic = state['topic']
    outline = state['outline']
    prompt = f"Please generte a details blog on {topic} using following outline - \n{outline}"
    blog = model.invoke(prompt).content
    state['blog'] = blog
    return state

def define_rating(state: BlogState) -> BlogState:
    topic = state['topic']
    outline = state['outline']
    blog = state['blog']
    prompt = f"Please rate a flowing blog on the {topic} basis of provided outline and rate out of 10\nOutline - {outline}\n\nBlog - {blog}"
    rating = model.invoke(prompt).content
    state['rating'] = rating
    return state

graph = StateGraph(BlogState)

graph.add_node("define_outline", define_outline)
graph.add_node("generate_blog", generate_blog)
graph.add_node("define_rating", define_rating)

graph.add_edge(START, "define_outline")
graph.add_edge("define_outline", "generate_blog")
graph.add_edge("generate_blog", "define_rating")
graph.add_edge("define_rating", END)

workflow = graph.compile()

workflow.get_graph().draw_mermaid_png(output_file_path="prompt_chaining.png")

inital_state = {"topic":"Evolution of AI in India"}

final_state = workflow.invoke(inital_state)

print(final_state['outline'])
print("\n\n---------------------------------------------------------------------\n\n")
print(final_state['blog'])
print("\n\n---------------------------------------------------------------------\n\n")
print(final_state['rating'])
