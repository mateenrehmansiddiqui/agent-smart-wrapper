# app.py - Streamlit UI for the chat engine

import streamlit as st
from conversation import Conversation
from logger import log_exchange, create_log_filename

st.set_page_config(page_title="The Smart Wrapper", page_icon="💬", layout="wide")
st.title("💬 Talk to Claude. Anytime. About Anything. 💬 ")

# --- Default system prompt used if the user doesn't change it ---
DEFAULT_SYSTEM_PROMPT = "You are a helpful AI assistant."

# --- Session state initialization ---
# We track the system prompt SEPARATELY from the Conversation object,
# because we need a value to show in the text box even before the
# Conversation exists.

if "system_prompt" not in st.session_state:
    st.session_state.system_prompt = DEFAULT_SYSTEM_PROMPT

if "conversation" not in st.session_state:
    st.session_state.conversation = Conversation(
        system_prompt=st.session_state.system_prompt,
        model="claude-haiku-4-5"
    )
    st.session_state.log_filepath = create_log_filename()

# --- Sidebar: system prompt configuration ---
with st.sidebar:
    st.subheader("System Prompt")

    # "Locked" once messages exist — editing mid-chat wouldn't apply
    # retroactively, so we avoid the confusing half-applied state.
    chat_started = len(st.session_state.conversation.conversation_history) > 0

    new_prompt = st.text_area(
        "Instructions for the Assistant",
        value=st.session_state.system_prompt,
        height=120,
        disabled=chat_started
    )

    if chat_started:
        st.caption("Start a new chat to change the system prompt.")
        if st.button("🔄 Start New Chat"):
            # Wipe both the stored prompt value and the Conversation object.
            # Next rerun's init blocks above will recreate them fresh.
            st.session_state.system_prompt = new_prompt
            del st.session_state.conversation
            st.rerun()
    else:
        # No messages yet — safe to apply changes immediately.
        if new_prompt != st.session_state.system_prompt:
            st.session_state.system_prompt = new_prompt
            st.session_state.conversation = Conversation(
                system_prompt=new_prompt,
                model="claude-haiku-4-5"
            )

    st.divider()
    st.subheader("Session Stats")
    stats = st.session_state.conversation.get_usage_stats()
    st.metric("Input tokens", stats["input"])
    st.metric("Output tokens", stats["output"])

    if st.session_state.conversation.is_warning:
        st.warning("⚠️ Approaching context window limit!")

# --- Redraw chat history ---
for msg in st.session_state.conversation.conversation_history:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# --- Handle new input ---
user_input = st.chat_input("Type your message...")

if user_input:
    with st.chat_message("user"):
        st.write(user_input)

    with st.spinner("Thinking..."):
        result = st.session_state.conversation.send_message(user_input)

    log_exchange(
        st.session_state.log_filepath,
        user_input,
        result["reply"],
        result["input_tokens"],
        result["output_tokens"]
    )

    with st.chat_message("assistant"):
        st.write(result["reply"])