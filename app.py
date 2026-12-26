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
UPI_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSfAnOPXSSc6eYRKSBICKprgJAJCNSUaR9uhVMrUDNB9A5lgMg/viewform?usp=header"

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
                    st.error(                        f"❌ Q{i+1}: You picked **{user_answers[i]}** | Correct: **{item['answer']}**\n\n💡 *Why:* {item['explanation']}"
                    )
            st.markdown(f"### 🎉 Final Battle Score: **{score} / {len(st.session_state.quiz_data)}**")

# Interactive Feature 5: Notes -> Flip Flashcards Panel (when active)
if "Flip Flashcards" in mode:
    st.subheader("🗂️ Notes → Interactive Flip Flashcards")
    notes_input = st.text_area(
        "Paste your notes here (or upload a photo of notes in the sidebar for VIP):",
        height=120,
        placeholder="Paste a paragraph from your textbook or notes...",
    )
    if st.button("✨ Generate Flip Flashcards"):
        if not api_key:
            st.warning("Please configure your Google Gemini API Key first!")
        elif not st.session_state.is_vip and st.session_state.free_uses >= FREE_LIMIT:
            st.warning(f"🔒 Free limit reached! [Get Unlimited VIP Pass (₹199)]({UPI_FORM_URL})")
        elif not notes_input.strip() and not uploaded_image:
            st.warning("Paste some notes or upload a notes photo first!")
        else:
            with st.spinner("Turning your notes into flip flashcards..."):
                try:
                    client = genai.Client(api_key=api_key)
                    fc_prompt = (
                        "Turn the provided study notes (text and/or image) into 6 concise revision flashcards. "
                        "Return ONLY valid JSON as a list of objects with exact keys 'front' (short question or term) and 'back' (crisp short answer). "
                        "Do not wrap in markdown backticks."
                    )
                    contents = []
                    if uploaded_image and st.session_state.is_vip:
                        contents.append(Image.open(uploaded_image))
                    contents.append(f"{fc_prompt}\n\nNotes:\n{notes_input}")
                    res = client.models.generate_content(
                        model="gemini-3.5-flash-lite", contents=contents
                    )
                    raw_fc = res.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                    st.session_state.flashcards = json.loads(raw_fc)
                    if not st.session_state.is_vip:
                        st.session_state.free_uses += 1
                except Exception as e:
                    st.error(f"Could not create flashcards: {e}")

    if st.session_state.flashcards:
        st.caption("Tap any card below to flip and reveal the short answer:")
        for idx, card in enumerate(st.session_state.flashcards):
            with st.expander(f"🃏 Card {idx+1} (Front): {card['front']}"):
                st.markdown(f"**✅ Answer (Back):** {card['back']}")

# Display Chat History (Messages, Generated Images & Voice Audio)
for idx, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("gen_image"):
            st.image(message["gen_image"], caption="✦ AETHER Image Studio", use_container_width=True)
            st.download_button(
                "⬇️ Download Image",
                data=message["gen_image"],
                file_name=f"AETHER_Visual_{idx}.png",
                mime="image/png",
                key=f"dl_img_{idx}",
            )
        if message.get("audio"):
            st.audio(message["audio"], format="audio/mp3")

# ChatGPT-Style Chat & Voice Input Bar at the Bottom
submission = st.chat_input(
    "Ask anything, describe your exam plan, type a topic for Cute Notes, or tap the mic...",
    accept_audio=True,
)

if submission:
    text_prompt = submission.text if getattr(submission, "text", None) else ""
    audio_file = submission.audio if getattr(submission, "audio", None) else None

    if not api_key:
        st.warning("Please configure your Google Gemini API Key first!")
    elif not st.session_state.is_vip and st.session_state.free_uses >= FREE_LIMIT:
        st.warning(
            f"🔒 You've used all **3 free trials**! Enter a **VIP Access Code** in the left sidebar or **[Get Unlimited VIP Pass (₹199)]({UPI_FORM_URL})**."
        )
    elif text_prompt or audio_file:
        with st.spinner("AETHER is thinking..."):
            try:
                client = genai.Client(api_key=api_key)

                # Transcribe voice message first if spoken
                if audio_file and not text_prompt:
                    audio_bytes = audio_file.getvalue()
                    transcribe_res = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=[
                            types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"),
                            "Transcribe the exact words spoken in this audio. Output ONLY the spoken text, nothing else.",
                        ],
                    )
                    spoken_text = (
                        transcribe_res.text
                        or "".join(
                            p.text
                            for p in transcribe_res.candidates[0].content.parts
                            if getattr(p, "text", None)
                        )
                    ).strip()
                    user_query = spoken_text if spoken_text else "Voice question"
                    user_display = f"🎙️ {user_query}"
                else:
                    user_query = text_prompt
                    user_display = text_prompt

                # Save last studied topic for Voice Tutor memory
                st.session_state.last_topic = user_query[:60]

                st.session_state.messages.append({"role": "user", "content": user_display})
                with st.chat_message("user"):
                    st.markdown(user_display)

                with st.chat_message("assistant"):
                    # 8b. VIP Image Studio (Diagrams, Posters & Flashcard Visuals)
                    if "Image Studio" in mode and st.session_state.is_vip:
                        img_result = client.models.generate_images(
                            model="imagen-3.0-generate-002",
                            prompt=f"Clean, aesthetic educational study diagram or visual poster: {user_query}",
                            config=types.GenerateImagesConfig(number_of_images=1),
                        )
                        gen_bytes = img_result.generated_images[0].image.image_bytes
                        reply = f"🎨 Here is your visual study diagram / poster for: **{user_query}**"
                        st.markdown(reply)
                        st.image(gen_bytes, caption="✦ AETHER Image Studio", use_container_width=True)
                        st.session_state.messages.append(
                            {
                                "role": "assistant",
                                "content": reply,
                                "gen_image": gen_bytes,
                            }
                        )
                    else:
                        mode_instructions = {
                            "1. 💬 Ask AETHER + Voice Tutor (Smart Memory)": "You are AETHER, a warm, friendly, super-smart teacher and AI assistant. Answer the student's question directly in simple language without repeating their question back, and end with a gentle encouraging follow-up question.",
                            "3. 📸 VIP: Photo Question Solver": "You are AETHER Photo Solver. Read the uploaded photo of the textbook, notebook, or exam question carefully and provide a clear, step-by-step solution in simple language.",
                            "4. ⚔️ Interactive Quiz Battle": "You are AETHER Quiz Tutor. Help the student understand concepts from their quiz clearly.",
                            "5. 🗂️ Notes → Flip Flashcards": "You are AETHER Revision Tutor. Summarize key points concisely.",
                            "6. 📅 Day-by-Day Study Planner": "You are AETHER Study Planner. Build a realistic, stress-free, day-by-day study schedule (Day 1, Day 2, Day 3...) tailored to the student's exam countdown, subjects, and daily study hours, including revision and rest buffers.",
                            "8a. 🎀 VIP: Cute Aesthetic Notes Maker": "You are AETHER Cute Notes Designer! Turn the topic into adorable, super-aesthetic, easy-to-share study notes with pretty headers, cute emojis (🌸, 🎀, ✦, 📌, 💡, ✨), highlighted key definitions, a 'Quick Summary Box', and a clever memory trick.",
                            "🎓 VIP: All-Exam Master (Boards, JEE, NEET, CUET, UPSC)": "You are AETHER All-Exam Master. Give exam-accurate explanations, 5 high-probability exam questions with step-by-step solutions, key formulas/facts, and topper tips.",
                        }

                        history_context = "\n".join(
                            [
                                f"{m['role']}: {m['content']}"
                                for m in st.session_state.messages[-6:]
                            ]
                        )
                        full_prompt = (
                            f"System Role: {mode_instructions[mode]}\n\n"
                            f"Conversation History:\n{history_context}\n\n"
                            f"Student Request: {user_query}\n\n"
                            f"Respond directly and clearly:"
                        )

                        contents = []
                        if uploaded_image and st.session_state.is_vip:
                            contents.append(Image.open(uploaded_image))
                        contents.append(full_prompt)

                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=contents,
                            config={"max_output_tokens": 2000},
                        )

                        reply = response.text or "".join(
                            p.text
                            for p in response.candidates[0].content.parts
                            if getattr(p, "text", None)
                        )
                        st.markdown(reply)

                        speech_bytes = None
                        if voice_reply_enabled and reply:
                            clean_speech = reply.replace("*", "").replace("#", "")[:1200]
                            tts = gTTS(text=clean_speech, lang="en")
                            fp = io.BytesIO()
                            tts.write_to_fp(fp)
                            speech_bytes = fp.getvalue()
                            st.audio(speech_bytes, format="audio/mp3")

                        st.session_state.messages.append(
                            {"role": "assistant", "content": reply, "audio": speech_bytes}
                        )

                    if not st.session_state.is_vip:
                        st.session_state.free_uses += 1
                        st.rerun()

            except Exception as e:
                st.error(f"Error: {e}")
