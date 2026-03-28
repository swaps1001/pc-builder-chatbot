# =============================
# PC BUILDER CHATBOT (CHATGPT-LIKE MULTI-CHAT)
# =============================
# Features:
# - Multiple chats (like ChatGPT sidebar)
# - Context-aware conversation
# - New chat = fresh state
# - Follow-up memory

# pip install streamlit openai python-dotenv

import streamlit as st
from openai import OpenAI
import os
from dotenv import load_dotenv
import uuid

load_dotenv()
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="PC Builder AI", page_icon="💻", layout="wide")
st.title("💻 PC Builder AI Assistant")

# -----------------------------
# SESSION STATE INIT
# -----------------------------
if "chats" not in st.session_state:
    st.session_state.chats = {}

if "current_chat" not in st.session_state:
    chat_id = str(uuid.uuid4())
    st.session_state.current_chat = chat_id
    st.session_state.chats[chat_id] = []

# -----------------------------
# SIDEBAR (CHAT MANAGEMENT)
# -----------------------------
with st.sidebar:
    st.header("💬 Chats")

    if st.button("➕ New Chat"):
        chat_id = str(uuid.uuid4())
        st.session_state.current_chat = chat_id
        st.session_state.chats[chat_id] = []
        st.rerun()

    for chat_id in st.session_state.chats.keys():
        if st.button(f"Chat {list(st.session_state.chats.keys()).index(chat_id)+1}"):
            st.session_state.current_chat = chat_id
            st.rerun()

    st.divider()

    st.header("⚙️ Quick Start")
    budget = st.slider("Budget (₹)", 20000, 300000, 80000, step=5000)
    purpose = st.selectbox("Purpose", ["Gaming", "Editing", "Programming", "Office", "AI/ML"])

    if st.button("🚀 Start Build"):
        prompt = f"I want to build a PC with budget {budget} INR for {purpose}. Give me full setup."
        st.session_state.chats[st.session_state.current_chat].append({"role": "user", "content": prompt})
        st.rerun()

# -----------------------------
# DISPLAY CURRENT CHAT
# -----------------------------
current_messages = st.session_state.chats[st.session_state.current_chat]

for msg in current_messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# -----------------------------
# LLM RESPONSE HANDLER
# -----------------------------
def generate_response(messages):
    # response = client.chat.completions.create(
    #     model="meta-llama/llama-3-8b-instruct",
    #     messages=[
    #         {"role": "system", "content": "You are a PC building expert who helps users build PCs conversationally."}
    #     ] + messages,
    #     temperature=0.7,
    # )
    response = client.chat.completions.create(
        model="meta-llama/llama-3-8b-instruct",
        messages=messages,
        temperature=0.7,
        extra_headers={
            "HTTP-Referer": "http://localhost:8501",
            "X-Title": "PC Builder App",
        },
    )
    return response.choices[0].message.content

# If last message is user → respond
if current_messages and current_messages[-1]["role"] == "user":
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            reply = generate_response(current_messages)
            st.markdown(reply)
            current_messages.append({"role": "assistant", "content": reply})

# -----------------------------
# CHAT INPUT
# -----------------------------
user_input = st.chat_input("Ask anything about your PC build...")

if user_input:
    current_messages.append({"role": "user", "content": user_input})
    st.rerun()

# =============================
# WHY THIS IS BETTER
# =============================
# - Each chat is isolated (like ChatGPT)
# - Maintains conversation memory per chat
# - Sidebar navigation between chats
# - Feels like real assistant, not one-shot tool
# =============================
