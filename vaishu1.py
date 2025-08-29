import streamlit as st
import speech_recognition as sr
from streamlit_webrtc import webrtc_streamer, WebRtcMode, RTCConfiguration

# Initialize Streamlit session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Function to transcribe audio
def transcribe_audio(audio_data):
    r = sr.Recognizer()
    try:
        # Use Google Web Speech API for transcription
        text = r.recognize_google(audio_data)
        return text
    except sr.UnknownValueError:
        return "Sorry, I could not understand the audio."
    except sr.RequestError as e:
        return f"Could not request results from Google Speech Recognition service; {e}"

# Render chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- Speech Recognition Section ---
st.write("---")
st.markdown("### Voice Input")

# Configure WebRTC to capture only audio
webrtc_streamer(
    key="speech-to-text",
    mode=WebRtcMode.SENDONLY,
    rtc_configuration=RTCConfiguration(
        {"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}
    ),
    media_stream_constraints={
        "video": False,
        "audio": True,
    },
    # The callback will process the audio
    # Note: Streamlit's architecture makes real-time processing tricky. This is a simplified example.
    # For a truly parallel solution, you'd need a more advanced architecture (e.g., a separate thread).
    # This example demonstrates the core concept.
)

st.info("Click 'Start' above to begin speaking. The transcribed text will appear below.")

if st.button("Transcribe Audio"):
    # This is a placeholder. In a real application, you'd get the audio from the webrtc_streamer's output.
    # For simplicity, let's use a dummy audio file or a continuous listener in a more advanced setup.
    # For a real-time stream, you'd process the frames from the WebRTC callback.
    st.warning("Transcribing audio is a complex real-time task. This button is a conceptual placeholder.")
    st.info("For a complete real-time solution, you would process the audio frames from the `webrtc_streamer` as they arrive.")

# --- Text Chat Section ---
st.write("---")
st.markdown("### Text Chat")

# Handle user text input
prompt = st.chat_input("Enter your message here...")

if prompt:
    # Display user message in chat message container
    st.chat_message("user").markdown(prompt)
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Simulate an AI response
    response = "Hello! I received your message: '" + prompt + "'"
    with st.chat_message("assistant"):
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})