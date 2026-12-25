import streamlit as st
from google import genai
from PIL import Image

st.set_page_config(page_title="AETHER AI", page_icon="✦", layout="centered")

# Sleek Midnight-Royal Dark Theme (Mobile & Desktop Readable)
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #0b0d14 0%, #131726 100%);
        color: #f0f2f8;
    }
    section[data-testid="stSidebar"] {
        background-color: #0e111b;
        border-right: 1px solid #23283d;
    }
    .stChatMessage {
        background-color: #161b2c;
        border: 1px solid #262d47;
        border-radius: 14px;
        padding: 12px;
    }
    section[data-testid="stSidebar"] * {
        color: #f8fafc !important;
    }
    section[data-testid="stSidebar"] [data-testid="stAlert"] {
        background-color: #1a2238 !important;
        border: 1px solid #3b4973 !important;
    }
    section[data-testid="stSidebar"] button,
    section[data-testid="stSidebar"] [data-testid="stFileUploader"] section {
        background-color: #1e2640 !important;
        border: 1px solid #475685 !important;
    }
    section[data-testid="stSidebar"] input,
    section[data-testid="stSidebar"] select,
    [data-testid="stChatInput"] textarea {
        color: #0f172a !important;
        background-color: #ffffff !important;
    }
        section[data-testid="stSidebar"] [data-testid="stAlert"] * {
        color: #000000 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("✦ AETHER")
st.caption("Universal AI Assistant • Study, Research & Visual Question Solver")

# Initialize session states
if "messages" not in st.session_state:
    st.session_state.messages = []
if "free_uses" not in st.session_state:
    st.session_state.free_uses = 0
if "is_vip" not in st.session_state:
    st.session_state.is_vip = False

FREE_LIMIT = 3

with st.sidebar:
    st.header("⚙️ AETHER Control")

    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
        st.success("✦ AETHER Cloud Connected")
    else:
        api_key = st.text_input("Google Gemini API Key", type="password")

    st.divider()
    st.subheader("👑 AETHER VIP Pass")

    valid_codes = st.secrets.get("VIP_CODES", ["AETHERVIP2026", "ROYALPASS199"])

    if st.session_state.is_vip:
        st.success("👑 VIP Unlimited Access Active!")
    else:
        remaining = max(0, FREE_LIMIT - st.session_state.free_uses)
        st.info(f"Free Questions Left: {remaining} / {FREE_LIMIT}")
        vip_input = st.text_input("Have a VIP Code? Enter here:", type="password")
        if st.button("🔓 Unlock Unlimited VIP"):
            if vip_input.strip() in valid_codes:
                st.session_state.is_vip = True
                st.rerun()
            else:
                st.error("Invalid VIP code. Check your pass and try again!")

        st.markdown("👉 **[Get Unlimited VIP Pass (₹199)](https://payhip.com)**")

    st.divider()
    mode = st.selectbox(
        "Intelligence Mode",
        [
            "General AI Assistant (Chat & Search)",
            "Exam Answer Generator (3 & 5 Marks)",
            "Flashcards & Quick Revision",
            "5-Question Practice Quiz",
        ],
    )

    st.divider()
    st.subheader("📸 Photo Question Solver")
    uploaded_image = st.file_uploader(
        "Upload a photo of a question or notes", type=["png", "jpg", "jpeg"]
    )
    if uploaded_image:
        img = Image.open(uploaded_image)
        st.image(img, caption="Uploaded Question", use_container_width=True)

    st.divider()
    if st.button("🗑️ Clear Conversation"):
        st.session_state.messages = []
        st.rerun()

    if st.session_state.messages:
        notes_text = "\n\n".join(
            [f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages]
        )
        st.download_button(
            "📥 Download Study Notes",
            data=notes_text,
            file_name="AETHER_Study_Notes.txt",
            mime="text/plain",
        )

    st.caption("Built by Gayatri • AETHER v2.6 VIP")

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input box at the bottom
prompt = st.chat_input("Ask AETHER anything, paste notes, or ask about your uploaded photo...")

if prompt:
    if not api_key:
        st.warning("Please configure your Google Gemini API Key first!")
    elif not st.session_state.is_vip and st.session_state.free_uses >= FREE_LIMIT:
        st.warning(
            "🔒 You've used all **3 free questions**! Enter a **VIP Access Code** in the left sidebar (or grab an **AETHER VIP Pass for ₹199**) to unlock unlimited exam answers & photo solving."
        )
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        mode_instructions = {
            "General AI Assistant (Chat & Search)": "You are AETHER, a brilliant, helpful AI assistant for everyone. Answer clearly, accurately, and concisely.",
            "Exam Answer Generator (3 & 5 Marks)": "You are AETHER Exam Tutor. Turn the user's topic, notes, or uploaded question image into structured, high-scoring school exam answers (3-mark and 5-mark format with clear bullet points).",
            "Flashcards & Quick Revision": "You are AETHER Study Engine. Create crisp revision flashcards (Front: Key Term/Question | Back: Clear Short Answer) from the input or image.",
            "5-Question Practice Quiz": "You are AETHER Quiz Master. Create a 5-question multiple-choice quiz based on the topic or image, with a separated Answer Key at the bottom.",
        }

        with st.chat_message("assistant"):
            with st.spinner("AETHER is thinking..."):
                try:
                    client = genai.Client(api_key=api_key)

                    history_context = "\n".join(
                        [
                            f"{m['role']}: {m['content']}"
                            for m in st.session_state.messages[-6:]
                        ]
                    )
                    full_prompt = (
                        f"System Role: {mode_instructions[mode]}\n\n"
                        f"Conversation History:\n{history_context}\n\n"
                        f"Current Request: {prompt}"
                    )

                    if uploaded_image:
                        pil_img = Image.open(uploaded_image)
                        contents = [pil_img, full_prompt]
                    else:
                        contents = full_prompt

                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=contents,
                        config={"max_output_tokens": 1800},
                    )

                    reply = response.text or "".join(
                        p.text
                        for p in response.candidates[0].content.parts
                        if getattr(p, "text", None)
                    )
                    st.markdown(reply)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": reply}
                    )

                    if not st.session_state.is_vip:
                        st.session_state.free_uses += 1
                        st.rerun()

                except Exception as e:
                    st.error(f"Error: {e}")
