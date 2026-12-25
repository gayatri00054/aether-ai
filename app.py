import io
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image
from gtts import gTTS

st.set_page_config(page_title="AETHER AI", page_icon="✦", layout="centered")

# Rich Royal Burgundy Theme + Custom AETHER Logo Banner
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
    </style>
    """,
    unsafe_allow_html=True,
)

st.image("aether_logo.png.jpg", use_container_width=True)

st.caption("Universal AI Intelligence • All Exams, Voice Chat, Cute Notes & Image Studio")

# Initialize session states
if "messages" not in st.session_state:
    st.session_state.messages = []
if "free_uses" not in st.session_state:
    st.session_state.free_uses = 0
if "is_vip" not in st.session_state:
    st.session_state.is_vip = False
if "last_audio_bytes" not in st.session_state:
    st.session_state.last_audio_bytes = None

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
        st.success("👑 VIP Unlimited Ultra Active!")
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

        st.markdown("👉 **[Get Unlimited VIP Pass (₹199)](https://docs.google.com/forms/d/e/1FAIpQLSfAnOPXSSc6eYRKSBICKprgJAJCNSUaR9uhVMrUDNB9A5lgMg/viewform?usp=header)**")

        st.caption(
            "VIP Unlocks: Unlimited AI • All-Exam Predictor • AI Image Generator • Cute Aesthetic Notes • Photo Solver"
        )

    st.divider()
    # Intelligence Modes (VIP unlocks Universal Exam Master, Cute Notes, and AI Image Generation!)
    base_modes = [
        "General AI Assistant (Chat & Search)",
        "Exam Answer Generator (3 & 5 Marks)",
        "Flashcards & Quick Revision",
        "5-Question Practice Quiz",
    ]
    vip_modes = [
        "🎓 VIP: Universal Exam Master (Boards, JEE, NEET, CUET, UPSC, College)",
        "🎀 VIP: Cute Aesthetic Study Notes & Mind-Map",
        "🎨 VIP: AI Image Generator Studio",
    ]
    available_modes = base_modes + vip_modes if st.session_state.is_vip else base_modes
    mode = st.selectbox("Intelligence Mode", available_modes)

    exam_level = "General / School"
    if "Universal Exam Master" in mode:
        exam_level = st.selectbox(
            "Target Exam",
            [
                "School & Board Exams (Class 6–12)",
                "JEE / NEET (Concept + Numericals)",
                "CUET / University & College Exams",
                "UPSC / SSC / Government Competitive Exams",
                "Olympiads & Scholarship Tests",
            ],
        )

    if not st.session_state.is_vip:
        st.caption("🔒 Upgrade to VIP for All-Exam Master, Cute Notes & AI Image Generation!")

    st.divider()
    st.subheader("🎙️ Voice Chat (All Users)")
    voice_reply_enabled = st.checkbox("🔊 Read AETHER replies aloud", value=True)

    st.divider()
    st.subheader("📸 Photo Question Solver (VIP)")
    uploaded_image = None
    if st.session_state.is_vip:
        uploaded_image = st.file_uploader(
            "Upload a photo of any exam question or notes", type=["png", "jpg", "jpeg"]
        )
        if uploaded_image:
            img = Image.open(uploaded_image)
            st.image(img, caption="Uploaded Question", use_container_width=True)
    else:
        st.warning("🔒 Photo Question Solver is a VIP-exclusive feature!")

    st.divider()
    if st.button("🗑️ Clear Conversation"):
        st.session_state.messages = []
        st.rerun()

    if st.session_state.messages:
        if st.session_state.is_vip:
            notes_text = "\n\n".join(
                [f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages]
            )
            st.download_button(
                "📥 Download Cute Notes (VIP)",
                data=notes_text,
                file_name="AETHER_Cute_Study_Notes.txt",
                mime="text/plain",
            )
        else:
            st.caption("🔒 Unlock VIP to download offline study notes.")

    st.caption("Built by Gayatri • AETHER v3.5 Ultra")

# Display previous messages, generated images & audio players
for idx, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("gen_image"):
            st.image(message["gen_image"], caption="✦ AETHER Generated Image", use_container_width=True)
            st.download_button(
                "⬇️ Download Image",
                data=message["gen_image"],
                file_name=f"AETHER_Art_{idx}.png",
                mime="image/png",
                key=f"dl_img_{idx}",
            )
        if message.get("audio"):
            st.audio(message["audio"], format="audio/mp3")
# Native ChatGPT-style Chat Bar with Built-in Live Microphone & Waveform!
submission = st.chat_input(
    "Ask AETHER anything, prep for any exam, or tap the mic to speak...",
    accept_audio=True,
)

if submission:
    text_prompt = submission.text if getattr(submission, "text", None) else ""
    audio_file = submission.audio if getattr(submission, "audio", None) else None

    if not api_key:
        st.warning("Please configure your Google Gemini API Key first!")
    elif not st.session_state.is_vip and st.session_state.free_uses >= FREE_LIMIT:
        st.warning(
            "🔒 You've used all **3 free trials**! Enter a **VIP Access Code** in the left sidebar (or grab an **AETHER VIP Pass for ₹199**) to unlock unlimited AI, All-Exam Prep, Cute Notes, Photo Solving & Image Generation."
        )
    elif text_prompt or audio_file:
        with st.spinner("AETHER is listening & thinking..."):
            try:
                client = genai.Client(api_key=api_key)

                # Step 1: Transcribe voice message first so it appears in your chat bubble!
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

                # Show your typed OR spoken question in the dashboard!
                st.session_state.messages.append({"role": "user", "content": user_display})
                with st.chat_message("user"):
                    st.markdown(user_display)

                # Step 2: Generate AETHER's direct answer (or image)
                with st.chat_message("assistant"):
                    if mode == "🎨 VIP: AI Image Generator Studio" and st.session_state.is_vip:
                        img_result = client.models.generate_images(
                            model="imagen-3.0-generate-002",
                            prompt=user_query,
                            config=types.GenerateImagesConfig(number_of_images=1),
                        )
                        gen_bytes = img_result.generated_images[0].image.image_bytes
                        reply = f"✨ Here is your generated image for: **{user_query}**"
                        st.markdown(reply)
                        st.image(gen_bytes, caption="✦ AETHER Generated Image", use_container_width=True)
                        st.session_state.messages.append(
                            {
                                "role": "assistant",
                                "content": reply,
                                "gen_image": gen_bytes,
                            }
                        )
                    else:
                        mode_instructions = {
                            "General AI Assistant (Chat & Search)": "You are AETHER, a brilliant, ultra-smart AI assistant. Answer the user's question directly and helpfully without repeating their question back.",
                            "Exam Answer Generator (3 & 5 Marks)": "You are AETHER Exam Tutor. Turn the user's topic, notes, or uploaded image into structured, high-scoring exam answers (3-mark and 5-mark format with clear bullet points).",
                            "Flashcards & Quick Revision": "You are AETHER Study Engine. Create crisp revision flashcards (Front: Key Term/Question | Back: Clear Short Answer).",
                            "5-Question Practice Quiz": "You are AETHER Quiz Master. Create a 5-question multiple-choice quiz with a separated Answer Key at the bottom.",
                            "🎓 VIP: Universal Exam Master (Boards, JEE, NEET, CUET, UPSC, College)": f"You are AETHER Universal Exam Master specializing in {exam_level}. Provide ultra-smart, exam-accurate explanations, 5 high-probability exam questions with step-by-step solutions, key formulas/facts, and topper tips.",
                            "🎀 VIP: Cute Aesthetic Study Notes & Mind-Map": "You are AETHER Cute Notes Designer! Format the topic into super-aesthetic, adorable, structured study notes using clean headers, cute bullet icons (✦, 🎀, 📌, 💡, 🌸), a 'Quick Summary Box', 'Topper Memory Tricks', and a neat branching text Mind-Map.",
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
                            f"User Question: {user_query}\n\n"
                            f"Answer the User Question directly:"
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

                    