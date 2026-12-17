import streamlit as st
from Backend import workflow, get_all_threads
from langchain_core.messages import HumanMessage
import  uuid

# *********** Utility functions ******************************************************************************
def generate_thread_id():
    return uuid.uuid4()

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state["thread_id"] = thread_id
    add_thread(thread_id)
    st.session_state["message_history"] = []

def add_thread(thread_id):
    if thread_id not in st.session_state["chat_threads"]:
        st.session_state["chat_threads"].append(thread_id)

def load_conversation(thread_id):
    state = workflow.get_state(config={'configurable': {'thread_id': thread_id}})
    return state.values.get('message', [])

# *********** Session Section ******************************************************************************
if "message_history" not in st.session_state:
    st.session_state["message_history"] = [] 

if "thread_id" not in st.session_state:
    st.session_state["thread_id"] =  generate_thread_id()

if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"] = get_all_threads()

add_thread(st.session_state["thread_id"])

CONFIG = {
    "configurable": {"thread_id":st.session_state["thread_id"]},
    "metadata":{
        "thread_id": st.session_state["thread_id"]
    },
    "run_name": "chat_turn"
}

# *********** Sidebar Section ******************************************************************************
st.sidebar.title("LangGraph Chatbot")
if st.sidebar.button("Create New Chat"):
    reset_chat()
st.sidebar.header("My conversations")
for thread_id in st.session_state["chat_threads"][::-1]:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)
        temp_message = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                role = 'user'
            else:
                role = 'assistant'
            temp_message.append({'role':role, 'content':msg.content})
        st.session_state['message_history'] = temp_message


# *********** Main UI ******************************************************************************
for message in st.session_state["message_history"]:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

query = st.chat_input(placeholder="Type here...")

if query:
    st.session_state["message_history"].append({'role':'user', 'content':query})
    with st.chat_message('user'):
        st.text(query)
    with st.chat_message('assistant'):
        ai_message = st.write_stream(
            message_chunk.content for message_chunk, metadata in  workflow.stream(
                {'message': HumanMessage(content=query)}, 
                config=CONFIG,
                stream_mode='messages'
            )
        )
        st.session_state["message_history"].append({'role':'assistant', 'content':ai_message})