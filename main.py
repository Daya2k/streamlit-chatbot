import os
import streamlit as st
from google import genai

# --- Page Configuration ---
# Set the title and a suitable icon for the browser tab.
st.set_page_config(page_title="AI Chat UI", page_icon="🤖")

# --- UI Components ---
# Display the main title of the application.
st.title("Ask Anything...")
# Add a caption to provide a brief description of the app.
st.caption("A lightweight Streamlit UI for interacting with Google Gemini models.")

# --- API Key and Model Selection ---
# Create a sidebar for user inputs that remain persistent.
with st.sidebar:
    st.header("Configuration")
    # Add a text input for the OpenAI API key. The type is 'password' to hide the key.
    # It's crucial to get the API key from the user to make API calls.
    gemini_api_key = st.text_input(
        "Google AI Studio API Key",
        key="chatbot_api_key",
        type="password",
        placeholder="AIz-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        # Reads from environment variable
        value=os.environ.get("GEMINI_API_KEY", "")
    )
    # Add a link to OpenAI's API key page for user convenience.
    "[Get an Google AI Studio API key](https://aistudio.google.com/)"

    # --- UPDATED MODEL SELECTION ---
    # Add a selection box with the most cost-effective GPT models based on your list.
    # This allows the user to choose which model they want to interact with.
    selected_model = st.selectbox(
        "Choose a model",
        [
            # Cheapest models from the provided list
            'gemini-2.5-pro',
            'gemini-2.5-flash',
            'gemini-2.5-flash-lite',
            'gemini-2.0-flash',
            # Other common / cost-effective models
            'gemini-2.0-flash-lite',
        ],
        key='selected_model',
        index=4  # Default to gpt-3.5-turbo for broad compatibility
    )
    st.caption("Models are sorted by general cost-effectiveness.")
    "[See rate limits here](https://ai.google.dev/gemini-api/docs/rate-limits#free-tier)."

  # NEW: Added a button to clear the chat history
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.session_state.chat = None
        st.rerun()

# --- Chat History Initialization ---
# `messages` stores the history for display purposes
if "messages" not in st.session_state:
    st.session_state.messages = []

# `chat` stores the stateful chat object from the API
if "chat" not in st.session_state:
    st.session_state.chat = None

# --- Display Previous Messages ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- Handle User Input and API Interaction ---
if prompt := st.chat_input("What would you like to ask?"):
    # 1. Append and display the user's message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Check for API key
    if not gemini_api_key:
        st.info("Please add your Google AI Studio API key to continue.")
        st.stop()

    # --- NEW: Updated API Call Logic using client.chats.create() ---
    try:
        # 3. Initialize the client
        client = genai.Client(api_key=gemini_api_key)

        # 4. Check if the chat session has started
        if st.session_state.chat is None:
            # Start a new chat session if one doesn't exist
            st.session_state.chat = client.chats.create(
                model=f"models/{selected_model}"
            )

        # 5. Send the user's prompt to the existing chat session
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = st.session_state.chat.send_message(prompt)
                full_response = response.text
                st.markdown(full_response)

        # 6. Append the assistant's response for display
        st.session_state.messages.append(
            {"role": "assistant", "content": full_response})

    except Exception as e:
        st.error(f"An error occurred: {e}")
