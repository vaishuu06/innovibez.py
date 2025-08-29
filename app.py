import streamlit as st

# Set up the Streamlit page configuration
st.set_page_config(page_title="Personal Finance Chatbot")
st.title("Financial Guide Bot 💰")
st.write("Ask me anything about savings, taxes, or investments!")

# Initialize chat history in Streamlit's session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("What's on your mind?"):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate a response without an external model
    with st.chat_message("assistant"):
        response = f"I am a financial chatbot. You said: '{prompt}'"
        st.markdown(response)

    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": response})