import io
import json
from datetime import date
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image
from gtts import gTTS

st.set_page_config(page_title="AETHER AI", page_icon="✦", layout="centered")

# Rich Royal Burgundy Theme + Custom Logo + Crisp White Chat Text
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #3b0a18 0%, #24050e 100%);
        color: #fdf6f8;
    }
    section[data-testid="stSidebar"] {
        background-color: #21040d;
        border-right: 1px solid #5e1429;
    }
    .stChatMessage {
        background-color: #380917;
        border: 1px solid #69172e;
        border-radius: 14px;
        padding: 12px;
    }
    .stChatMessage p,
    .stChatMessage li,
    .stChatMessage span,
    .stChatMessage strong,
    .stChatMessage code,
    .stChatMessage h1,
    .stChatMessage h2,
    .stChatMessage h3 {
        color: #ffffff !important;
    }
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p {
        color: #fceef2 !important;
    }
    section[data-testid="stSidebar"] [data-testid="stAlert"] *,
    section[data-testid="stSidebar"] button *,
    [data-testid="stFileUploader"] *,
    section[data-testid="stSidebar"] input,
    section[data-testid="stSidebar"] select,
    [data-testid="stChatInput"] textarea {
        color: #000000 !important;
    }
    div[data-testid="stExpander"] {
        background-color: #450c1d;
        border: 1px solid #7d1d38;
        border-radius: 12px;
    }
    div[data-testid="stExpander"] * {
        color: #ffffff !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.image("aether_logo.png.jpg", use_container_width=True)
st.caption("Ask • Streak • Photo Solver • Quiz Battle • Flashcards • Planner • Voice Tutor • Cute Notes")

# Initialize Session States & Daily Study Streak
if "messages" not in st.session_state:
    st.session_state.messages = []
if "free_uses" not in st.session_state:
    st.session_state.free_uses = 0
if "is_vip" not in st.session_state:
    st.session_state.is_vip = False
if "streak_days" not in st.session_state:
    st.session_state.streak_days = 1
if "last_study_date" not in st.session_state:
    st.session_state.last_study_date = str(date.today())
if "last_topic" not in st.session_state:
    st.session_state.last_topic = ""
if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = []
if "flashcards" not in st.session_state:
    st.session_state.flashcards = []

# Update Daily Streak if user returns on a new day
today_str = str(date.today())
if st.session_state.last_study_date != today_str:
    st.session_state.streak_days += 1
    st.session_state.last_study_date = today_str

FREE_LIMIT = 3
UPI_FORM_URL = "https://google.com"

with st.sidebar:
    st.header("⚙️ AETHER Control")

    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
        st.success("✦ AETHER Cloud Connected")
    else:
        api_key = st.text_input("Google Gemini API Key", type="password")

    # 2. Study Streak Badge
    st.info(f"🔥 Study Streak: **{st.session_state.streak_days} Day(s)**")

    st.divider()
    st.subheader("👑 AETHER VIP Pass")

    valid_codes = st.secrets.get("VIP_CODES", ["AETHERVIP2026", "ROYALPASS199"])

    if st.session_state.is_vip:
        st.success("👑 VIP Unlimited Pro Active!")
    else:
        remaining = max(0, FREE_LIMIT - st.session_state.free_uses)
        st.info(f"Free Trials Left: {remaining} / {FREE_LIMIT}")
        vip_input = st.text_input("Have a VIP Code? Enter here:", type="password")
        if st.button("🔓 Unlock Unlimited VIP"):
            if vip_input.strip() in valid_codes:
                st.session_state.is_vip = True
                st.rerun()
            else:
                st.error("Invalid VIP code. Check your pass and try again!")

        st.markdown(f"👉 **[Get Unlimited VIP Pass (₹199)]({UPI_FORM_URL})**")
        st.caption(
            "VIP Unlocks: Unlimited AI • Photo Solver • Interactive Quiz Battle • Flip Flashcards • Study Planner • Cute Notes & Image Studio"
        )

    st.divider()
    # All 8 Modes Selector
    base_modes = [
        "1. 💬 Ask AETHER + Voice Tutor (Smart Memory)",
        "4. ⚔️ Interactive Quiz Battle",
        "5. 🗂️ Notes → Flip Flashcards",
        "6. 📅 Day-by-Day Study Planner",
    ]
    vip_modes = [
        "3. 📸 VIP: Photo Question Solver",
        "8a. 🎀 VIP: Cute Aesthetic Notes Maker",
        "8b. 🎨 VIP: AI Image Studio (Diagrams & Posters)",
        "🎓 VIP: All-Exam Master (Boards, JEE, NEET, CUET, UPSC)",
    ]
    available_modes = base_modes + vip_modes if st.session_state.is_vip else base_modes
    mode = st.selectbox("Choose Feature / Mode", available_modes)

    if not st.session_state.is_vip:
        st.caption("🔒 Unlock VIP to access Photo Solver, Cute Notes, Image Studio & unlimited trials!")

    voice_reply_enabled = st.checkbox("🔊 Read AETHER replies aloud", value=True)

    st.divider()
    st.subheader("📸 Upload Question / Notes Photo")
    uploaded_image = None
    if st.session_state.is_vip:
        uploaded_image = st.file_uploader(
            "Upload photo of question or handwritten notes", type=["png", "jpg", "jpeg"]
        )
        if uploaded_image:
            img = Image.open(uploaded_image)
            st.image(img, caption="Uploaded Photo", use_container_width=True)
    else:
        st.warning("🔒 Photo uploads (Photo Solver & Photo-to-Flashcards) require VIP!")

    st.divider()
    if st.button("🗑️ Clear Chat & Reset Tools"):
        st.session_state.messages = []
        st.session_state.quiz_data = []
        st.session_state.flashcards = []
        st.rerun()

    if st.session_state.messages:
        if st.session_state.is_vip:
            notes_text = "\n\n".join(
                [f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages]
            )
            st.download_button(
                "📥 Download Study Notes (VIP)",
                data=notes_text,
                file_name="AETHER_Study_Notes.txt",
                mime="text/plain",
            )
        else:
            st.caption("🔒 Unlock VIP to download offline study notes.")

    st.caption("Built by Gayatri • AETHER v4.0 Complete")

# Voice Tutor Memory Banner (Remembers last studied topic!)
if st.session_state.last_topic and not st.session_state.messages:
    st.info(
        f"🎙️ **Voice Tutor Memory:** Last time we worked on **{st.session_state.last_topic}** — want to continue or start a new chapter?"
    )

# Interactive Feature 4: Quiz Battle Panel (when active)
if "Quiz Battle" in mode:
    st.subheader("⚔️ Interactive Quiz Battle")
    col1, col2, col3 = st.columns(3)
    with col1:
        q_class = st.text_input("Class / Level", value="Class 9")
    with col2:
        q_subject = st.text_input("Subject", value="Science")
    with col3:
        q_chapter = st.text_input("Chapter / Topic", placeholder="e.g., Structure of Atom")

    if st.button("⚡ Start 5-Question Quiz Battle"):
        if not api_key:
            st.warning("Please configure your Google Gemini API Key first!")
        elif not st.session_state.is_vip and st.session_state.free_uses >= FREE_LIMIT:
            st.warning(f"🔒 Free limit reached! [Get Unlimited VIP Pass (₹199)]({UPI_FORM_URL})")
        elif not q_chapter.strip():
            st.warning("Please enter a Chapter or Topic first!")
        else:
            with st.spinner("Generating your 5-question Quiz Battle..."):
                try:
                    client = genai.Client(api_key=api_key)
                    quiz_prompt = (
                        f"Create 5 multiple-choice questions for {q_class}, Subject: {q_subject}, Chapter: {q_chapter}. "
                        f"Return ONLY valid JSON as a list of 5 objects, each with exact keys: "
                        f"'question' (string), 'options' (list of 4 strings), 'answer' (exact string matching one option), 'explanation' (short explanation string). "
                        f"Do not wrap in markdown backticks."
                    )
                    res = client.models.generate_content(
                        model="gemini-3.5-flash-lite", contents=quiz_prompt
                    )
                    raw_json = res.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                    st.session_state.quiz_data = json.loads(raw_json)
                    st.session_state.last_topic = f"{q_subject}: {q_chapter}"
                    if not st.session_state.is_vip:
                        st.session_state.free_uses += 1
                except Exception as e:
                    st.error(f"Could not generate quiz: {e}")

    if st.session_state.quiz_data:
        with st.form("quiz_battle_form"):
            user_answers = {}
            for i, item in enumerate(st.session_state.quiz_data):
                st.markdown(f"**Q{i+1}. {item['question']}**")
                user_answers[i] = st.radio(
                    f"Select answer for Q{i+1}:",
                    item["options"],
                    key=f"q_radio_{i}",
                    label_visibility="collapsed",
                )
            submitted_quiz = st.form_submit_button("🏆 Submit Quiz & See Score")

        if submitted_quiz:
            score = 0
            for i, item in enumerate(st.session_state.quiz_data):
                if user_answers[i] == item["answer"]:
                    score += 1
                    st.success(f"✅ Q{i+1}: Correct! ({item['answer']})")
                else:
                    st.error(
