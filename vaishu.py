import streamlit as st
import speech_recognition as sr
from gtts import gTTS
import os
import streamlit.components.v1 as components

# --- Page and Sidebar Configuration ---
st.set_page_config(
    page_title="Personal Finance Chatbot",
    page_icon="💰"
)

st.title("Financial Guide Bot 🤖")
st.write("I'm here to help you with your finances! Select your profile on the left.")

# Sidebar for user demographics
st.sidebar.title("User Profile")
user_type = st.sidebar.radio(
    "Select your profile:",
    ('Student', 'Professional')
)

# --- Chatbot Logic and Responses ---
def get_chatbot_response(prompt, user_type):
    if user_type == 'Student':
        response_prefix = "As a student, here's a simple way to think about it: "
        if "savings" in prompt.lower():
            return response_prefix + "Start by saving a small percentage of your allowance or part-time job earnings, even just 10% makes a difference."
        elif "taxes" in prompt.lower():
            return response_prefix + "For most students, taxes are minimal. If you have a part-time job, your employer will handle deductions."
        elif "investments" in prompt.lower():
            return response_prefix + "Investing might sound big, but you can start with micro-investing apps."
        elif "budget" in prompt.lower():
            return "Here’s a budget: 50% essentials, 30% wants, 20% savings."
        elif "spending" in prompt.lower():
            return "Track expenses for a week and cut unnecessary subscriptions."
        else:
            return "I can only provide insights on savings, taxes, investments, budgets, and spending."

    elif user_type == 'Professional':
        response_prefix = "As a professional, consider this strategically: "
        if "savings" in prompt.lower():
            return response_prefix + "Save 20% of income, build an emergency fund, and automate transfers."
        elif "taxes" in prompt.lower():
            return response_prefix + "Use tax-advantaged accounts like 401(k) or IRA and understand deductions."
        elif "investments" in prompt.lower():
            return response_prefix + "Diversify with index funds or ETFs, adjust based on goals."
        elif "budget" in prompt.lower():
            return "Use the 50/30/20 rule and review finances quarterly."
        elif "spending" in prompt.lower():
            return "Check credit card statements and reallocate discretionary spending."
        else:
            return "I can only provide insights on savings, taxes, investments, budgets, and spending."

# --- Streamlit Chat Interface ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- Speech Recognition Input ---
if st.button("🎤 Speak"):
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        st.write("Listening...")
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
        try:
            prompt = recognizer.recognize_google(audio)
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
        except sr.UnknownValueError:
            st.warning("Sorry, could not understand audio.")
            prompt = None

else:
    prompt = st.chat_input("What's on your mind?")

# --- Process Chatbot Response ---
if prompt:
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = get_chatbot_response(prompt, user_type)
            st.markdown(response)

            # --- Text to Speech Output ---
            tts = gTTS(response)
            tts.save("response.mp3")
            audio_file = open("response.mp3", "rb")
            st.audio(audio_file, format="audio/mp3")

    st.session_state.messages.append({"role": "assistant", "content": response})