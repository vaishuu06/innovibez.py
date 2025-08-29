import streamlit as st
from streamlit_webrtc import webrtc_streamer
import speech_recognition as sr
import io
import wave
import queue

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
    """
    Generates a simulated chatbot response based on user input and profile.
    This function replaces a call to an AI model.
    """
    if user_type == 'Student':
        response_prefix = "As a student, here's a simple way to think about it: "
        if "savings" in prompt.lower():
            return response_prefix + "Start by saving a small percentage of your allowance or part-time job earnings, even just 10% makes a difference. Focus on short-term goals like saving for a new gadget or a trip."
        elif "taxes" in prompt.lower():
            return response_prefix + "For most students, taxes are minimal. If you have a part-time job, your employer will handle the basic deductions. The key is understanding how income brackets work, but don't worry about complex forms just yet."
        elif "investments" in prompt.lower():
            return response_prefix + "Investing might sound big, but it can be simple. You could start with micro-investing apps that let you invest spare change. It's a great way to learn without a lot of money. The goal is to get familiar with the market."
        elif "budget" in prompt.lower():
            return "Based on your needs, here's a sample budget: 50% for essentials (like rent/food), 30% for wants (fun), and 20% for savings. It’s all about tracking your spending!"
        elif "spending" in prompt.lower():
            return "To cut down on spending, try tracking every expense for a week in a notebook or app. You'll likely find subscriptions or small purchases you can easily cut."
        else:
            return "I'm sorry, I can only provide insights on savings, taxes, investments, budgets, and spending. How can I help you with those topics?"

    elif user_type == 'Professional':
        response_prefix = "As a professional, consider this from a strategic perspective: "
        if "savings" in prompt.lower():
            return response_prefix + "A good rule of thumb is to save 20% of your income. Focus on building an emergency fund covering 3-6 months of living expenses and automating transfers to your high-yield savings account."
        elif "taxes" in prompt.lower():
            return response_prefix + "Managing taxes involves more than just a paycheck. Consider leveraging tax-advantaged accounts like a 401(k) or IRA. Understanding deductions and credits is key to minimizing your tax liability."
        elif "investments" in prompt.lower():
            return response_prefix + "Your investment strategy should align with your long-term goals and risk tolerance. Consider a diversified portfolio of low-cost index funds or ETFs. Consult a financial advisor to fine-tune your asset allocation."
        elif "budget" in prompt.lower():
            return "Based on your professional needs, a robust budget can be built using the 50/30/20 rule, but be sure to customize it. Track cash flow, and review your financial position quarterly to stay on track with both short-term and long-term goals."
        elif "spending" in prompt.lower():
            return "To optimize your spending, analyze your credit card statements to identify discretionary spending habits. Categorize your expenses to find opportunities to reallocate funds toward your investment or savings goals."
        else:
            return "I'm sorry, I can only provide insights on savings, taxes, investments, budgets, and spending. How can I help you with those topics?"

# --- Speech-to-Text Feature ---
# Queue for audio data
audio_data_queue = queue.Queue()

def audio_frame_callback(frame):
    audio_data_queue.put(frame.to_ndarray())

webrtc_ctx = webrtc_streamer(
    key="speech-to-text",
    mode="sendonly",
    audio_receiver_size=1024,
    audio_frame_callback=audio_frame_callback,
    video_html_attrs={"controls": False},
)

# Text area for transcribed text
transcribed_text = st.text_area("Transcribed Text:", "")

if st.button("Transcribe Audio"):
    if not webrtc_ctx.state.playing:
        st.warning("Please start the audio stream before transcribing.")
    else:
        st.info("Transcribing... Say something into the microphone.")
        try:
            # Get audio data from the queue
            all_audio_data = []
            while not audio_data_queue.empty():
                all_audio_data.append(audio_data_queue.get())
            
            if not all_audio_data:
                st.warning("No audio data captured. Please speak into the microphone.")
            else:
                # Combine audio chunks and save to a temporary in-memory WAV file
                with io.BytesIO() as wav_file:
                    with wave.open(wav_file, 'wb') as wf:
                        wf.setnchannels(1)
                        wf.setsampwidth(2)
                        wf.setframerate(48000) # Assumes 48kHz from streamlit-webrtc
                        for audio_chunk in all_audio_data:
                            wf.writeframes(audio_chunk.tobytes())
                    
                    wav_file.seek(0)
                    r = sr.Recognizer()
                    with sr.AudioFile(wav_file) as source:
                        audio = r.record(source)
                        recognized_text = r.recognize_google(audio)
                        st.session_state.transcribed_text = recognized_text
                        transcribed_text = recognized_text # Update the text area
                        st.success("Transcription complete!")
        
        except sr.UnknownValueError:
            st.error("Google Speech Recognition could not understand audio.")
            st.session_state.transcribed_text = ""
        except sr.RequestError as e:
            st.error(f"Could not request results from Google Speech Recognition service; {e}")
            st.session_state.transcribed_text = ""
        except Exception as e:
            st.error(f"An error occurred: {e}")
            st.session_state.transcribed_text = ""
        
# --- Chatbot logic for sending prompt ---
if st.button("Send Transcribed Text"):
    prompt = transcribed_text.strip()
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = get_chatbot_response(prompt, user_type)
                st.markdown(response)
        
        st.session_state.messages.append({"role": "assistant", "content": response})

# --- Streamlit Chat Interface ---
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("What's on your mind?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = get_chatbot_response(prompt, user_type)
            st.markdown(response)
    
    st.session_state.messages.append({"role": "assistant", "content": response})