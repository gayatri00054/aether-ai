import io
import json
import tempfile
from datetime import date
import numpy as np
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS
from moviepy import ImageSequenceClip, AudioFileClip
from streamlit_cookies_controller import CookieController

st.set_page_config(page_title="AETHER AI", page_icon="✦", layout="centered")

cookies = CookieController()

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
    section[data-testid="stSidebar"] p,
    [data-testid="stWidgetLabel"] *,
    .stTextArea label,
    .stTextInput label,
    .stSelectbox label {
        color: #ffffff !important;
    }
    [data-testid="stAlert"] *,
    div[role="alert"] *,
    section[data-testid="stSidebar"] [data-testid="stAlert"] *,
    section[data-testid="stSidebar"] div[role="alert"] *,
    div[role="alert"] p,
    div[role="alert"] strong,
    button *,
    [data-testid="stFileUploader"] *,
    input,
    textarea,
    select,
    [data-baseweb="select"] * {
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
st.caption("Ask • Streak • Photo Solver • Quiz • Flashcards • Planner • Voice • Cute Notes • Song & Story Studio")

saved_uses = cookies.get("aether_free_uses")
saved_vip = cookies.get("aether_is_vip")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "free_uses" not in st.session_state:
    st.session_state.free_uses = int(saved_uses) if saved_uses is not None else 0
elif saved_uses is not None and int(saved_uses) > st.session_state.free_uses:
    st.session_state.free_uses = int(saved_uses)

if "is_vip" not in st.session_state:
    st.session_state.is_vip = (saved_vip == "true")
elif saved_vip == "true":
    st.session_state.is_vip = True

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

def record_free_use():
    st.session_state.free_uses += 1
    cookies.set("aether_free_uses", str(st.session_state.free_uses), max_age=60 * 60 * 24 * 365)

today_str = str(date.today())
if st.session_state.last_study_date != today_str:
    st.session_state.streak_days += 1
    st.session_state.last_study_date = today_str

FREE_LIMIT = 3
UPI_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSfAnOPXSSc6eYRKSBICKprgJAJCNSUaR9uhVMrUDNB9A5lgMg/viewform?usp=header"

with st.sidebar:
    st.header("⚙️ AETHER Control")

    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
        st.success("✦ AETHER Cloud Connected")
    else:
        api_key = st.text_input("Google Gemini API Key", type="password")

    st.info(f"🔥 Study Streak: **{st.session_state.streak_days} Day(s)**")

    st.divider()
    st.subheader("👑 AETHER VIP Pass")

    valid_codes = st.secrets.get("VIP_CODES", ["AETHERVIP2026", "ROYALPASS199", "FOUNDERGAYATRI"])

    if st.session_state.is_vip:
        st.success("👑 VIP Unlimited Pro Active!")
    else:
        remaining = max(0, FREE_LIMIT - st.session_state.free_uses)
        st.info(f"Free Trials Left: {remaining} / {FREE_LIMIT}")
        vip_input = st.text_input("Have a VIP Code? Enter here:", type="password")
        if st.button("🔓 Unlock Unlimited VIP"):
            if vip_input.strip() in valid_codes:
                st.session_state.is_vip = True
                cookies.set("aether_is_vip", "true", max_age=60 * 60 * 24 * 365)
                st.rerun()
            else:
                st.error("Invalid VIP code. Check your pass and try again!")

        st.markdown(f"👉 **[Get Unlimited VIP Pass (₹199)]({UPI_FORM_URL})**")

    st.divider()
    ALL_MODES = [
        "1. 💬 Ask AETHER + Voice Tutor (Smart Memory)",
        "4. ⚔️ Interactive Quiz Battle",
        "5. 🗂️ Notes → Flip Flashcards",
        "6. 📅 Day-by-Day Study Planner",
        "3. 📸 [VIP] Photo Question Solver",
        "8a. 🎀 [VIP] Cute Aesthetic Notes Maker",
        "8b. 🎨 [VIP] AI Image Studio (Diagrams & Posters)",
        "9. 🎵 [VIP] Study Notes → Genre Song Studio",
        "10. 🎬 [VIP] Notes → Character Story Video",
        "🎓 [VIP] All-Exam Master (Boards, JEE, NEET, CUET, UPSC)",
    ]
    mode = st.selectbox("Choose Feature / Mode (All 10 Tools)", ALL_MODES)

    voice_reply_enabled = st.checkbox("🔊 Read AETHER replies aloud", value=False)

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
        st.warning("🔒 Photo uploads require VIP Pass!")

    st.divider()
    if st.button("🗑️ Clear Chat & Reset Tools"):
        st.session_state.messages = []
        st.session_state.quiz_data = []
        st.session_state.flashcards = []
        st.rerun()

    if st.session_state.messages and st.session_state.is_vip:
        notes_text = "\n\n".join(
            [f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages]
        )
        st.download_button(
            "📥 Download Study Notes (VIP)",
            data=notes_text,
            file_name="AETHER_Study_Notes.txt",
            mime="text/plain",
        )

    st.caption("Built by Gayatri • AETHER v4.3 Complete")

if "[VIP]" in mode and not st.session_state.is_vip:
    st.warning(
        f"👑 **{mode}** is a VIP Pro Feature! Enter your VIP Code (`AETHERVIP2026`) in the left sidebar or **[Get Unlimited VIP Pass (₹199)]({UPI_FORM_URL})** to unlock!"
    )

if st.session_state.last_topic and not st.session_state.messages:
    st.info(
        f"🎙️ **Voice Tutor Memory:** Last time we worked on **{st.session_state.last_topic}** — want to continue or start a new chapter?"
    )

# Feature 4: Quiz Battle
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
                        f"'question' (string), 'options' (list of 4 strings), 'answer' (exact string matching one option), 'explanation' (detailed explanation string). "
                        f"Do not wrap in markdown backticks."
                    )
                    res = client.models.generate_content(
                        model="gemini-2.5-flash", contents=quiz_prompt
                    )
                    fence = chr(96) * 3
                    raw_json = res.text.strip().removeprefix(fence + "json").removeprefix(fence).removesuffix(fence).strip()
                    st.session_state.quiz_data = json.loads(raw_json)
                    st.session_state.last_topic = f"{q_subject}: {q_chapter}"
                    if not st.session_state.is_vip:
                        record_free_use()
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
