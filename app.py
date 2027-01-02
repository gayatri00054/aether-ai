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

THEMES = {
    "01. Soft Girl 💕": {"c1": "#FFD6E0", "c2": "#FFC1CC", "c3": "#FFB6C1", "c4": "#F8EDE7", "c5": "#FFF6F8", "text": "#592B37", "dark": False},
    "02. Sage Dreams 🌿": {"c1": "#DCE5D4", "c2": "#B7C9B0", "c3": "#A3B18A", "c4": "#6B8E6E", "c5": "#EDEAE0", "text": "#263B29", "dark": False},
    "03. Warm Neutrals 🤎": {"c1": "#F5E6D3", "c2": "#E8D5C4", "c3": "#D6B89E", "c4": "#B38B6D", "c5": "#8B6B4D", "text": "#3D2B1F", "dark": False},
    "04. Ocean Breeze 🌊": {"c1": "#D0F0F7", "c2": "#A8E0E9", "c3": "#7EC8E3", "c4": "#4FA3B7", "c5": "#E6F6F8", "text": "#1A434E", "dark": False},
    "05. Lilac Haze 🌸": {"c1": "#E6E6FA", "c2": "#D8B4FE", "c3": "#C8A2C8", "c4": "#A78BC5", "c5": "#F2EEFF", "text": "#3A2654", "dark": False},
    "06. Sunset Glow 🌅": {"c1": "#FFD3B6", "c2": "#FFB7A3", "c3": "#FF8C66", "c4": "#FFB347", "c5": "#FFF1D0", "text": "#572A18", "dark": False},
    "07. Modern Minimal 🤍": {"c1": "#F7F7F7", "c2": "#E6E6E6", "c3": "#CFCFCF", "c4": "#A6A6A6", "c5": "#333333", "text": "#222222", "dark": False},
    "08. Boho Vibes 🍂": {"c1": "#EADBC8", "c2": "#D4A373", "c3": "#B76E4D", "c4": "#7A5E45", "c5": "#F5ECE2", "text": "#3E2A1C", "dark": False},
    "09. Blue Hour 🌌": {"c1": "#E6ECF5", "c2": "#B7C6E6", "c3": "#6D8DBF", "c4": "#3D5A80", "c5": "#1B263B", "text": "#1B263B", "dark": False},
    "10. Rose Garden 🌹": {"c1": "#FFE4E1", "c2": "#FFB6C1", "c3": "#E57373", "c4": "#B94F6F", "c5": "#6E2C3D", "text": "#4D1927", "dark": False},
    "11. Matcha Latte 🍵": {"c1": "#EAF4EA", "c2": "#CDE7CD", "c3": "#9ACD9A", "c4": "#6FAF6F", "c5": "#8B5E3C", "text": "#234223", "dark": False},
    "12. Midnight Luxe ✨": {"c1": "#0D1321", "c2": "#1D1B2F", "c3": "#3A2F4F", "c4": "#D4AF37", "c5": "#F5E6C8", "text": "#F5E6C8", "dark": True},
    "🍷 Velvet Burgundy": {"c1": "#24050e", "c2": "#3b0a18", "c3": "#69172e", "c4": "#f5d696", "c5": "#fdf6f8", "text": "#fdf6f8", "dark": True},
}

if "selected_theme" not in st.session_state:
    st.session_state.selected_theme = "01. Soft Girl 💕"

t = THEMES[st.session_state.selected_theme]
t["bg"] = t["c1"] if t["dark"] else t["c5"]
t["card"] = t["c2"] if t["dark"] else t["c1"]
t["chat"] = t["c2"] if t["dark"] else "#ffffff"
t["border"] = t["c3"]
t["accent"] = t["c4"]
t["logo_stroke"] = t["c4"] if t["dark"] else t["text"]

st.markdown(f"""
<style>
    .stApp {{ background: {t['bg']}; color: {t['text']}; }}
    section[data-testid="stSidebar"] {{ background-color: {t['card']}; border-right: 1px solid {t['border']}; }}
    .stChatMessage {{ background-color: {t['chat']}; border: 1px solid {t['border']}; border-radius: 14px; padding: 12px; }}
    .stChatMessage p, .stChatMessage li, .stChatMessage span, .stChatMessage strong, .stChatMessage code, .stChatMessage h1, .stChatMessage h2, h1, h2, h3, label, p, span {{ color: {t['text']} !important; }}
    [data-testid="stNotification"], [data-testid="stNotification"] *,
    [data-testid="stAlert"], [data-testid="stAlert"] *,
    div[role="alert"], div[role="alert"] * {{ color: #111111 !important; }}
    input, textarea, select, [data-baseweb="select"] * {{ color: #000000 !important; }}
    .stButton > button, .stButton > button * {{
        background-color: {t['c3']} !important;
        color: {'#ffffff' if t['dark'] else '#1f1a1d'} !important;
        border-radius: 14px;
        font-weight: 700;
    }}
        .light-card, .light-card *, .star-hero-box *, .kawaii-tape-pill *, .washi-card *, .week-strip-card * {{
        color: #2b2124 !important;
    }}

</style>
""", unsafe_allow_html=True)
FONT_STYLES = {
    "✨ Classic Editorial (Playfair)": {"family": "'Playfair Display', Georgia, serif", "url": "Playfair+Display:ital,wght@0,600;0,800;1,600"},
    "✒️ Romantic Calligraphy (Dancing Script)": {"family": "'Dancing Script', cursive", "url": "Dancing+Script:wght@600;700"},
    "🫧 Cute Bubble (Fredoka)": {"family": "'Fredoka', sans-serif", "url": "Fredoka:wght@500;600;700"},
    "🧱 Bold Modern Block (Space Grotesk)": {"family": "'Space Grotesk', sans-serif", "url": "Space+Grotesk:wght@500;700"},
    "🧸 Cozy Rounded (Quicksand)": {"family": "'Quicksand', sans-serif", "url": "Quicksand:wght@600;700"},
    "⌨️ Vintage Typewriter (Courier Prime)": {"family": "'Courier Prime', monospace", "url": "Courier+Prime:wght@400;700"},
}

if "selected_font" not in st.session_state:
    st.session_state.selected_font = "✨ Classic Editorial (Playfair)"

f_cfg = FONT_STYLES[st.session_state.selected_font]
st.markdown(f"""
<link href="https://fonts.googleapis.com/css2?family={f_cfg['url']}&display=swap" rel="stylesheet">
<style>
    html, body, [class*="css"], .stApp, h1, h2, h3, p, span, div, button, label {{
        font-family: {f_cfg['family']} !important;
    }}
</style>
""", unsafe_allow_html=True)

st.markdown(f"""
<div style="display:flex; align-items:center; justify-content:center; gap:18px; padding:22px 16px; margin-bottom:12px; border-radius:18px; background:{t['card']}; border:1px solid {t['border']};">
    <svg width="64" height="64" viewBox="0 0 100 100" fill="none" xmlns="http://w3.org">
        <ellipse cx="50" cy="50" rx="42" ry="18" transform="rotate(-45 50 50)" stroke="{t['logo_stroke']}" stroke-width="5"/>
        <ellipse cx="50" cy="50" rx="42" ry="18" transform="rotate(45 50 50)" stroke="{t['logo_stroke']}" stroke-width="5"/>
        <circle cx="50" cy="50" r="5" fill="{t['accent']}"/>
    </svg>
    <span style="font-family:'Georgia', serif; font-style:italic; font-size:44px; font-weight:bold; letter-spacing:4px; color:{t['text']};">
        AETHER
    </span>
</div>
""", unsafe_allow_html=True)

 
# --- STUDENT WELCOME & LOGIN GATE ---
saved_user_name = cookies.get("aether_user_name")
saved_user_email = cookies.get("aether_user_email")

if not st.session_state.get("user_name"):
    st.session_state.user_name = saved_user_name if saved_user_name else ""
if "user_email" not in st.session_state:
    st.session_state.user_email = saved_user_email if saved_user_email else ""

if not st.session_state.user_name:
    st.markdown("### ✦ Sign In to Your AI Study Studio")
    with st.form("aether_login_form"):
        login_name = st.text_input("Your Name *", placeholder="e.g., Gayatri")
        login_email = st.text_input("Email Address *", placeholder="e.g., student@gmail.com")
        login_grade = st.selectbox(
            "Class / Target Exam",
            ["Class 8", "Class 9", "Class 10", "Class 11", "Class 12", "JEE / NEET / CUET", "College / UPSC"],
        )
        login_vip = st.text_input("VIP Access Code (Optional)", type="password", placeholder="Leave blank for 3 Free Trials")
        enter_btn = st.form_submit_button("🚀 Enter AETHER AI")

    if enter_btn:
        if not login_name.strip() or "@" not in login_email:
            st.error("Please enter your Name and a valid Email Address to continue!")
        else:
            st.session_state.user_name = login_name.strip()
            st.session_state.user_email = login_email.strip()
            st.session_state.last_topic = f"{login_grade} Studies"
            cookies.set("aether_user_name", st.session_state.user_name, max_age=60 * 60 * 24 * 365)
            cookies.set("aether_user_email", st.session_state.user_email, max_age=60 * 60 * 24 * 365)
            valid_codes = st.secrets.get("VIP_CODES", ["AETHERVIP2026", "ROYALPASS199", "FOUNDERGAYATRI"])
            if login_vip.strip() in valid_codes:
                st.session_state.is_vip = True
                cookies.set("aether_is_vip", "true", max_age=60 * 60 * 24 * 365)
            st.rerun()
    st.stop()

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
FEATURE_LIMITS = {
    "photo": 10,
    "flashcards": 5,
    "cute_notes": 5,
    "quiz": 5,
}

today_str = str(date.today())
if st.session_state.get("usage_date") != today_str:
    st.session_state.usage_date = today_str
    st.session_state.feature_usage = {"photo": 0, "flashcards": 0, "cute_notes": 0, "quiz": 0}
if "feature_usage" not in st.session_state:
    st.session_state.feature_usage = {"photo": 0, "flashcards": 0, "cute_notes": 0, "quiz": 0}

def can_use_feature(feature_key, label, is_vip):
    if is_vip:
        return True
    used = st.session_state.feature_usage.get(feature_key, 0)
    limit = FEATURE_LIMITS[feature_key]
    if used >= limit:
        st.warning(f"✨ You've used all **{limit}/{limit}** free **{label}** runs today! Unlock **AETHER VIP Pass** for unlimited access, or come back tomorrow.")
        return False
    return True

def record_feature_use(feature_key):
    st.session_state.feature_usage[feature_key] = st.session_state.feature_usage.get(feature_key, 0) + 1

if st.session_state.last_study_date != today_str:
    st.session_state.streak_days += 1
    st.session_state.last_study_date = today_str

UPI_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSfAnOPXSSc6eYRKSBICKprgJAJCNSUaR9uhVMrUDNB9A5lgMg/viewform?usp=header"

with st.sidebar:
    if "nav_page" not in st.session_state:
             st.session_state.nav_page = "🏠 Home"

    # Kawaii Washi-Tape Header Strip (Changes color dynamically with theme!)
    st.markdown(f"""
    <div style="
        background: linear-gradient(90deg, {t['c2']} 0%, {t['c3']} 100%);
        border: 2px dashed rgba(255,255,255,0.85);
        border-radius: 999px;
        padding: 12px 18px;
        margin-bottom: 16px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.06);
    ">
        <span style="font-family:'Georgia', serif; font-style:italic; font-weight:800; font-size:18px; letter-spacing:2px; color:#2b2124 !important;">
            ✦ AETHER TAPE ✦
        </span>
    </div>
    """, unsafe_allow_html=True)

    # Style sidebar buttons to look like long rounded Washi-Tape strips# 
    st.markdown(f"""
    <style>
    section[data-testid="stSidebar"] .stButton > button {{
        border-radius: 999px !important;
        padding: 12px 20px !important;
        margin-bottom: 6px !important;
        border: 2px dashed rgba(255, 255, 255, 0.85) !important;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.05) !important;
        font-size: 15px !important;
        font-weight: 700 !important;
        transition: transform 0.15s ease !important;
    }}
    section[data-testid="stSidebar"] .stButton > button:hover {{
        transform: scale(1.02) !important;
    }}
    </style>
    """, unsafe_allow_html=True)

    # 4 Rounded Washi-Tape Navigation Pills
    menu_items = [
        ("🏠 Home", t["c1"]),
        ("✦ AI Studio", t["c2"]),
        ("📓 Notes", t["c3"]),
        ("📔 Diary", t["c4"]),
        ("🎀 Stickers", t["c1"]),
        ("🌍 AETHER World", t["c2"]),
        ("⚙️ Settings", t["c3"]),
    ]


    for label, tape_color in menu_items:
        is_active = (st.session_state.nav_page == label)
        display_label = f"🎀 {label} ✦" if is_active else label
        if st.button(display_label, key=f"nav_{label}", use_container_width=True):
            st.session_state.nav_page = label
            st.rerun()

    nav_page = st.session_state.nav_page
    st.divider()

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
        u = st.session_state.feature_usage
        st.info(
            f"**Today's Free Credits:**\n\n"
            f"• 💬 Chat & 📅 Planner: **Unlimited**\n"
            f"• 📸 Photo Solver: **{10 - u['photo']}/10**\n"
            f"• 🗂️ Flashcards: **{5 - u['flashcards']}/5**\n"
            f"• 🎀 Cute Notes: **{5 - u['cute_notes']}/5**\n"
            f"• ⚔️ Quiz Battle: **{5 - u['quiz']}/5**"
        )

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
import datetime

# --- INITIALIZE DASHBOARD & WORLD STATE ---
if "study_blocks_done" not in st.session_state:
    st.session_state.study_blocks_done = 0
if "study_blocks_total" not in st.session_state:
    st.session_state.study_blocks_total = 4
if "upcoming_exams" not in st.session_state:
    st.session_state.upcoming_exams = []
if "total_blocks_ever" not in st.session_state:
    st.session_state.total_blocks_ever = 0
if "companion_name" not in st.session_state:
    st.session_state.companion_name = "Mochi"
if "companion_type" not in st.session_state:
    st.session_state.companion_type = "🐶 Starry Puppy"

username = st.session_state.get("user_name", "scholar")
today = datetime.date.today()
done = st.session_state.study_blocks_done
total = st.session_state.study_blocks_total
pct = int((done / total) * 100) if total > 0 else 0
exams_count = len(st.session_state.upcoming_exams)

# =========================================================
# PAGE 1: SETTINGS & 12 VISUAL 5-SWATCH PALETTES
# =========================================================
if nav_page == "⚙️ Settings":
    st.markdown("## ⚙️ Studio Settings & Colour Palettes")
    new_name = st.text_input("✨ Your Display Handle (@username)", value=username)
    if st.button("Save Handle"):
        st.session_state.user_name = new_name.strip() or "scholar"
        st.success(f"Updated handle to @{st.session_state.user_name}!")
    st.divider()
    st.markdown("### ✒️ Typography & Font Style")
    st.write("Select a font aesthetic to update the entire Aether AI workspace!")

    font_options = list(FONT_STYLES.keys())
    current_index = font_options.index(st.session_state.selected_font)

    chosen_font = st.selectbox(
        "Choose your font:",
        options=font_options,
        index=current_index
    )

    if chosen_font != st.session_state.selected_font:
        st.session_state.selected_font = chosen_font
        st.rerun()


    st.divider()
    st.markdown("### 🎨 Aesthetic Colour Palettes")
    st.write("Choose a palette to automatically recolor your dashboard, mascot cards, and washi-tape sidebar!")

    cols = st.columns(2)
    for idx, (theme_name, pal) in enumerate(THEMES.items()):
        with cols[idx % 2]:
            swatches = "".join([
                f'<div style="flex:1; height:38px; background:{pal[k]}; border-radius:8px; border:1px solid rgba(0,0,0,0.08);"></div>'
                for k in ["c1", "c2", "c3", "c4", "c5"]
            ])
            border_style = f"2.5px solid {pal['c3']}" if st.session_state.selected_theme == theme_name else "1.5px solid #e5e5e5"
            st.markdown(
                f'<div class="light-card" style="background:#ffffff; border-radius:16px; padding:14px; margin-bottom:8px; border:{border_style};">'
                f'<div style="font-weight:700; font-size:14px; color:#222222 !important; margin-bottom:8px;">{theme_name}</div>'
                f'<div style="display:flex; gap:6px;">{swatches}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            if st.button(f"Apply {theme_name}", key=f"theme_btn_{idx}", use_container_width=True):
                st.session_state.selected_theme = theme_name
                st.rerun()
    st.divider()
    st.markdown("### 🚪 Account Session")
    if st.button("Log Out of This Device", use_container_width=True):
        cookies.remove("aether_user_name")
        cookies.remove("aether_user_email")
        st.session_state.user_name = ""
        st.session_state.user_email = ""
        st.rerun()

    st.stop()

import streamlit.components.v1 as components

# =========================================================
# STICKER VAULT & STATE INITIALIZATION
# =========================================================
ALL_STICKERS = [
    {"id": "s1", "cat": "🐰 Cozy Bunnies", "emoji": "🐰🥕", "label": "Carrot Bunny", "req_streak": 1},
    {"id": "s2", "cat": "🐰 Cozy Bunnies", "emoji": "🐰💤", "label": "Sleepy Cloud Bunny", "req_streak": 1},
    {"id": "s3", "cat": "🐶 Cloud Puppies", "emoji": "🐶💖", "label": "Heart Hug Puppy", "req_streak": 1},
    {"id": "s4", "cat": "🎀 Sweet Ribbons", "emoji": "🎀🍓", "label": "Strawberry Ribbon", "req_streak": 1},
    {"id": "s5", "cat": "🎓 Chibi Scholars", "emoji": "👧⭐", "label": "Starry Eyes Scholar", "req_streak": 1},
    {"id": "s6", "cat": "🐰 Cozy Bunnies", "emoji": "🐰🧋", "label": "Boba Tea Bunny", "req_streak": 2},
    {"id": "s7", "cat": "🐶 Cloud Puppies", "emoji": "🐶☁️", "label": "Flying Cloud Puppy", "req_streak": 2},
    {"id": "s8", "cat": "🖤 Pastel Goth", "emoji": "🐱💜", "label": "Lilac Skull Kitty", "req_streak": 3},
    {"id": "s9", "cat": "🎀 Sweet Ribbons", "emoji": "💌🌸", "label": "Love Letter Envelope", "req_streak": 3},
    {"id": "s10", "cat": "🎓 Chibi Scholars", "emoji": "😎✨", "label": "Cool Shades Scholar", "req_streak": 4},
    {"id": "s11", "cat": "🖤 Pastel Goth", "emoji": "🍒🎀", "label": "Ribbon Cherries", "req_streak": 5},
    {"id": "s12", "cat": "🐶 Cloud Puppies", "emoji": "🐶🎈", "label": "Pastel Balloon Puppy", "req_streak": 6},
]

unlocked_stickers = [s for s in ALL_STICKERS if st.session_state.streak_days >= s["req_streak"]]

if "notebook_pages" not in st.session_state:
    st.session_state.notebook_pages = [{"title": "Page 1 — Study Notes", "text": "", "ink": "#3d2c2e", "stickies": [], "stickers": []}]
if "diary_entries" not in st.session_state:
    st.session_state.diary_entries = []
if "my_aims" not in st.session_state:
    st.session_state.my_aims = "✦ Stay consistent every day\n✦ Build AETHER into a global student sanctuary"
if "world_chat" not in st.session_state:
    st.session_state.world_chat = [
        {"sender": "Aiko (Tokyo)", "msg": "Studying physics by the Shibuya window! ☕📚"},
        {"sender": "Lucas (Paris)", "msg": "Rainy afternoon in Montmartre—good luck everyone! 🥐🌧️"},
    ]

# =========================================================
# PAGE: INFINITE GINGHAM NOTEBOOK + COLORED PENS + STICKIES
# =========================================================
if nav_page == "📓 Notes":
    st.markdown("## 📓 AETHER Infinite Gingham Notebook")
    p_idx = st.selectbox("📖 Select or Switch Page", range(len(st.session_state.notebook_pages)), format_func=lambda i: st.session_state.notebook_pages[i]["title"])
    if st.button("➕ Add New Infinite Page"):
        new_num = len(st.session_state.notebook_pages) + 1
        st.session_state.notebook_pages.append({"title": f"Page {new_num} — Study Notes", "text": "", "ink": "#3d2c2e", "stickies": [], "stickers": []})
        st.rerun()

    page = st.session_state.notebook_pages[p_idx]

    c_pen, c_sticky, c_stk = st.columns([1.2, 1.4, 1.4])
    with c_pen:
        PEN_INKS = {
            "🖋️ Espresso Ink": "#3d2c2e",
            "🌸 Berry Pink Ink": "#c2255c",
            "🪻 Royal Lavender Ink": "#5f3dc4",
            "🌿 Forest Matcha Ink": "#2b8a3e",
            "🌊 Ocean Blue Ink": "#1864ab",
        }
        pen_choice = st.selectbox("✒️ Pen Ink Color", list(PEN_INKS.keys()))
        page["ink"] = PEN_INKS[pen_choice]
    with c_sticky:
        sticky_txt = st.text_input("🗒️ Add Sticky Note", placeholder="Quick formula or reminder...")
        sticky_col = st.selectbox("Sticky Color", ["#fff3bf (Butter)", "#ffd6e0 (Sakura)", "#d0f0f7 (Sky)", "#e6e6fa (Lilac)"])
        if st.button("📌 Pin Sticky") and sticky_txt.strip():
            page["stickies"].append({"text": sticky_txt.strip(), "color": sticky_col.split()[0]})
            st.rerun()
    with c_stk:
        stk_choice = st.selectbox("🎀 Place Sticker", [f"{s['emoji']} {s['label']}" for s in unlocked_stickers])
        if st.button("✨ Stick onto Page"):
            page["stickers"].append(stk_choice)
            st.rerun()

    stickies_html = "".join([
        f'<div style="display:inline-block; background:{st_item["color"]}; color:#2b2124 !important; padding:12px 16px; border-radius:6px 6px 18px 6px; margin:6px; box-shadow:2px 4px 10px rgba(0,0,0,0.08); font-size:14px; font-weight:600; transform:rotate(-1deg);">📌 {st_item["text"]}</div>'
        for st_item in page["stickies"]
    ])
    stickers_html = "".join([
        f'<span style="display:inline-block; background:#ffffff; border:2px dashed {t["c3"]}; border-radius:999px; padding:6px 14px; margin:4px; font-size:20px;">{st_badge}</span>'
        for st_badge in page["stickers"]
    ])

    st.markdown(
        f'<div style="background-color:{t["c1"]}; background-image:linear-gradient(90deg, rgba(255,255,255,0.45) 50%, transparent 50%), linear-gradient(rgba(255,255,255,0.45) 50%, transparent 50%); background-size:26px 26px; padding:22px; border-radius:24px; border:2px solid {t["c3"]}; margin-top:10px;">'
        f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">'
        f'<span style="background:#ffffff; border:2px solid {t["c3"]}; border-radius:12px; padding:6px 14px; font-weight:700; color:#2b2124 !important;">🐰📖 {page["title"]}</span>'
        f'<span style="background:#ffffff; border:2px solid {t["c3"]}; border-radius:12px; padding:6px 14px; font-size:13px; color:#2b2124 !important;">Date: {today.strftime("%d %b %Y")}</span>'
        f'</div>'
        f'<div style="background-color:#ffffff; background-image:linear-gradient(to right, rgba(180,170,185,0.22) 1px, transparent 1px), linear-gradient(to bottom, rgba(180,170,185,0.22) 1px, transparent 1px); background-size:22px 22px; border:2px solid {t["c3"]}; border-radius:16px; padding:22px; min-height:300px;">'
        f'<div style="margin-bottom:10px;">{stickies_html} {stickers_html}</div>'
        f'<div style="color:{page["ink"]} !important; font-family:\'Georgia\', serif; font-size:17px; line-height:1.8; white-space:pre-wrap;">{page["text"] or "Start typing below with your colored ink pen... ✒️✨"}</div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown(f"<style>textarea {{ color: {page['ink']} !important; font-family: 'Georgia', serif !important; font-size: 16px !important; }}</style>", unsafe_allow_html=True)
    new_note_text = st.text_area("✒️ Type your notes (writes live onto the grid sheet above!):", value=page["text"], height=160)
    if new_note_text != page["text"]:
        page["text"] = new_note_text
        st.rerun()
    st.stop()

# =========================================================
# PAGE: PERSONAL DIARY (AIMS, GOALS & DAILY THOUGHTS)
# =========================================================
elif nav_page == "📔 Diary":
    st.markdown("## 📔 My Personal AETHER Diary")
    d1, d2 = st.columns([1, 1.4])
    with d1:
        st.markdown(f'<div class="light-card" style="background:{t["c1"]}; border:2px dashed {t["c3"]}; border-radius:20px; padding:16px; margin-bottom:10px;"><div style="font-weight:800; font-size:16px;">🌟 My Aims & Life Goals</div></div>', unsafe_allow_html=True)
        aims_edit = st.text_area("Edit your aims & dreams:", value=st.session_state.my_aims, height=180)
        if st.button("💖 Save My Aims"):
            st.session_state.my_aims = aims_edit
            st.success("Your aims are saved!")

    with d2:
        mood = st.selectbox("🌸 Today's Mood", ["✨ Inspired & Focused", "☕ Calm & Cozy", "🦋 Excited", "🌧️ Tired but Trying", "💖 Grateful"])
        diary_stk = st.selectbox("🎀 Add a Diary Sticker", [f"{s['emoji']} {s['label']}" for s in unlocked_stickers])
        diary_text = st.text_area("✍️ Dear Diary, today...", height=150, placeholder="Write about your day, wins, or thoughts...")
        if st.button("🔒 Save Diary Entry", use_container_width=True) and diary_text.strip():
            st.session_state.diary_entries.insert(0, {"date": today.strftime("%A, %d %B %Y"), "mood": mood, "sticker": diary_stk, "text": diary_text.strip()})
            st.success("Saved to your diary!")
            st.rerun()

    st.divider()
    st.markdown("### 📖 Past Diary Pages")
    for entry in st.session_state.diary_entries:
        st.markdown(f'<div class="light-card" style="background:#ffffff; border-left:6px solid {t["c3"]}; border-radius:16px; padding:18px; margin-bottom:12px;"><div style="font-size:13px; font-weight:700;">{entry["date"]} • {entry["mood"]} • {entry["sticker"]}</div><div style="margin-top:8px; font-family:\'Georgia\', serif; line-height:1.6;">{entry["text"]}</div></div>', unsafe_allow_html=True)
    st.stop()

# =========================================================
# PAGE: STREAK-UNLOCKED CUTE STICKER VAULT
# =========================================================
elif nav_page == "🎀 Stickers":
    st.markdown("## 🎀 AETHER Cute Sticker Vault")
    st.info(f"🔥 Current Study Streak: **{st.session_state.streak_days} Day(s)** — **{len(unlocked_stickers)} / {len(ALL_STICKERS)}** stickers unlocked! Increase your streak to unlock more!")

    categories = sorted(list(set(s["cat"] for s in ALL_STICKERS)))
    for cat in categories:
        st.markdown(f"### {cat}")
        cat_items = [s for s in ALL_STICKERS if s["cat"] == cat]
        scols = st.columns(3)
        for idx, stk in enumerate(cat_items):
            with scols[idx % 3]:
                    if st.session_state.streak_days >= stk["req_streak"]:
                        st.markdown(
                        f'<div class="light-card" style="background:#ffffff; border:2px dashed {t["c3"]}; border-radius:20px; padding:18px; text-align:center; margin-bottom:10px;">'
                        f'<div style="font-size:44px;">{stk["emoji"]}</div>'
                        f'<div style="font-weight:700; margin-top:6px;">{stk["label"]}</div>'
                        f'<div style="font-size:11px; color:#2b8a3e !important; font-weight:700;">✓ UNLOCKED</div></div>',
                        unsafe_allow_html=True,
                    )
                    else:
                        st.markdown(
                        f'<div class="light-card" style="background:rgba(240,240,240,0.75); border:2px dashed #ccc; border-radius:20px; padding:18px; text-align:center; margin-bottom:10px; opacity:0.65;">'
                        f'<div style="font-size:44px;">🔒</div>'
                        f'<div style="font-weight:700; margin-top:6px;">{stk["label"]}</div>'
                        f'<div style="font-size:11px; color:#b06000 !important; font-weight:700;">Unlocks at {stk["req_streak"]}-Day Streak</div></div>',
                        unsafe_allow_html=True,
                    )
    st.stop()


# =========================================================
# PAGE: INTERACTIVE 2D WALKING VIRTUAL AETHER WORLD
# =========================================================
elif nav_page == "🌍 AETHER World":
    st.markdown("## 🌍 AETHER Virtual Study World")
    w1, w2 = st.columns(2)
    with w1:
        comp_choice = st.selectbox("🐾 Choose Your Walking Avatar", ["🐶 Starry Puppy", "🐱 Sakura Kitten", "🐰 Cloud Bunny", "🦊 Matcha Fox", "👧 Chibi Scholar"])
        st.session_state.companion_type = comp_choice
    with w2:
        comp_name = st.text_input("🎀 Character Name", value=st.session_state.companion_name)
        st.session_state.companion_name = comp_name.strip() or "Mochi"

    WORLD_CONFIG = {
        "🇫🇷 Paris — Montmartre Café Street": {"sky": "#fbe8d8", "road": "#6d6875", "landmark": "🗼 Eiffel Tower & Boulangerie Café ☕🥐", "accent": "#e5989b"},
        "🇯🇵 Tokyo — Shibuya Crossing & Library": {"sky": "#dce4f7", "road": "#4a4e69", "landmark": "🗼 Tokyo Tower & Midnight Book Café 📚✨", "accent": "#72efdd"},
        "🇯🇵 Kyoto — Arashiyama Bamboo & Tea Street": {"sky": "#e2f3e4", "road": "#7f8c72", "landmark": "⛩️ Torii Gate & Matcha Tea House 🍵🎋", "accent": "#80ed99"},
        "🇨🇳 Shanghai — The Bund & Pearl Tower Promenade": {"sky": "#fce4ec", "road": "#5c5470", "landmark": "🏙️ Oriental Pearl Tower & Jasmine Tea Café 🏮🍵", "accent": "#ff8fab"},
        "🇮🇳 Assam — Misty Brahmaputra Tea Valley": {"sky": "#e3f6e8", "road": "#6b705c", "landmark": "🍃 Emerald Tea Estates & Cozy Chai Hut 🫖🌧️", "accent": "#95d5b2"},
        "🇨🇭 Switzerland — Zermatt Alpine Village": {"sky": "#e3f2fd", "road": "#78909c", "landmark": "🏔️ Matterhorn Peak & Hot Cocoa Chalet 🔥📖", "accent": "#90e0ef"},
    }

    place_name = st.selectbox("🗺️ Travel to Virtual City", list(WORLD_CONFIG.keys()))
    cfg = WORLD_CONFIG[place_name]
    avatar_emoji = comp_choice.split()[0]
    char_label = f"{st.session_state.companion_name} (@{username})"

    open_tag = chr(60)
    close_tag = chr(62)
    world_html = (
        f'{open_tag}div style="font-family:sans-serif; text-align:center;"{close_tag}'
        f'{open_tag}canvas id="worldCanvas" width="820" height="340" style="width:100%; max-width:820px; border-radius:22px; border:2px solid {t["c3"]}; background:{cfg["sky"]}; cursor:pointer;"{close_tag}{open_tag}/canvas{close_tag}'
        f'{open_tag}div style="margin-top:8px; font-size:13px; color:#444;"{close_tag}🎮 Click anywhere on the street or use Arrow Keys / WASD to walk around!{open_tag}/div{close_tag}'
        f'{open_tag}/div{close_tag}'
        f'{open_tag}script{close_tag}'
        f'const canvas = document.getElementById("worldCanvas");'
        f'const ctx = canvas.getContext("2d");'
        f'let player = {{ x: 140, y: 245, targetX: 140, targetY: 245 }};'
        f'let trainX = -180; let carX = 860;'
        f'const npcs = ['
        f'{{ x: 320, y: 235, emoji: "🐱", name: "Aiko", status: "Math 📚" }},'
        f'{{ x: 540, y: 255, emoji: "🐰", name: "Lucas", status: "Notes ☕" }},'
        f'{{ x: 700, y: 230, emoji: "🦊", name: "Mei", status: "Quiz ✨" }}'
        f'];'
        f'canvas.addEventListener("click", (e) => {{'
        f'const rect = canvas.getBoundingClientRect();'
        f'player.targetX = (e.clientX - rect.left) * (canvas.width / rect.width);'
        f'player.targetY = Math.max(195, Math.min(315, (e.clientY - rect.top) * (canvas.height / rect.height)));'
        f'}});'
        f'window.addEventListener("keydown", (e) => {{'
        f'const step = 18;'
        f'if (e.key === "ArrowRight" || e.key === "d") player.targetX = Math.min(790, player.x + step);'
        f'if (e.key === "ArrowLeft" || e.key === "a") player.targetX = Math.max(30, player.x - step);'
        f'if (e.key === "ArrowUp" || e.key === "w") player.targetY = Math.max(195, player.y - step);'
        f'if (e.key === "ArrowDown" || e.key === "s") player.targetY = Math.min(315, player.y + step);'
        f'}});'
        f'function draw() {{'
        f'ctx.clearRect(0, 0, canvas.width, canvas.height);'
        f'ctx.fillStyle = "rgba(255,255,255,0.85)"; ctx.beginPath(); ctx.roundRect(16, 14, 788, 36, 18); ctx.fill();'
        f'ctx.fillStyle = "#2b2124"; ctx.font = "bold 14px Georgia"; ctx.fillText("{place_name}  •  {cfg["landmark"]}", 30, 37);'
        f'ctx.fillStyle = "#fff5f7"; ctx.beginPath(); ctx.roundRect(60, 75, 190, 110, 16); ctx.fill();'
        f'ctx.fillStyle = "{cfg["accent"]}"; ctx.beginPath(); ctx.roundRect(52, 65, 206, 26, 12); ctx.fill();'
        f'ctx.fillStyle = "#2b2124"; ctx.font = "bold 13px sans-serif"; ctx.fillText("☕ AETHER Cozy Café", 85, 83);'
        f'ctx.font = "28px serif"; ctx.fillText("🥐 🍰 🧋", 92, 145);'
        f'ctx.fillStyle = "#adb5bd"; ctx.fillRect(0, 152, canvas.width, 8);'
        f'trainX += 2.2; if (trainX > canvas.width + 60) trainX = -200;'
        f'ctx.fillStyle = "#ffffff"; ctx.beginPath(); ctx.roundRect(trainX, 122, 175, 28, 12); ctx.fill();'
        f'ctx.fillStyle = "#333"; ctx.font = "bold 12px sans-serif"; ctx.fillText("🚄 AETHER Express", trainX + 24, 140);'
        f'ctx.fillStyle = "#f8f9fa"; ctx.fillRect(0, 185, canvas.width, 95);'
        f'ctx.fillStyle = "{cfg["road"]}"; ctx.fillRect(0, 280, canvas.width, 60);'
        f'carX -= 1.8; if (carX < -120) carX = canvas.width + 60;'
        f'ctx.font = "34px serif"; ctx.fillText("🚗", carX, 318);'
        f'npcs.forEach(n => {{'
        f'ctx.font = "32px serif"; ctx.fillText(n.emoji, n.x - 16, n.y);'
        f'ctx.fillStyle = "rgba(255,255,255,0.92)"; ctx.beginPath(); ctx.roundRect(n.x - 48, n.y - 54, 96, 22, 10); ctx.fill();'
        f'ctx.fillStyle = "#2b2124"; ctx.font = "bold 10px sans-serif"; ctx.fillText(n.name + ": " + n.status, n.x - 42, n.y - 39);'
        f'}});'
        f'player.x += (player.targetX - player.x) * 0.12; player.y += (player.targetY - player.y) * 0.12;'
        f'ctx.font = "38px serif"; ctx.fillText("{avatar_emoji}", player.x - 18, player.y);'
        f'ctx.fillStyle = "#3d2c2e"; ctx.beginPath(); ctx.roundRect(player.x - 62, player.y - 58, 124, 24, 12); ctx.fill();'
        f'ctx.fillStyle = "#ffffff"; ctx.font = "bold 11px sans-serif"; ctx.fillText("{char_label}", player.x - 52, player.y - 42);'
        f'requestAnimationFrame(draw);'
        f'}} draw();'
        f'{open_tag}/script{close_tag}'
    )
    components.html(world_html, height=380)

    p1, p2 = st.columns([1.1, 1.3])
    with p1:
        st.markdown("### 🎹 Peaceful Study Piano")
        st.audio("https://soundhelix.com")
        st.write(f"Focus Blocks Today: **{done} / {total}**")
        if st.button("✅ Complete 1 Focus Block (+25 min)", use_container_width=True):
            st.session_state.study_blocks_done += 1
            st.session_state.total_blocks_ever += 1
            st.balloons()
            st.rerun()

    with p2:
        st.markdown("### 💬 City Study Lounge & Friends Chat")
        for m in st.session_state.world_chat[-4:]:
            st.markdown(f'<div class="light-card" style="background:#ffffff; border-radius:12px; padding:8px 14px; margin-bottom:6px; font-size:13px;"><b>{m["sender"]}:</b> {m["msg"]}</div>', unsafe_allow_html=True)
        chat_msg = st.text_input("Say hi to students in this city:", placeholder="Anyone studying for exams right now? ✨")
        if st.button("Send Message 💌") and chat_msg.strip():
            st.session_state.world_chat.append({"sender": f"{st.session_state.companion_name} (@{username})", "msg": chat_msg.strip()})
            st.rerun()

    st.stop()



# =========================================================
# PAGE 3: HOME — KAWAII STAR-PUPPY & PILL-TAPE DASHBOARD
# =========================================================
elif nav_page == "🏠 Home":
    start_of_week = today - datetime.timedelta(days=today.weekday())
    week_html = ""
    for i in range(7):
        d = start_of_week + datetime.timedelta(days=i)
        day_name = d.strftime("%a")
        day_num = d.day
        is_today = (d == today)
        circle_style = (
            f"border: 2.5px solid {t['c4']}; background: {t['c1']}; font-weight: 800;"
            if is_today else
            "border: 1.5px solid rgba(120,120,120,0.25); background: rgba(255,255,255,0.75);"
        )
        week_html += (
            f'<div style="text-align:center; flex:1;">'
            f'<div style="font-size:12px; opacity:0.75; margin-bottom:8px;">{day_name}</div>'
            f'<div style="width:40px; height:40px; line-height:37px; border-radius:50%; margin:0 auto; font-size:14px; color:#2b252c; {circle_style}">{day_num}</div>'
            f'</div>'
        )

    st.markdown(f"""
    <style>
    @keyframes gentleDance {{
        0%, 100% {{ transform: translateY(0px) rotate(-1.3deg); }}
        50% {{ transform: translateY(-5px) rotate(1.3deg); }}
    }}
    .dancing-hello {{
        display: inline-block;
        animation: gentleDance 2.5s ease-in-out infinite;
        font-family: 'Georgia', serif;
        font-size: 38px;
        font-weight: 800;
        color: #3d2c2e !important;
    }}
    .star-hero-box {{
        background-color: {t['c1']};
        background-image:
            linear-gradient(90deg, rgba(255,255,255,0.45) 50%, transparent 50%),
            linear-gradient(rgba(255,255,255,0.45) 50%, transparent 50%);
        background-size: 24px 24px;
        border-radius: 28px;
        padding: 30px 32px;
        border: 2px solid {t['c2']};
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        min-height: 250px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.05);
    }}
    .kawaii-tape-pill {{
        border-radius: 999px;
        padding: 20px 28px;
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        border: 2px dashed rgba(255,255,255,0.8);
        box-shadow: 0 6px 16px rgba(0,0,0,0.04);
        min-height: 115px;
    }}
    .washi-card {{
        position: relative;
        border-radius: 20px;
        padding: 24px 20px 20px 20px;
        margin-top: 14px;
        box-shadow: 0 4px 14px rgba(0,0,0,0.03);
        border: 1.5px solid rgba(255,255,255,0.6);
    }}
    .washi-card * {{ color: #2f2428 !important; }}
    .washi-tape {{
        position: absolute;
        top: -10px;
        left: 50%;
        transform: translateX(-50%) rotate(-1.5deg);
        width: 82px;
        height: 20px;
        background: rgba(255, 255, 255, 0.72);
        border-left: 2px dashed rgba(160,160,160,0.45);
        border-right: 2px dashed rgba(160,160,160,0.45);
    }}
    .week-strip-card {{
        background: rgba(255, 255, 255, 0.92);
        border-radius: 22px;
        padding: 20px 24px;
        margin-top: 16px;
        border: 1.5px solid {t['c2']};
    }}
    .week-strip-card * {{ color: #2f262c !important; }}
    </style>
    """, unsafe_allow_html=True)

    col_hero, col_side = st.columns([2.15, 1.15])

    with col_hero:
        hero_inner_bg = t["c5"] if not t["dark"] else "#fff9e6"
        st.markdown(
            f'<div class="star-hero-box">'
            f'<div style="flex:1.5; background:{hero_inner_bg}; border:3px solid {t["c3"]}; border-radius:36px; padding:26px 28px; box-shadow:0 4px 12px rgba(0,0,0,0.05);">'
            f'<div style="font-size:13px; font-weight:600; color:#6e565b !important; margin-bottom:6px;">✦ {today.strftime("%A, %d %B")}</div>'
            f'<div class="dancing-hello">Hello @{username}!!!</div>'
            f'<div style="font-style:italic; font-size:15px; color:#4f3a3f !important; margin-top:10px;">"Small daily orbits create giant constellations of knowledge." ✨</div>'
            f'</div>'
            f'<div style="flex:0.6; text-align:center; font-size:74px; line-height:1.1;">🐶🌟</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with col_side:
        st.markdown(
            f'<div class="kawaii-tape-pill" style="background:{t["c2"]};">'
            f'<div><div style="font-size:32px; font-weight:800; color:#2f2428 !important; line-height:1;">{st.session_state.streak_days} Day(s)</div>'
            f'<div style="font-size:14px; font-weight:600; color:#4a393f !important; margin-top:4px;">🔥 Day Streak</div></div>'
            f'<div style="font-size:38px;">🐶✨</div></div>'
            f'<div class="kawaii-tape-pill" style="background:{t["c3"]};">'
            f'<div><div style="font-size:32px; font-weight:800; color:#2f2428 !important; line-height:1;">{done}/{total}</div>'
            f'<div style="font-size:14px; font-weight:600; color:#4a393f !important; margin-top:4px;">⭐ Study Blocks Today</div></div>'
            f'<div style="font-size:38px;">🎀🌟</div></div>',
            unsafe_allow_html=True,
        )

    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(
            f'<div class="washi-card" style="background:{t["c1"]};">'
            f'<div class="washi-tape"></div>'
            f'<div style="font-size:13px; font-weight:700; opacity:0.8;">On your horizon</div>'
            f'<div style="font-size:32px; font-weight:800; margin:6px 0 2px 0;">{exams_count}</div>'
            f'<div style="font-size:12px; opacity:0.75;">upcoming exams</div></div>',
            unsafe_allow_html=True,
        )

    with m2:
        st.markdown(
            f'<div class="washi-card" style="background:{t["c2"]};">'
            f'<div class="washi-tape"></div>'
            f'<div style="font-size:13px; font-weight:700; opacity:0.8;">Little wins</div>'
            f'<div style="font-size:32px; font-weight:800; margin:6px 0 2px 0;">{pct}%</div>'
            f'<div style="font-size:12px; opacity:0.75;">of today\'s study plan</div></div>',
            unsafe_allow_html=True,
        )

    with m3:
        st.markdown(
            f'<div class="washi-card" style="background:{t["c3"]};">'
            f'<div class="washi-tape"></div>'
            f'<div style="font-size:13px; font-weight:700; opacity:0.8;">Study journey</div>'
            f'<div style="font-size:32px; font-weight:800; margin:6px 0 2px 0;">{st.session_state.total_blocks_ever} <span style="font-size:13px; font-weight:600; opacity:0.75;">+{done} today</span></div>'
            f'<div style="font-size:12px; opacity:0.75;">study blocks so far</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        f'<div class="week-strip-card">'
        f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;">'
        f'<span style="font-family:\'Georgia\', serif; font-size:20px; font-weight:700;">This week</span>'
        f'<span style="font-size:12px; opacity:0.65;">{done} of {total} study blocks completed today</span></div>'
        f'<div style="display:flex; justify-content:space-between; align-items:center;">{week_html}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    st.stop()


# Build 7-day week strip (Mon - Sun)
start_of_week = today - datetime.timedelta(days=today.weekday())
week_html = ""
for i in range(7):
    d = start_of_week + datetime.timedelta(days=i)
    day_name = d.strftime("%a")
    day_num = d.day
    is_today = (d == today)
    circle_style = (
        f"border: 2px solid {t['text']}; background: {t['card']}; font-weight: 700;"
        if is_today else
        "border: 1.5px solid rgba(120,120,120,0.25); background: rgba(255,255,255,0.65);"
    )
    week_html += (
        f'<div style="text-align:center; flex:1;">'
        f'<div style="font-size:12px; opacity:0.75; margin-bottom:8px;">{day_name}</div>'
        f'<div style="width:40px; height:40px; line-height:37px; border-radius:50%; margin:0 auto; font-size:14px; color:#2b252c; {circle_style}">{day_num}</div>'
        f'</div>'
    )

# Scrapbook & Bento CSS
st.markdown("""
<style>
.aether-bento-hero {
    background-color: #f9ead8;
    background-image: radial-gradient(rgba(160, 125, 95, 0.22) 1.3px, transparent 1.3px);
    background-size: 16px 16px;
    border-radius: 26px 26px 90px 26px;
    padding: 28px 30px;
    color: #3d2c2e !important;
    box-shadow: 0 6px 20px rgba(0,0,0,0.04);
    border: 1px solid rgba(210, 180, 150, 0.45);
    min-height: 215px;
}
.aether-bento-hero * { color: #3d2c2e !important; }
.aether-stat-lilac {
    background: #ebdcf5;
    border-radius: 22px;
    padding: 18px 22px;
    margin-bottom: 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border: 1px solid rgba(180, 150, 210, 0.4);
}
.aether-stat-sky {
    background: #d9eef8;
    border-radius: 22px;
    padding: 18px 22px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border: 1px solid rgba(140, 190, 220, 0.4);
}
.aether-stat-lilac *, .aether-stat-sky * { color: #2c2533 !important; }
.washi-card {
    position: relative;
    border-radius: 18px;
    padding: 22px 20px 18px 20px;
    margin-top: 12px;
    box-shadow: 0 4px 14px rgba(0,0,0,0.03);
}
.washi-card * { color: #33292e !important; }
.washi-tape {
    position: absolute;
    top: -10px;
    left: 50%;
    transform: translateX(-50%) rotate(-1.5deg);
    width: 78px;
    height: 20px;
    background: rgba(255, 255, 255, 0.65);
    border-left: 2px dashed rgba(180,180,180,0.45);
    border-right: 2px dashed rgba(180,180,180,0.45);
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}
.week-strip-card {
    background: rgba(255, 255, 255, 0.88);
    border-radius: 22px;
    padding: 20px 24px;
    margin-top: 16px;
    border: 1px solid rgba(200, 190, 205, 0.45);
}
.week-strip-card * { color: #2f262c !important; }
</style>
""", unsafe_allow_html=True)

# ROW 1: Polka-Dot Greeting Card (Left) + Stacked Streak & Study Blocks (Right)
col_hero, col_side = st.columns([2.1, 1])

with col_hero:
    st.markdown(f"""
    <div class="aether-bento-hero">
        <div style="font-size:13px; opacity:0.75; margin-bottom:6px;">{today.strftime('%A, %d %B')}</div>
        <div style="font-family:'Georgia', serif; font-size:40px; font-weight:700; line-height:1.15; margin-bottom:10px;">
            Hello @{username}.
        </div>
        <div style="font-style:italic; font-size:15px; opacity:0.85; margin-bottom:18px;">
            "Small daily orbits create giant constellations of knowledge." ✦
        </div>
        <div style="display:flex; gap:10px; flex-wrap:wrap;">
            <span style="background:#5c3a4d; color:#ffffff !important; padding:8px 16px; border-radius:999px; font-size:13px; font-weight:600;">
                ⏱️ Focus Mode Ready
            </span>
            <span style="background:#ffffff; color:#3d2c2e !important; padding:8px 16px; border-radius:999px; font-size:13px; font-weight:600; border:1px solid rgba(0,0,0,0.08);">
                📅 {total - done} Blocks Remaining
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col_side:
    st.markdown(f"""
    <div class="aether-stat-lilac">
        <div>
            <div style="font-size:32px; font-weight:700; line-height:1;">{st.session_state.streak_days}</div>
            <div style="font-size:13px; opacity:0.8; margin-top:4px;">🔥 day streak</div>
        </div>
        <div style="font-size:34px;">🍀</div>
    </div>
    <div class="aether-stat-sky">
        <div>
            <div style="font-size:32px; font-weight:700; line-height:1;">{done}<span style="font-size:20px; opacity:0.65;">/{total}</span></div>
            <div style="font-size:13px; opacity:0.8; margin-top:4px;">study blocks today</div>
        </div>
        <div style="font-size:34px;">⭐</div>
    </div>
    """, unsafe_allow_html=True)

# ROW 2: 3 Scrapbook Washi-Tape Cards
m1, m2, m3 = st.columns(3)

with m1:
    st.markdown(f"""
    <div class="washi-card" style="background:#f9dfe9;">
        <div class="washi-tape"></div>
        <div style="font-size:13px; font-weight:600; opacity:0.8;">On your horizon</div>
        <div style="font-size:30px; font-weight:700; margin:6px 0 2px 0;">{exams_count}</div>
        <div style="font-size:12px; opacity:0.75;">upcoming exams</div>
    </div>
    """, unsafe_allow_html=True)

with m2:
    st.markdown(f"""
    <div class="washi-card" style="background:#fcfaf7;">
        <div class="washi-tape"></div>
        <div style="font-size:13px; font-weight:600; opacity:0.8;">Little wins</div>
        <div style="font-size:30px; font-weight:700; margin:6px 0 2px 0;">{pct}%</div>
        <div style="font-size:12px; opacity:0.75;">of today's study plan</div>
    </div>
    """, unsafe_allow_html=True)

with m3:
    st.markdown(f"""
    <div class="washi-card" style="background:#e2f0fa;">
        <div class="washi-tape"></div>
        <div style="font-size:13px; font-weight:600; opacity:0.8;">Study journey</div>
        <div style="font-size:30px; font-weight:700; margin:6px 0 2px 0;">{st.session_state.total_blocks_ever} <span style="font-size:13px; font-weight:500; opacity:0.7;">+{done} today</span></div>
        <div style="font-size:12px; opacity:0.75;">study blocks so far</div>
    </div>
    """, unsafe_allow_html=True)

# ROW 3: This Week Circular Calendar Strip
st.markdown(f"""
<div class="week-strip-card">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;">
        <span style="font-family:'Georgia', serif; font-size:20px; font-weight:700;">This week</span>
        <span style="font-size:12px; opacity:0.65;">{done} of {total} study blocks completed today</span>
    </div>
    <div style="display:flex; justify-content:space-between; align-items:center;">
        {week_html}
    </div>
</div>
""", unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)
with c1:
    st.metric("🔥 Orbit Streak", f"{st.session_state.streak_days} Day(s)")
with c2:
    done = st.session_state.get("blocks_done", 0)
    total = st.session_state.get("blocks_total", 4)
    st.metric("⏳ Study Blocks Today", f"{done} / {total}")
with c3:
    exams = len(st.session_state.get("upcoming_exams", []))
    st.metric("🎯 On Your Horizon", f"{exams} Upcoming Exams")

    ALL_MODES = [
    "1. 💬 Ask AETHER + Voice Tutor (Smart Memory)",
    "4. ⚔️ Interactive Quiz Battle",
    "5. 🗂️ Notes → Flip Flashcards",
    "6. 📅 Day-by-Day Study Planner",
    "3. 📸 Photo Question Solver",
    "8a. 🎀 Cute Aesthetic Notes Maker",
    "8b. 🎨 AI Image Studio (Diagrams & Posters)",
    "9. 🎵 Study Notes → Genre Song Studio",
    "10. 🎬 Notes → Character Story Video",
    "🎓 All-Exam Master (Boards, JEE, NEET, CUET, UPSC)",
    ]
    mode = st.selectbox("Choose Feature / Mode (All 10 Tools)", ALL_MODES)

    voice_reply_enabled = st.checkbox("🔊 Read AETHER replies aloud", value=False)

    st.divider()
    st.subheader("📸 Upload Question / Notes Photo")
    uploaded_image = None
if can_use_feature("photo", "Photo Question Solver", st.session_state.is_vip):
    uploaded_image = st.file_uploader(
        "Upload photo of question or handwritten notes", type=["png", "jpg", "jpeg"]
    )
    if uploaded_image:
        img = Image.open(uploaded_image)
        st.image(img, caption="Uploaded Photo", use_container_width=True)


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
        elif not can_use_feature("quiz", "Interactive Quiz Battle", st.session_state.is_vip):
            pass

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
                        model="gemini-2.5-flash-lite", contents=quiz_prompt
                    )
                    fence = chr(96) * 3
                    raw_json = res.text.strip().removeprefix(fence + "json").removeprefix(fence).removesuffix(fence).strip()
                    st.session_state.quiz_data = json.loads(raw_json)
                    st.session_state.last_topic = f"{q_subject}: {q_chapter}"
                    if not st.session_state.is_vip:
                        record_feature_use("quiz")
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
                        f"❌ Q{i+1}: You picked **{user_answers[i]}** | Correct: **{item['answer']}**\n\n💡 *Why:* {item['explanation']}"
                    )
            st.markdown(f"### 🎉 Final Battle Score: **{score} / {len(st.session_state.quiz_data)}**")

# Feature 5: Notes -> Flip Flashcards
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
        elif not can_use_feature("flashcards", "Flip Flashcards", st.session_state.is_vip):
            pass
        elif not notes_input.strip() and not uploaded_image:
            st.warning("Paste some notes or upload a notes photo first!")
        else:
            with st.spinner("Turning your notes into flip flashcards..."):
                try:
                    client = genai.Client(api_key=api_key)
                    fc_prompt = (
                        "Turn the provided study notes (text and/or image) into 8 thorough revision flashcards. "
                        "Return ONLY valid JSON as a list of objects with exact keys 'front' (question or term) and 'back' (clear, complete answer). "
                        "Do not wrap in markdown backticks."
                    )
                    contents = []
                    if uploaded_image:
                        contents.append(Image.open(uploaded_image))
                    contents.append(f"{fc_prompt}\n\nNotes:\n{notes_input}")
                    res = client.models.generate_content(
                        model="gemini-2.5-flash-lite", contents=contents
                    )
                    fence = chr(96) * 3
                    raw_fc = res.text.strip().removeprefix(fence + "json").removeprefix(fence).removesuffix(fence).strip()
                    st.session_state.flashcards = json.loads(raw_fc)
                    if not st.session_state.is_vip:
                        record_feature_use("flashcards")
                except Exception as e:
                    st.error(f"Could not create flashcards: {e}")

    if st.session_state.flashcards:
        st.caption("Tap any card below to flip and reveal the answer:")
        for idx, card in enumerate(st.session_state.flashcards):
            with st.expander(f"🃏 Card {idx+1} (Front): {card['front']}"):
                st.markdown(f"**✅ Answer (Back):** {card['back']}")

# VIP Feature 9: Study Notes -> Genre Song Studio
if "Genre Song Studio" in mode and st.session_state.is_vip:
    st.subheader("🎵 VIP: Study Notes → Catchy Memorization Song")
    song_genre = st.selectbox(
        "Choose Music Genre & Vibe:",
        [
            "🎧 Lo-Fi Chill Study Beat",
            "🎤 Catchy Pop Anthem",
            "🎸 Acoustic Guitar Ballad",
            "⚡ Fast Rhythm Rap Mnemonic",
            "✨ Dreamy Cinematic Melody",
        ],
    )
    song_notes = st.text_area(
        "Paste your school notes or topic to turn into a song:",
        height=120,
        placeholder="e.g., Parts of a cell, Newton's 3 laws, Mughal Empire dates, or Chemical Reactions...",
    )
    if st.button("🎶 Compose & Sing Study Song"):
        if not api_key:
            st.warning("Please configure your Google Gemini API Key first!")
        elif not song_notes.strip():
            st.warning("Paste your notes or enter a topic first!")
        else:
            with st.spinner(f"Composing your {song_genre} study track..."):
                try:
                    client = genai.Client(api_key=api_key)
                    lyric_prompt = (
                        f"Turn these study notes into an unforgettable, catchy, rhyming study song in the style of '{song_genre}'. "
                        f"Include [Verse 1], [Catchy Chorus], [Verse 2], and [Outro] packed with accurate facts, formulas, and memory hooks so a student can memorize everything easily.\n\n"
                        f"Study Notes:\n{song_notes}"
                    )
                    res = client.models.generate_content(
                        model="gemini-2.5-flash-lite",
                        contents=lyric_prompt,
                        config=types.GenerateContentConfig(
                            thinking_config=types.ThinkingConfig(thinking_budget=0)
                        ),
                    )
                    lyrics_text = res.text.strip()
                    st.markdown("### 🎼 Your Custom Study Lyrics")
                    st.markdown(lyrics_text)

                    clean_lyrics = (
                        lyrics_text.replace("[Verse 1]", "")
                        .replace("[Catchy Chorus]", "")
                        .replace("[Verse 2]", "")
                        .replace("[Outro]", "")
                        .replace("*", "")
                        .replace("#", "")[:1400]
                    )
                    tts = gTTS(text=clean_lyrics, lang="en", tld="co.uk", slow=False)
                    vocal_buf = io.BytesIO()
                    tts.write_to_fp(vocal_buf)
                    vocal_bytes = vocal_buf.getvalue()

                    st.markdown("### 🎧 Listen & Memorize")
                    st.audio(vocal_bytes, format="audio/mp3")
                    st.download_button(
                        "⬇️ Download Study Song (.mp3)",
                        data=vocal_bytes,
                        file_name="AETHER_Study_Song.mp3",
                        mime="audio/mp3",
                    )
                except Exception as e:
                    st.error(f"Song generation error: {e}")

# VIP Feature 10: Study Notes -> Animated Character Story Video
if "Character Story Video" in mode and st.session_state.is_vip:
    st.subheader("🎬 VIP: Study Notes → Character Story Video")
    story_notes = st.text_area(
        "Paste your notes or chapter concept to turn into an animated character story:",
        height=120,
        placeholder="e.g., How Photosynthesis works, Structure of an Atom, or French Revolution...",
    )
    if st.button("🎥 Generate Character Story Video"):
        if not api_key:
            st.warning("Please configure your Google Gemini API Key first!")
        elif not story_notes.strip():
            st.warning("Paste your notes or topic first!")
        else:
            with st.spinner("Creating characters, 4 illustrated scenes & story voiceover (~25 seconds)..."):
                try:
                    client = genai.Client(api_key=api_key)
                    story_prompt = (
                        "Turn these study notes into a memorable 4-scene educational story featuring cute, relatable characters "
                        "(e.g., Captain Photon, Professor Atom, or Ella the Explorer) so a student remembers every concept effortlessly. "
                        "Return ONLY valid JSON as a list of 4 objects, each with exact keys: "
                        "'caption' (1-2 sentence narration for this scene), 'image_prompt' (vivid cute storybook illustration prompt with the characters, no text in image). "
                        "Do not wrap in markdown backticks.\n\n"
                        f"Study Notes:\n{story_notes}"
                    )
                    story_res = client.models.generate_content(
                        model="gemini-2.5-flash-lite",
                        contents=story_prompt,
                        config=types.GenerateContentConfig(
                            thinking_config=types.ThinkingConfig(thinking_budget=0)
                        ),
                    )

                    fence = chr(96) * 3
                    raw_story = (
                        story_res.text.strip()
                        .removeprefix(fence + "json")
                        .removeprefix(fence)
                        .removesuffix(fence)
                        .strip()
                    )
                    scenes_data = json.loads(raw_story)[:4]

                    full_narration = " ".join([s["caption"] for s in scenes_data])
                    with tempfile.TemporaryDirectory() as tmpdir:
                        audio_path = f"{tmpdir}/story_voice.mp3"
                        gTTS(text=full_narration, lang="en").save(audio_path)
                        voice_clip = AudioFileClip(audio_path)
                        scene_dur = max(3.5, voice_clip.duration / len(scenes_data))

                        video_frames = []
                        fps = 12
                        for sc in scenes_data:
                            img_res = client.models.generate_content(
                            model="gemini-3.1-flash-image",
                            contents=f"Cute, colorful storybook character illustration, warm lighting, high detail: {sc['image_prompt']}",
                        )
                        img_bytes = next(
                            p.inline_data.data
                            for p in img_res.candidates[0].content.parts
                            if p.inline_data
                        )
                        pil_img = Image.open(io.BytesIO(img_bytes)).convert("RGB").resize(720, 720)
                        pil_img = Image.open(io.BytesIO(img_bytes)).convert("RGB").resize((720, 720))

                        canvas = Image.new("RGB", (720, 960), (43, 7, 18))
                        canvas.paste(pil_img, (0, 0))
                        draw = ImageDraw.Draw(canvas)
                        draw.rectangle(tuple((0, 720, 720, 960)), fill=(33, 5, 13))
                        draw.line([(0, 720), (720, 720)], fill=(245, 214, 150), width=4)

                        words = sc["caption"].split()
                        lines = list()
                        curr = ""
                        for w in words:
                            if len(curr + " " + w) <= 44:
                                curr = (curr + " " + w).strip()
                            else:
                                lines.append(curr)
                                curr = w
                        if curr:
                            lines.append(curr)

                        font_sub = ImageFont.load_default()
                        for l_i, line_txt in enumerate(lines[:5]):
                            draw.text((32, 745 + l_i * 34), line_txt, fill=(255, 255, 255), font=font_sub)

                        arr = np.array(canvas)
                        for _ in range(int(scene_dur * fps)):
                            video_frames.append(arr)


                        out_mp4 = f"{tmpdir}/AETHER_Story_Video.mp4"
                        clip = ImageSequenceClip(video_frames, fps=fps).with_audio(voice_clip)
                        clip.write_videofile(out_mp4, codec="libx264", audio_codec="aac", logger=None)
                        voice_clip.close()

                        with open(out_mp4, "rb") as vf:
                            video_bytes = vf.read()

                    st.success("🎉 Your Animated Character Story Video is ready!")
                    st.video(video_bytes)
                    st.download_button(
                        "⬇️ Download Character Story Video (.mp4)",
                        data=video_bytes,
                        file_name="AETHER_Character_Story.mp4",
                        mime="video/mp4",
                    )
                except Exception as e:
                    st.error(f"Story video error: {e}")

# Display Chat History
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

# ChatGPT-Style Chat & Voice Input Bar
submission = st.chat_input(
    "Ask anything, describe your exam plan, type a topic for Cute Notes, or tap the mic...",
    accept_audio=True,
)

if submission:
    text_prompt = submission.text if getattr(submission, "text", None) else ""
    audio_file = submission.audio if getattr(submission, "audio", None) else None

    if not api_key:
        st.warning("Please configure your Google Gemini API Key first!")
    elif uploaded_image and not can_use_feature("photo", "Photo Question Solver", st.session_state.is_vip):
        pass
    elif "Cute Aesthetic Notes" in mode and not can_use_feature("cute_notes", "Cute Aesthetic Notes", st.session_state.is_vip):
        pass
    elif text_prompt or audio_file:
        with st.spinner("AETHER is crafting a detailed answer..."):
            try:
                client = genai.Client(api_key=api_key)

                if audio_file and not text_prompt:
                    audio_bytes = audio_file.getvalue()
                    transcribe_res = client.models.generate_content(
                        model="gemini-2.5-flash-lite",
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

                st.session_state.last_topic = user_query[:60]

                st.session_state.messages.append({"role": "user", "content": user_display})
                with st.chat_message("user"):
                    st.markdown(user_display)

                with st.chat_message("assistant"):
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
                            "1. 💬 Ask AETHER + Voice Tutor (Smart Memory)": (
                                "You are AETHER, a brilliant, thorough, super-smart AI teacher and assistant. "
                                "Never give tiny one-line answers! Give a comprehensive, well-structured, in-depth response with: "
                                "1) A clear, detailed explanation, 2) Key points or step-by-step breakdown with bullet points, "
                                "3) Real-world examples or exam tips, and 4) A quick summary takeaway."
                            ),
                            "3. 📸 [VIP] Photo Question Solver": (
                                "You are AETHER Photo Solver. Read the uploaded photo carefully and write a complete, "
                                "detailed, step-by-step solution showing every formula, intermediate calculation, and final answer clearly."
                            ),
                            "4. ⚔️ Interactive Quiz Battle": "You are AETHER Quiz Tutor. Provide a thorough, detailed explanation of the concept.",
                            "5. 🗂️ Notes → Flip Flashcards": "You are AETHER Revision Tutor. Provide a comprehensive, detailed summary.",
                            "6. 📅 Day-by-Day Study Planner": (
                                "You are AETHER Study Planner. Build a complete, detailed, realistic day-by-day study schedule "
                                "(Day 1, Day 2, Day 3...) tailored to the student's exam countdown, subjects, and daily hours, "
                                "including specific chapters, revision blocks, and practice tests."
                            ),
                            "8a. 🎀 [VIP] Cute Aesthetic Notes Maker": (
                                "You are AETHER Cute Notes Designer! Create comprehensive, long, super-aesthetic, easy-to-read study notes "
                                "with structured headings, cute emojis (🌸, 🎀, ✦, 📌, 💡, ✨), full definitions, detailed bullet points, "
                                "a 'Quick Summary Box', 'Important Exam Questions', and a clever memory trick."
                            ),
                            "9. 🎵 [VIP] Study Notes → Genre Song Studio": "You are AETHER Songwriter. Write catchy study lyrics.",
                            "10. 🎬 [VIP] Notes → Character Story Video": "You are AETHER Storyteller. Explain the concept as an engaging character story.",
                            "🎓 [VIP] All-Exam Master (Boards, JEE, NEET, CUET, UPSC)": (
                                "You are AETHER All-Exam Master. Give an in-depth, topper-level explanation, key formulas/concepts, "
                                "5 high-probability exam questions with complete step-by-step solutions, and exam strategy tips."
                            ),
                        }

                        history_context = "\n".join(
                            list(
                                f"{m['role']}: {m['content']}"
                                for m in st.session_state.messages[-6:]
                            )
                        )
                        full_prompt = (
                            f"System Role: {mode_instructions[mode]}\n\n"
                            f"Conversation History:\n{history_context}\n\n"
                            f"Student Request: {user_query}\n\n"
                            f"Provide a thorough, detailed, well-structured response:"
                        )

                        contents = list()
                        if uploaded_image and st.session_state.is_vip:
                            contents.append(Image.open(uploaded_image))
                        contents.append(full_prompt)

                        stream = client.models.generate_content_stream(
                            model="gemini-2.5-flash-lite",
                            contents=contents,
                            config=types.GenerateContentConfig(
                                max_output_tokens=4096,
                                thinking_config=types.ThinkingConfig(thinking_budget=0),
                            ),
                        )

                        def text_chunks():
                            for chunk in stream:
                                if getattr(chunk, "text", None):
                                    yield chunk.text

                        reply = st.write_stream(text_chunks())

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
                    if uploaded_image:
                        record_feature_use("photo")
                    if "Cute Aesthetic Notes" in mode:
                        record_feature_use("cute_notes")
                    st.rerun()

            except Exception as e:
                st.error(f"Error: {e}")



