import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

st.set_page_config(
    page_title="Multi-LLM AI Hub",
    page_icon="✨",
    layout="centered"
)

# --- Session State Initialization ---
if "selected_llm" not in st.session_state:
    st.session_state.selected_llm = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# Map each visual card to an active Groq free-tier model ID
LLM_OPTIONS = {
    "ChatGPT": {
        "icon": "🟢",
        "model_id": "openai/gpt-oss-120b",
        "tagline": "OpenAI GPT-OSS 120B • Deep reasoning & structured answers",
        "system_prompt": "You are a helpful, articulate AI assistant modeled after ChatGPT."
    },
    "Gemini": {
        "icon": "🔵",
        "model_id": "qwen/qwen3.8-27b",
        "tagline": "Qwen 3.8 27B • Fast multimodal-style synthesis & brainstorming",
        "system_prompt": "You are a creative, clear, and well-structured AI assistant modeled after Gemini."
    },
    "Grok": {
        "icon": "⚡",
        "model_id": "openai/gpt-oss-20b",
        "tagline": "OpenAI GPT-OSS 20B • Ultra-fast, witty & direct replies",
        "system_prompt": "You are a sharp, witty, and direct AI assistant modeled after Grok."
    }
}

# ==========================================
# SCREEN 1: LLM SELECTION LANDING PAGE
# ==========================================
if st.session_state.selected_llm is None:
    st.title("✨ Choose Your AI Model")
    st.caption("Select an assistant below to launch your chat session.")
    st.write("")  # Spacing

    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.subheader("🟢 ChatGPT")
            st.write("Best for detailed explanations, coding, and step-by-step logic.")
            if st.button("Launch ChatGPT", key="btn_chatgpt", use_container_width=True, type="primary"):
                st.session_state.selected_llm = "ChatGPT"
                st.rerun()

    with col2:
        with st.container(border=True):
            st.subheader("🔵 Gemini")
            st.write("Best for creative ideation, summaries, and structured notes.")
            if st.button("Launch Gemini", key="btn_gemini", use_container_width=True, type="primary"):
                st.session_state.selected_llm = "Gemini"
                st.rerun()

    with col3:
        with st.container(border=True):
            st.subheader("⚡ Grok")
            st.write("Best for ultra-fast, punchy, and straight-to-the-point answers.")
            if st.button("Launch Grok", key="btn_grok", use_container_width=True, type="primary"):
                st.session_state.selected_llm = "Grok"
                st.rerun()

# ==========================================
# SCREEN 2: ACTIVE CHATBOT INTERFACE
# ==========================================
else:
    current_choice = st.session_state.selected_llm
    llm_config = LLM_OPTIONS[current_choice]

    # --- Left Sidebar (Switch LLM, Style, Temperature, Reset) ---
    with st.sidebar:
        st.header(f"{llm_config['icon']} {current_choice} Active")
        st.caption(llm_config["tagline"])

        if st.button("🔄 Switch AI Model", use_container_width=True):
            st.session_state.selected_llm = None
            st.session_state.messages = []
            st.rerun()

        st.divider()
        st.subheader("⚙️ Controls")
        persona = st.selectbox(
            "Assistant Tone",
            ["Default Style", "Python & AI Tutor", "Short & Direct", "Interview Prep Coach"]
        )
        temperature = st.slider("Creativity (Temperature)", 0.0, 1.0, 0.7, 0.1)

        st.divider()
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    # --- Main Chat Header ---
    st.title(f"{llm_config['icon']} {current_choice} Assistant")
    st.caption(llm_config["tagline"])

    # --- Suggestion Chips (Shown before the first message) ---
    starter_prompt = None
    if not st.session_state.messages:
        st.info("💡 Try one of these quick prompts or type your own message below:")
        chip1, chip2 = st.columns(2)
        with chip1:
            if st.button("🚀 Explain LangChain in 3 bullets", use_container_width=True):
                starter_prompt = "Explain how LangChain works in 3 simple bullet points."
        with chip2:
            if st.button("🐍 Write a clean Python function", use_container_width=True):
                starter_prompt = "Write a clean Python function to check if a string is a palindrome."

    # --- Display Existing Chat Messages ---
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # --- User Input & Model Response ---
    user_input = st.chat_input(f"Message {current_choice}...") or starter_prompt

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Combine base LLM personality with selected sidebar tone
        full_system_prompt = llm_config["system_prompt"]
        if persona != "Default Style":
            full_system_prompt += f" Adopt the role of a {persona}."

        llm = ChatGroq(
            model=llm_config["model_id"],
            temperature=temperature
        )

        conversation = [{"role": "system", "content": full_system_prompt}] + st.session_state.messages

        with st.chat_message("assistant"):
            with st.spinner(f"{current_choice} is thinking..."):
                response = llm.invoke(conversation)
                st.markdown(response.content)

        st.session_state.messages.append({"role": "assistant", "content": response.content})