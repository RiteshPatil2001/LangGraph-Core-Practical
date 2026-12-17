import streamlit as st
from Backend import workflow
from langchain_core.messages import HumanMessage

CONFIG = {"configurable": {"thread_id":"thread_1_28102026"}}

if "message_history" not in st.session_state:
    st.session_state["message_history"] = []  

for message in st.session_state["message_history"]:
    with st.chat_message(message['role']):
        st.text(message['content'])

query = st.chat_input(placeholder="Type here...")

if query:
    st.session_state["message_history"].append({'role':'human', 'content':query})
    with st.chat_message('human'):
        st.text(query)

    # response = workflow.invoke({'message': HumanMessage(content=query)}, config=CONFIG)
    # AIMessage = response['message'][-1].content
    # st.session_state["message_history"].append({'role':'ai', 'content':AIMessage})
    with st.chat_message('ai'):
        AIMessage = st.write_stream(
            message_chunk.content for message_chunk, metadata in  workflow.stream(
                {'message': HumanMessage(content=query)}, 
                config=CONFIG,
                stream_mode='messages'
            )
        )
        st.session_state["message_history"].append({'role':'ai', 'content':AIMessage})