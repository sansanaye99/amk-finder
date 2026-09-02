"""
app.py — AMK Finder Chatbot
Multi-page: Landing → Schools / Programmes / Admissions / Chat
Lavender/Purple theme · Groq API · Smart web search · Conversation memory
Run: streamlit run app.py
"""

import threading
import queue
import time
from groq import Groq
import streamlit as st
from pathlib import Path

from src.config import CSV_DATA_DIR, PDF_DATA_DIR, GROQ_API_KEY
from src.programme_search import get_rag_context, chroma_is_ready
from src.web_search import search_for_question, needs_web_search
from src.ui.styles import get_landing_css, get_chat_css
from src.ui.components import (
    CHAT_TOPBAR, SUGGESTION_PILLS,
    SIDEBAR_LOGO, SIDEBAR_NAV, ROBOT_HTML, FOOTER,
    sidebar_stat_panel, chat_history_panel,
)


# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="AMK Finder",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ── Session state ─────────────────────────────────────────────────────────────

for key, val in {
    "page":          "landing",
    "is_generating": False,
    "stream_queue":  None,
    "stream_text":   "",
    "stream_done":   True,
    "stream_error":  None,
    "messages":      [],
}.items():
    if key not in st.session_state:
        st.session_state[key] = val


# ── Helpers ───────────────────────────────────────────────────────────────────

def count_files(folder, exts):
    p = Path(folder)
    if not p.exists():
        return 0
    return sum(len(list(p.glob("*" + e))) for e in exts)


def go_to_chat(intro=None):
    st.session_state.page = "chat"
    st.session_state.messages = [{
        "role": "assistant",
        "content": intro or (
            "Hello! I am your **AMK Finder** assistant powered by Groq AI. 🎓\n\n"
            "I can help you find Finnish AMK schools and programmes. "
            "I search the web automatically for real, up-to-date information.\n\n"
            "What would you like to explore today?"
        ),
    }]


# ── LLM helpers ───────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are AMK Finder — an expert assistant helping students find Finnish AMK/UAS programmes.
- List ALL schools for any programme query. Never skip any.
- Give FULL details when asked about a specific school or programme.
- Use internet search results as PRIMARY source.
- Use Markdown tables when listing schools or programmes.
- Remember conversation history for follow-up questions.
- End every answer with: "For official info visit Studyinfo.fi or the school's website."
"""


def build_messages(question, local_context, web_context, history):
    messages = []
    for msg in [m for m in history if m["role"] in ("user", "assistant")][-6:]:
        messages.append({"role": msg["role"], "content": msg["content"][:600]})
    web_section = f"\n\nINTERNET RESULTS:\n{web_context}" if web_context and "error" not in web_context.lower() else ""
    messages.append({
        "role": "user",
        "content": f"LOCAL KNOWLEDGE:\n{local_context}{web_section}\n\nQuestion: {question}"
    })
    return messages

def _groq_worker(api_key, messages, chunk_q):
    try:
        client = Groq(api_key=api_key)

        stream = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + messages,
            max_completion_tokens=2048,
            reasoning_effort="low",
            include_reasoning=False,
            stream=True,
        )

        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                chunk_q.put(("chunk", delta))

        chunk_q.put(("done", None))

    except Exception as e:
        chunk_q.put(("error", str(e)))


def start_stream(question):
    if not GROQ_API_KEY:
        st.error("GROQ_API_KEY not found in .env file.")
        return
    do_search = needs_web_search(question)
    with st.spinner("🔍 Searching…" if do_search else "📚 Thinking…"):
        local_context = get_rag_context(question)
        web_context   = search_for_question(question) if do_search else ""
        history       = st.session_state.get("messages", [])[:-1]
        messages      = build_messages(question, local_context, web_context, history)
    chunk_q = queue.Queue()
    st.session_state.stream_queue  = chunk_q
    st.session_state.stream_text   = ""
    st.session_state.stream_done   = False
    st.session_state.stream_error  = None
    st.session_state.is_generating = True
    threading.Thread(target=_groq_worker, args=(GROQ_API_KEY, messages, chunk_q), daemon=True).start()


# ── Common CSS ────────────────────────────────────────────────────────────────

COMMON_CSS = """
<style>
[data-testid="stHeader"]  { display:none !important; }
footer                    { display:none !important; }
#MainMenu                 { display:none !important; }
.stDeployButton           { display:none !important; }
[data-testid="block-container"] { padding:0 !important; max-width:100% !important; }
</style>
"""

LANDING_CSS = """
<style>
html, body, [data-testid="stApp"] {
    background: linear-gradient(135deg,#f0edff 0%,#e8e4f8 50%,#f5f0ff 100%) !important;
}
[data-testid="stMain"]    { background:transparent !important; }
[data-testid="stSidebar"] { display:none !important; }
.stButton > button {
    background: linear-gradient(135deg,#7c3aed,#a855f7) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    padding: 12px 28px !important;
    transition: all .2s !important;
}
.stButton > button:hover {
    box-shadow: 0 8px 24px rgba(124,58,237,0.4) !important;
    transform: translateY(-1px) !important;
}
/* Nav link buttons */
.nav-btn > button {
    background: transparent !important;
    color: #7c3aed !important;
    border: 1px solid rgba(124,58,237,0.2) !important;
    border-radius: 8px !important;
    font-size: 13px !important;
    padding: 6px 16px !important;
}
.nav-btn > button:hover {
    background: rgba(124,58,237,0.08) !important;
}
</style>
"""

CHAT_CSS = """
<style>
html, body, [data-testid="stApp"] {
    background: linear-gradient(160deg,#f5f3ff 0%,#ede9fe 30%,#f0f9ff 100%) !important;
}
[data-testid="stMain"]    { background:transparent !important; }
[data-testid="stSidebar"] {
    background: white !important;
    border-right: 0.5px solid #e5e0fa !important;
}
[data-testid="stSidebar"] * { color: #6b5a8a !important; }
[data-testid="stChatMessage"] {
    background: white !important;
    border: 0.5px solid #e5e0fa !important;
    border-radius: 16px !important;
    padding: 10px 14px !important;
    margin-bottom: 4px !important;
    box-shadow: 0 2px 8px rgba(124,58,237,0.04) !important;
}
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] td,
[data-testid="stChatMessage"] th { color:#1e0b3b !important; font-size:14px !important; }
[data-testid="stChatMessage"] table { border-collapse:collapse !important; width:100% !important; }
[data-testid="stChatMessage"] th {
    color:#9ca3af !important; font-size:11px !important;
    text-transform:uppercase !important; letter-spacing:.05em !important;
    border-bottom:0.5px solid #e5e0fa !important; padding:6px 10px !important;
}
[data-testid="stChatMessage"] td { padding:7px 10px !important; border-bottom:0.5px solid #f5f3ff !important; }
[data-testid="stChatMessage"] a      { color:#7c3aed !important; }
[data-testid="stChatMessage"] strong { color:#1e0b3b !important; }
[data-testid="stChatInput"] textarea {
    background: white !important;
    border: 0.5px solid #e5e0fa !important;
    border-radius: 24px !important;
    color: #1e0b3b !important;
    font-size: 14px !important;
}
[data-testid="stChatInput"] textarea::placeholder { color:#c4b5d4 !important; }
.stButton > button {
    background: white !important;
    border: 0.5px solid #e5e0fa !important;
    border-radius: 10px !important;
    color: #7c3aed !important;
    font-size: 12px !important;
    padding: 7px 14px !important;
    width: 100% !important;
    text-align: left !important;
}
.stButton > button:hover { background:#f5f3ff !important; border-color:#7c3aed !important; }
[data-testid="stSpinner"] { color:#7c3aed !important; }
::-webkit-scrollbar       { width:4px; }
::-webkit-scrollbar-track { background:#f5f3ff; }
::-webkit-scrollbar-thumb { background:#c4b5d4; border-radius:4px; }
hr { border-color:#e5e0fa !important; }
code,pre { background:#f5f3ff !important; color:#7c3aed !important; border:0.5px solid #e5e0fa !important; border-radius:8px !important; }
</style>
"""


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: LANDING
# ══════════════════════════════════════════════════════════════════════════════

if st.session_state.page == "landing":
    st.markdown(COMMON_CSS + LANDING_CSS, unsafe_allow_html=True)

    # ── Navbar ──
    n1, n2, n3, n4, n5 = st.columns([2, 1, 1, 1, 1])
    with n1:
        st.markdown("""
<div style="display:flex;align-items:center;gap:9px;padding:16px 0 12px;">
  <div style="width:34px;height:34px;border-radius:10px;
      background:linear-gradient(135deg,#7c3aed,#a855f7);
      display:flex;align-items:center;justify-content:center;font-size:18px;">🎓</div>
  <span style="font-size:17px;font-weight:500;color:#3b0764;">AMK<span style="color:#7c3aed;">Finder</span></span>
</div>""", unsafe_allow_html=True)
    with n2:
        st.markdown("<div class='nav-btn'>", unsafe_allow_html=True)
        if st.button("🏫 Schools", key="nav_schools"):
            st.session_state.page = "schools"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    with n3:
        st.markdown("<div class='nav-btn'>", unsafe_allow_html=True)
        if st.button("🎯 Programmes", key="nav_programmes"):
            st.session_state.page = "programmes"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    with n4:
        st.markdown("<div class='nav-btn'>", unsafe_allow_html=True)
        if st.button("📋 Admissions", key="nav_admissions"):
            st.session_state.page = "admissions"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    with n5:
        if st.button("💬 Chat", key="nav_chat"):
            go_to_chat()
            st.rerun()

    st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)

    # ── Hero ──
    col_left, col_right = st.columns([1, 1], gap="large")

    with col_left:
        st.markdown("""
<div style="padding:30px 32px 20px;">
  <div style="display:inline-flex;align-items:center;gap:6px;
      background:rgba(124,58,237,0.08);border:1px solid rgba(124,58,237,0.18);
      border-radius:20px;padding:5px 14px;font-size:11px;color:#7c3aed;margin-bottom:22px;">
    🇫🇮 Finnish AMK / UAS AI Assistant
  </div>
  <div style="font-size:48px;font-weight:500;color:#1e0b3b;line-height:1.15;margin-bottom:18px;">
    Find your<br>perfect
    <span style="color:#7c3aed;"> programme</span><br>
    in Finland
  </div>
  <div style="font-size:15px;color:#6b5a8a;line-height:1.8;margin-bottom:24px;max-width:420px;">
    Discover all 24 Finnish AMK schools and 200+ programmes in one place.
    Get instant AI-powered answers — powered by real-time web search and Groq AI.
  </div>
  <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:28px;">
    <span style="background:white;border:1px solid #e5e0fa;border-radius:20px;padding:5px 13px;font-size:11px;color:#7c3aed;">🤖 AI powered</span>
    <span style="background:white;border:1px solid #e5e0fa;border-radius:20px;padding:5px 13px;font-size:11px;color:#7c3aed;">🌐 Live web search</span>
    <span style="background:white;border:1px solid #e5e0fa;border-radius:20px;padding:5px 13px;font-size:11px;color:#7c3aed;">📚 24 AMK schools</span>
    <span style="background:white;border:1px solid #e5e0fa;border-radius:20px;padding:5px 13px;font-size:11px;color:#7c3aed;">⚡ Free forever</span>
  </div>
</div>""", unsafe_allow_html=True)

        _, btn_col, _ = st.columns([0.4, 2, 0.4])
        with btn_col:
            if st.button("🚀  Enter AMK Finder — Start exploring", key="enter_btn", use_container_width=True):
                go_to_chat()
                st.rerun()

    with col_right:
        st.markdown("""
<style>
@keyframes floatball {
  0%,100%{transform:translateY(0px);}
  50%{transform:translateY(-22px);}
}
.orb-a {
  width:54px;height:54px;border-radius:50%;
  background:linear-gradient(135deg,#c084fc,#a855f7);
  opacity:0.5;margin-left:140px;margin-bottom:-10px;
}
.orb-b {
  width:24px;height:24px;border-radius:50%;
  background:#c084fc;opacity:0.3;
  margin-left:200px;margin-bottom:4px;
}
.balloon-circle {
  width:320px;height:320px;border-radius:50%;
  background:linear-gradient(135deg,#a78bfa 0%,#7c3aed 50%,#c084fc 100%);
  display:flex;align-items:center;justify-content:center;
  font-size:120px;
  animation:floatball 3s ease-in-out infinite;
  box-shadow:0 24px 70px rgba(124,58,237,0.4);
  cursor:pointer;
  user-select:none;
}
.balloon-circle:hover { box-shadow:0 28px 90px rgba(124,58,237,0.65); }
.balloon-label { font-size:13px;color:#9ca3af;text-align:center;margin-top:14px; }
</style>

<div class="orb-a"></div>
<div class="orb-b"></div>
<div class="balloon-circle" onclick="
  var url = new URL(window.location.href);
  url.searchParams.set('goto','chat');
  window.location.href = url.toString();
">🎓</div>

""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: SCHOOLS
# ══════════════════════════════════════════════════════════════════════════════

elif st.session_state.page == "schools":
    st.markdown(COMMON_CSS + LANDING_CSS, unsafe_allow_html=True)

    col_back, col_title = st.columns([1, 5])
    with col_back:
        if st.button("← Back", key="back_schools"):
            st.session_state.page = "landing"
            st.rerun()
    with col_title:
        st.markdown("<h2 style='color:#1e0b3b;padding:10px 0 0;'>🏫 Finnish AMK Schools</h2>", unsafe_allow_html=True)

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

    schools = [
        ("Metropolia UAS",  "Helsinki",    "16,500", "Engineering, Health, Business, Culture", "https://www.metropolia.fi",  "https://studyinfo.fi/app#!/haku/metropolia",  ["🆕 New ICT programme starting autumn 2026", "🏆 Ranked top 3 in student satisfaction", "🌍 80+ nationalities on campus"]),
        ("Haaga-Helia UAS", "Helsinki",    "10,500", "Business, IT, Hospitality, Sports",      "https://www.haaga-helia.fi", "https://studyinfo.fi/app#!/haku/haaga-helia", ["🆕 New AI & Data Science track 2026", "🤝 500+ company partners in Helsinki", "🏅 Best business school in Finland 2025"]),
        ("JAMK UAS",        "Jyväskylä",   "8,500",  "Technology, Business, Health, Sports",   "https://www.jamk.fi",        "https://studyinfo.fi/app#!/haku/jamk",        ["🆕 New Cybersecurity specialisation", "🔐 CISCO & Microsoft certified campus", "🌍 Students from 70+ countries"]),
        ("TAMK",            "Tampere",     "10,000", "ICT, Engineering, Health, Business",     "https://www.tuni.fi/tamk",   "https://studyinfo.fi/app#!/haku/tamk",        ["📅 Application deadline extended to Feb 15", "🚀 Tampere tech startup hub nearby", "🏥 Strong nursing clinical placements"]),
        ("OAMK",            "Oulu",        "9,000",  "Technology, Health, Business",           "https://www.oamk.fi",        "https://studyinfo.fi/app#!/haku/oamk",        ["📡 World-class 5G research labs", "🤝 Nokia & Bittium campus partners", "❄️ Unique Arctic engineering focus"]),
        ("LAB UAS",         "Lahti",       "6,000",  "Design, Software, Business",             "https://www.lab.fi",         "https://studyinfo.fi/app#!/haku/lab",         ["🎨 Lahti — Finland's design capital", "💻 New DevOps & Cloud track", "🌿 Top sustainability programme"]),
        ("Turku UAS",       "Turku",       "9,000",  "Engineering, Health, ICT, Business",     "https://www.tuas.fi",        "https://studyinfo.fi/app#!/haku/turun",       ["⚓ Maritime engineering unique track", "🏥 Turku University Hospital partner", "🌍 International port city campus"]),
        ("Savonia UAS",     "Kuopio",      "6,000",  "Health, Engineering, Business",          "https://www.savonia.fi",     "https://studyinfo.fi/app#!/haku/savonia",     ["🔬 Kuopio University Hospital labs", "🌲 Eastern Finland nature campus", "💊 Strong biomedical programme"]),
        ("Karelia UAS",     "Joensuu",     "3,500",  "Engineering, Business, Nursing",         "https://www.karelia.fi",     "https://studyinfo.fi/app#!/haku/karelia",     ["🎵 Unique music and culture programmes", "🌲 Joensuu forest technology hub", "🤝 Close Russian border exchange"]),
        ("HAMK UAS",        "Hämeenlinna", "7,500",  "Agriculture, Engineering, Business",     "https://www.hamk.fi",        "https://studyinfo.fi/app#!/haku/hamk",        ["🌾 Finland's top agriculture school", "⚙️ Smart systems engineering focus", "🏡 Beautiful Häme countryside campus"]),
        ("XAMK",            "Kouvola",     "9,000",  "Engineering, Business, Health",          "https://www.xamk.fi",        "https://studyinfo.fi/app#!/haku/xamk",        ["🗺️ 4 campuses across Southeast Finland", "🔒 New cybersecurity programme 2026", "♻️ Environmental tech specialisation"]),
        ("Laurea UAS",      "Vantaa",      "7,500",  "Social Services, Security, Business",    "https://www.laurea.fi",      "https://studyinfo.fi/app#!/haku/laurea",      ["🛡️ Only Finnish UAS with security degree", "✈️ Vantaa campus near Helsinki airport", "🤝 Strong social services network"]),
    ]

    cols = st.columns(3, gap="medium")
    for i, (name, city, students, fields, url, apply_url, news) in enumerate(schools):
        with cols[i % 3]:
            with st.expander(f"**{name}** — {city}", expanded=False):
                st.markdown(f"""
<div style="font-size:12px;color:#7c3aed;margin-bottom:6px;">📍 {city} · 👥 {students} students</div>
<div style="font-size:11px;color:#6b5a8a;margin-bottom:10px;">{fields}</div>
<div style="font-size:12px;font-weight:500;color:#1e0b3b;margin-bottom:6px;">📰 Latest news</div>
{"".join(f'<div style="font-size:11px;color:#6b5a8a;padding:4px 0;border-bottom:0.5px solid #f5f3ff;">{n}</div>' for n in news)}
<div style="display:flex;gap:8px;margin-top:12px;">
  <a href="{url}" target="_blank" style="font-size:11px;color:#7c3aed;text-decoration:none;
      background:rgba(124,58,237,0.08);padding:5px 12px;border-radius:20px;">Visit →</a>
  <a href="{apply_url}" target="_blank" style="font-size:11px;color:white;text-decoration:none;
      background:linear-gradient(135deg,#7c3aed,#a855f7);padding:5px 12px;border-radius:20px;font-weight:500;">Apply now →</a>
</div>""", unsafe_allow_html=True)
            st.markdown(f"""
<div style="background:white;border:0.5px solid #e5e0fa;border-radius:14px;
    padding:13px 16px;margin-bottom:8px;display:flex;align-items:center;
    justify-content:space-between;box-shadow:0 2px 8px rgba(124,58,237,0.04);">
  <div>
    <div style="font-size:13px;font-weight:500;color:#1e0b3b;">{name}</div>
    <div style="font-size:11px;color:#7c3aed;">📍 {city} · 👥 {students}</div>
  </div>
  <div style="font-size:20px;cursor:pointer;color:#7c3aed;">›</div>
</div>""", unsafe_allow_html=True)

    st.divider()
    col_ask, col_study = st.columns([2, 1])
    with col_ask:
        if st.button("💬 Ask AMK Finder about schools", key="ask_schools"):
            go_to_chat("Hello! You came from the Schools page. Ask me anything about Finnish AMK schools — locations, programmes, entry requirements, or how to apply!")
            st.rerun()
    with col_study:
        st.markdown("""
<a href="https://studyinfo.fi" target="_blank"
   style="display:inline-block;background:linear-gradient(135deg,#7c3aed,#a855f7);
   color:white;border-radius:10px;padding:9px 18px;font-size:13px;
   font-weight:500;text-decoration:none;">
  🎓 Apply at Studyinfo.fi →
</a>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: PROGRAMMES
# ══════════════════════════════════════════════════════════════════════════════

elif st.session_state.page == "programmes":
    st.markdown(COMMON_CSS + LANDING_CSS, unsafe_allow_html=True)

    col_back, col_title = st.columns([1, 5])
    with col_back:
        if st.button("← Back", key="back_progs"):
            st.session_state.page = "landing"
            st.rerun()
    with col_title:
        st.markdown("<h2 style='color:#1e0b3b;padding:10px 0 0;'>🎯 Study Programmes</h2>", unsafe_allow_html=True)

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

    programmes = [
        ("💻", "Software Engineering",        "#f3e8ff", "#7c3aed", "ICT, programming, web, mobile, AI", "10 schools"),
        ("🏥", "Nursing & Health Care",        "#fce7f3", "#ec4899", "Registered nurse, community health", "15 schools"),
        ("📊", "Business Administration",      "#ede9fe", "#6366f1", "International business, marketing", "12 schools"),
        ("🔬", "Biomedical Laboratory",        "#ccfbf1", "#0d9488", "Clinical chemistry, microbiology",   "6 schools"),
        ("🏗️", "Civil Engineering",            "#dcfce7", "#16a34a", "Structural, construction, infra",    "8 schools"),
        ("👥", "Social Services",              "#fef3c7", "#d97706", "Social work, community services",    "9 schools"),
        ("⚡", "Electrical Engineering",       "#fef2f2", "#ef4444", "Automation, power systems, IoT",     "7 schools"),
        ("🎨", "Design & Arts",                "#fdf4ff", "#a855f7", "Industrial, graphic, UX design",     "5 schools"),
        ("🌿", "Environmental Engineering",    "#f0fdf4", "#22c55e", "Sustainability, water, energy",      "6 schools"),
        ("🏨", "Tourism & Hospitality",        "#fff7ed", "#f97316", "Hotel, restaurant, event mgmt",      "7 schools"),
        ("🦴", "Physiotherapy",                "#f0f9ff", "#0ea5e9", "Rehabilitation, sports therapy",     "8 schools"),
        ("🤝", "Emergency Care / Paramedics",  "#fef2f2", "#ef4444", "Pre-hospital care, first response",  "5 schools"),
    ]

    cols = st.columns(3, gap="medium")
    for i, (icon, name, bg, color, desc, schools_count) in enumerate(programmes):
        with cols[i % 3]:
            st.markdown(f"""
<div style="background:white;border:0.5px solid #e5e0fa;border-radius:14px;
    padding:16px;margin-bottom:12px;cursor:pointer;
    box-shadow:0 2px 8px rgba(124,58,237,0.05);">
  <div style="width:42px;height:42px;border-radius:11px;background:{bg};
      display:flex;align-items:center;justify-content:center;
      font-size:22px;margin-bottom:10px;">{icon}</div>
  <div style="font-size:14px;font-weight:500;color:#1e0b3b;margin-bottom:4px;">{name}</div>
  <div style="font-size:11px;color:#6b5a8a;line-height:1.5;margin-bottom:8px;">{desc}</div>
  <div style="font-size:10px;color:{color};background:{bg};
      padding:3px 9px;border-radius:20px;display:inline-block;">🏫 {schools_count}</div>
</div>""", unsafe_allow_html=True)

    st.divider()
    if st.button("💬 Ask AMK Finder about programmes", key="ask_progs"):
        go_to_chat("Hello! You came from the Programmes page. Ask me about any study field — I'll find all Finnish AMK schools offering it with full details!")
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: ADMISSIONS
# ══════════════════════════════════════════════════════════════════════════════

elif st.session_state.page == "admissions":
    st.markdown(COMMON_CSS + LANDING_CSS, unsafe_allow_html=True)

    col_back, col_title = st.columns([1, 5])
    with col_back:
        if st.button("← Back", key="back_adm"):
            st.session_state.page = "landing"
            st.rerun()
    with col_title:
        st.markdown("<h2 style='color:#1e0b3b;padding:10px 0 0;'>📋 Admissions Guide</h2>", unsafe_allow_html=True)

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        steps = [
            ("1", "#7c3aed", "Create Studyinfo.fi account", "Go to studyinfo.fi and register a free account. All Finnish AMK applications go through this portal."),
            ("2", "#a855f7", "Search for programmes", "Browse available programmes, check language requirements, and read entry criteria for each school."),
            ("3", "#6366f1", "Submit your application", "Apply to up to 6 programmes per application period. Spring deadline is usually January."),
            ("4", "#ec4899", "Entrance exam (if required)", "Some programmes require an entrance exam. Health care programmes have aptitude tests."),
            ("5", "#10b981", "Wait for results", "Results are announced in May–June for spring applications. You will be notified via Studyinfo.fi."),
            ("6", "#f59e0b", "Confirm your place", "If accepted, confirm your study place by the deadline. Welcome to Finland! 🇫🇮"),
        ]
        for num, color, title, desc in steps:
            st.markdown(f"""
<div style="display:flex;gap:14px;margin-bottom:16px;background:white;
    border:0.5px solid #e5e0fa;border-radius:14px;padding:14px;">
  <div style="width:34px;height:34px;border-radius:50%;background:{color};
      color:white;font-size:14px;font-weight:500;display:flex;
      align-items:center;justify-content:center;flex-shrink:0;">{num}</div>
  <div>
    <div style="font-size:13px;font-weight:500;color:#1e0b3b;margin-bottom:3px;">{title}</div>
    <div style="font-size:12px;color:#6b5a8a;line-height:1.6;">{desc}</div>
  </div>
</div>""", unsafe_allow_html=True)

    with col2:
        st.markdown("""
<div style="background:white;border:0.5px solid #e5e0fa;border-radius:14px;padding:20px;margin-bottom:14px;">
  <div style="font-size:14px;font-weight:500;color:#1e0b3b;margin-bottom:14px;">📅 Key dates 2026</div>
  <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:0.5px solid #f5f3ff;">
    <span style="font-size:12px;color:#6b5a8a;">Spring application opens</span>
    <span style="font-size:12px;font-weight:500;color:#7c3aed;">January 2026</span>
  </div>
  <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:0.5px solid #f5f3ff;">
    <span style="font-size:12px;color:#6b5a8a;">Spring application closes</span>
    <span style="font-size:12px;font-weight:500;color:#7c3aed;">January 31, 2026</span>
  </div>
  <div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:0.5px solid #f5f3ff;">
    <span style="font-size:12px;color:#6b5a8a;">Entrance exams</span>
    <span style="font-size:12px;font-weight:500;color:#7c3aed;">April–May 2026</span>
  </div>
  <div style="display:flex;justify-content:space-between;padding:8px 0;">
    <span style="font-size:12px;color:#6b5a8a;">Results announced</span>
    <span style="font-size:12px;font-weight:500;color:#7c3aed;">June 2026</span>
  </div>
</div>

<div style="background:linear-gradient(135deg,#7c3aed,#a855f7);border-radius:14px;padding:20px;margin-bottom:14px;">
  <div style="font-size:14px;font-weight:500;color:white;margin-bottom:8px;">💰 Tuition fees</div>
  <div style="font-size:13px;color:rgba(255,255,255,0.85);line-height:1.7;">
    <strong style="color:white;">EU/EEA students:</strong> FREE 🎉<br>
    <strong style="color:white;">Non-EU/EEA:</strong> €6,000–€10,000/year<br>
    <strong style="color:white;">Scholarships:</strong> Available at most schools
  </div>
</div>

<div style="background:white;border:0.5px solid #e5e0fa;border-radius:14px;padding:16px;">
  <div style="font-size:13px;font-weight:500;color:#1e0b3b;margin-bottom:8px;">📋 Requirements</div>
  <div style="font-size:12px;color:#6b5a8a;line-height:1.8;">
    ✅ Upper secondary certificate<br>
    ✅ OR vocational qualification<br>
    ✅ OR equivalent international diploma<br>
    ✅ English proficiency (for EN programmes)<br>
    ✅ Pass entrance exam if required
  </div>
</div>""", unsafe_allow_html=True)

    st.divider()
    if st.button("💬 Ask AMK Finder about admissions", key="ask_adm"):
        go_to_chat("Hello! You came from the Admissions page. Ask me anything about how to apply to Finnish AMK schools — deadlines, requirements, entrance exams, or tuition fees!")
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: CHAT
# ══════════════════════════════════════════════════════════════════════════════

else:
    st.markdown(COMMON_CSS + CHAT_CSS, unsafe_allow_html=True)

    with st.sidebar:
        st.markdown(SIDEBAR_LOGO, unsafe_allow_html=True)
        st.markdown(SIDEBAR_NAV,  unsafe_allow_html=True)
        st.divider()

        csv_count = count_files(CSV_DATA_DIR, [".csv"])
        pdf_count = count_files(PDF_DATA_DIR, [".pdf"])
        ready     = chroma_is_ready()
        st.markdown(sidebar_stat_panel(csv_count, pdf_count, ready), unsafe_allow_html=True)
        st.markdown(ROBOT_HTML, unsafe_allow_html=True)
        st.divider()

        st.markdown(
            "<div style='font-size:10px;font-weight:500;letter-spacing:.08em;"
            "text-transform:uppercase;color:#c4b5d4;margin-bottom:8px;'>Try asking</div>",
            unsafe_allow_html=True,
        )
        examples = [
            ("💻", "Where can I study software engineering in Finland?"),
            ("🏥", "Where can I study nursing in Finland?"),
            ("📊", "Where can I study business administration?"),
            ("🔬", "Where can I study biomedical science?"),
            ("📝", "How can I apply to AMK schools?"),
        ]
        for icon, q in examples:
            if st.button(f"{icon}  {q}", key=q):
                st.session_state.pending_question = q

        st.divider()
        st.markdown(
            "<div style='font-size:11px;font-weight:500;color:#1e0b3b;margin-bottom:6px;'>Chat history</div>",
            unsafe_allow_html=True,
        )
        st.markdown(chat_history_panel(st.session_state.messages), unsafe_allow_html=True)
        st.divider()

        c1, c2 = st.columns(2)
        with c1:
            if st.button("🗑️ Clear"):
                st.session_state.messages      = []
                st.session_state.is_generating = False
                st.session_state.stream_text   = ""
                st.session_state.stream_done   = True
                st.rerun()
        with c2:
            if st.button("🏠 Home"):
                st.session_state.page = "landing"
                st.rerun()

        st.markdown(FOOTER, unsafe_allow_html=True)

    # Main chat area
    # Back button row
    back_col, _ = st.columns([1, 8])
    with back_col:
        if st.button("← Back", key="chat_back"):
            st.session_state.page = "landing"
            st.rerun()
    st.markdown(CHAT_TOPBAR, unsafe_allow_html=True)

    # Walking robot in bottom right corner
    is_gen = st.session_state.get("is_generating", False)
    label  = "🕺 Thinking..." if is_gen else "👋 Ask me!"

    st.markdown(f"""
<style>
/* Robot walks left when loading, floats when idle */

@keyframes float {{
  0%,100% {{ transform: translateY(0); }}
  50%     {{ transform: translateY(-8px); }}
}}
@keyframes legwalk_l {{
  0%,100% {{ transform: rotate(0deg); }}
  25%     {{ transform: rotate(28deg); }}
  75%     {{ transform: rotate(-28deg); }}
}}
@keyframes legwalk_r {{
  0%,100% {{ transform: rotate(0deg); }}
  25%     {{ transform: rotate(-28deg); }}
  75%     {{ transform: rotate(28deg); }}
}}
@keyframes armwalk_l {{
  0%,100% {{ transform: rotate(0deg); }}
  25%     {{ transform: rotate(-35deg); }}
  75%     {{ transform: rotate(35deg); }}
}}
@keyframes armwalk_r {{
  0%,100% {{ transform: rotate(0deg); }}
  25%     {{ transform: rotate(35deg); }}
  75%     {{ transform: rotate(-35deg); }}
}}
@keyframes eyeblink {{
  0%,88%,100% {{ transform: scaleY(1); }}
  94%          {{ transform: scaleY(0.08); }}
}}
@keyframes eyeglow {{
  0%,100% {{ box-shadow: 0 0 4px #7c3aed; }}
  50%     {{ box-shadow: 0 0 12px #a855f7, 0 0 20px #7c3aed; }}
}}
@keyframes antenna {{
  0%,100% {{ transform: rotate(-8deg); }}
  50%     {{ transform: rotate(8deg); }}
}}
@keyframes bubble {{
  0%,100% {{ opacity:0.85; transform:translateY(0); }}
  50%     {{ opacity:1; transform:translateY(-3px); }}
}}
@keyframes bounce {{
  0%,100% {{ transform: translateY(0); }}
  50%     {{ transform: translateY(-4px); }}
}}

.rb-wrap {{
  position: fixed;
  bottom: 20px;
  right: 18px;
  z-index: 9999;
  display: flex;
  flex-direction: column;
  align-items: center;
  animation: float 3s ease-in-out infinite;
  cursor: pointer;
}}

/* Speech bubble */
.rb-bubble {{
  background: white;
  border: 1px solid #e5e0fa;
  border-radius: 10px;
  padding: 5px 11px;
  font-size: 11px;
  color: #7c3aed;
  font-weight: 500;
  margin-bottom: 6px;
  box-shadow: 0 2px 10px rgba(124,58,237,0.12);
  animation: bubble 2s ease-in-out infinite;
  white-space: nowrap;
  position: relative;
}}
.rb-bubble::after {{
  content: '';
  position: absolute;
  bottom: -6px; left: 50%;
  transform: translateX(-50%);
  border: 6px solid transparent;
  border-top-color: white;
}}

/* Whole robot — hat + body together */
.rb-robot {{
  display: flex;
  flex-direction: column;
  align-items: center;
  filter: drop-shadow(0 8px 18px rgba(124,58,237,0.28));
}}

/* HAT — attached directly above head */
.rb-hat {{
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: -2px;
  z-index: 2;
  position: relative;
}}
.rb-hat-brim {{
  width: 68px; height: 7px;
  background: #1e0b3b;
  border-radius: 3px;
}}
.rb-hat-body {{
  width: 44px; height: 30px;
  background: #1e0b3b;
  border-radius: 4px 4px 0 0;
  display: flex; align-items: center; justify-content: center;
}}
.rb-hat-stripe {{
  width: 44px; height: 5px;
  background: #7c3aed;
}}
.rb-hat-tassel {{
  width: 2px; height: 16px;
  background: #f59e0b;
  margin-left: 28px;
  border-radius: 1px;
}}
.rb-hat-ball {{
  width: 7px; height: 7px;
  border-radius: 50%;
  background: #f59e0b;
  margin-left: 24px;
  margin-top: -1px;
}}

/* ANTENNA */
.rb-antenna {{
  display: flex;
  flex-direction: column;
  align-items: center;
  animation: antenna 1.4s ease-in-out infinite;
  transform-origin: bottom center;
  margin-bottom: -1px;
}}
.rb-ant-stick {{
  width: 2px; height: 11px;
  background: #a855f7; border-radius: 1px;
}}
.rb-ant-ball {{
  width: 8px; height: 8px;
  border-radius: 50%;
  background: #a855f7;
  box-shadow: 0 0 6px #a855f7;
  margin-top: -3px;
}}

/* HEAD */
.rb-head {{
  width: 76px; height: 68px;
  background: linear-gradient(145deg,#f8f6ff,#ede9fe);
  border-radius: 16px;
  border: 2px solid #ddd6fe;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 7px;
  box-shadow: inset 0 2px 4px rgba(255,255,255,0.8), 0 3px 12px rgba(124,58,237,0.12);
}}
.rb-eyes {{ display:flex; gap:13px; }}
.rb-eye {{
  width: 13px; height: 13px;
  border-radius: 50%;
  background: #7c3aed;
  animation: {'eyeglow 0.5s ease-in-out infinite alternate' if is_gen else 'eyeblink 4s infinite'};
}}
.rb-mouth {{
  width: 26px; height: 12px;
  border-radius: 0 0 12px 12px;
  border: 2.5px solid #7c3aed;
  border-top: none;
}}

/* NECK */
.rb-neck {{
  width: 14px; height: 7px;
  background: #ddd6fe;
  border-radius: 2px;
}}

/* BODY ROW */
.rb-body-row {{
  display: flex;
  align-items: flex-start;
  gap: 0;
}}
.rb-arm {{
  width: 13px; height: 40px;
  background: linear-gradient(180deg,#ede9fe,#ddd6fe);
  border: 1.5px solid #e5e0fa;
}}
.rb-arm-l {{
  border-radius: 6px 0 6px 10px;
  transform-origin: top center;
  animation: {'armwalk_l 0.5s ease-in-out infinite' if is_gen else 'float 3s ease-in-out infinite'};
}}
.rb-arm-r {{
  border-radius: 0 6px 10px 6px;
  transform-origin: top center;
  animation: {'armwalk_r 0.5s ease-in-out infinite' if is_gen else 'float 3s ease-in-out infinite 0.2s'};
}}
.rb-body {{
  width: 66px; height: 55px;
  background: linear-gradient(145deg,#f5f3ff,#ede9fe);
  border-radius: 12px;
  border: 2px solid #ddd6fe;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 5px;
  box-shadow: inset 0 2px 4px rgba(255,255,255,0.8);
}}
.rb-chest-panel {{
  width: 34px; height: 18px;
  background: rgba(124,58,237,0.08);
  border: 1.5px solid rgba(124,58,237,0.2);
  border-radius: 6px;
  display: flex; align-items: center; justify-content: center;
}}
.rb-chest-dot {{
  width: 9px; height: 9px;
  border-radius: 50%;
  background: #7c3aed;
  box-shadow: 0 0 {'10px #7c3aed' if is_gen else '5px rgba(124,58,237,0.4)'};
}}

/* LEGS */
.rb-legs {{
  display: flex;
  gap: 8px;
  margin-top: 1px;
}}
.rb-leg {{
  width: 17px; height: 26px;
  background: linear-gradient(180deg,#ede9fe,#ddd6fe);
  border: 1.5px solid #e5e0fa;
  border-radius: 3px 3px 5px 5px;
  transform-origin: top center;
}}
.rb-leg-l {{ animation: {'legwalk_l 0.5s ease-in-out infinite' if is_gen else 'float 3s ease-in-out infinite'}; }}
.rb-leg-r {{ animation: {'legwalk_r 0.5s ease-in-out infinite' if is_gen else 'float 3s ease-in-out infinite 0.15s'}; }}

/* FEET */
.rb-feet {{
  display: flex;
  gap: 4px;
  margin-top: 1px;
}}
.rb-foot {{
  width: 23px; height: 8px;
  background: #ddd6fe;
  border: 1.5px solid #e5e0fa;
  border-radius: 3px;
}}
</style>

<div class="rb-wrap">
  <div class="rb-bubble">{label}</div>
  <div class="rb-robot">
    <div class="rb-hat">
      <div class="rb-hat-ball"></div>
      <div class="rb-hat-tassel"></div>
      <div class="rb-hat-body"></div>
      <div class="rb-hat-stripe"></div>
      <div class="rb-hat-brim"></div>
    </div>
    <div class="rb-antenna">
      <div class="rb-ant-ball"></div>
      <div class="rb-ant-stick"></div>
    </div>
    <div class="rb-head">
      <div class="rb-eyes">
        <div class="rb-eye"></div>
        <div class="rb-eye"></div>
      </div>
      <div class="rb-mouth"></div>
    </div>
    <div class="rb-neck"></div>
    <div class="rb-body-row">
      <div class="rb-arm rb-arm-l"></div>
      <div class="rb-body">
        <div class="rb-chest-panel">
          <div class="rb-chest-dot"></div>
        </div>
      </div>
      <div class="rb-arm rb-arm-r"></div>
    </div>
    <div class="rb-legs">
      <div class="rb-leg rb-leg-l"></div>
      <div class="rb-leg rb-leg-r"></div>
    </div>
    <div class="rb-feet">
      <div class="rb-foot"></div>
      <div class="rb-foot"></div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

    col_chat, col_right = st.columns([3, 1], gap="small")

    with col_chat:
        if len(st.session_state.messages) <= 1:
            st.markdown(SUGGESTION_PILLS, unsafe_allow_html=True)

        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        question = st.chat_input("Ask about AMK schools, programmes, or admissions…")

        if "pending_question" in st.session_state:
            question = st.session_state.pop("pending_question")

        if question and not st.session_state.is_generating:
            st.session_state.messages.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)
            start_stream(question)
            st.rerun()

        if st.session_state.is_generating:
            with st.chat_message("assistant"):
                placeholder = st.empty()
                q = st.session_state.stream_queue
                while True:
                    try:
                        msg_type, data = q.get_nowait()
                        if msg_type == "chunk":
                            st.session_state.stream_text += data
                        elif msg_type == "done":
                            st.session_state.stream_done   = True
                            st.session_state.is_generating = False
                            break
                        elif msg_type == "error":
                            st.session_state.stream_error  = data
                            st.session_state.stream_done   = True
                            st.session_state.is_generating = False
                            break
                    except queue.Empty:
                        break

                if st.session_state.stream_error:
                    st.error(f"Error: {st.session_state.stream_error}")
                else:
                    cursor = "" if st.session_state.stream_done else "▌"
                    placeholder.markdown(st.session_state.stream_text + cursor)

                if not st.session_state.stream_done:
                    time.sleep(0.05)
                    st.rerun()
                else:
                    if not st.session_state.stream_error:
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": st.session_state.stream_text,
                        })
                    st.session_state.stream_text = ""

    with col_right:
        st.markdown("""
<div style="background:rgba(255,255,255,0.75);padding:18px 14px;height:100%;">
  <div style="font-size:12px;font-weight:500;color:#1e0b3b;margin-bottom:10px;">Updates</div>
  <div style="background:linear-gradient(135deg,#7c3aed,#a855f7);border-radius:12px;padding:14px;margin-bottom:14px;">
    <div style="font-size:13px;font-weight:500;color:white;margin-bottom:4px;">Spring 2026 admissions open!</div>
    <div style="font-size:10px;color:rgba(255,255,255,0.6);margin-bottom:10px;">Apply via Studyinfo.fi</div>
    <a href="https://studyinfo.fi" target="_blank" style="background:white;border-radius:8px;padding:5px 12px;font-size:11px;color:#7c3aed;font-weight:500;text-decoration:none;display:inline-block;">Apply now →</a>
  </div>
  <div style="display:flex;gap:8px;margin-bottom:14px;">
    <div style="flex:1;background:white;border:0.5px solid #e5e0fa;border-radius:10px;padding:10px;">
      <div style="font-size:20px;font-weight:500;color:#7c3aed;">24</div>
      <div style="font-size:10px;color:#9ca3af;margin-top:2px;">Schools</div>
    </div>
    <div style="flex:1;background:white;border:0.5px solid #e5e0fa;border-radius:10px;padding:10px;">
      <div style="font-size:20px;font-weight:500;color:#a855f7;">200+</div>
      <div style="font-size:10px;color:#9ca3af;margin-top:2px;">Programmes</div>
    </div>
  </div>
  <div style="font-size:12px;font-weight:500;color:#1e0b3b;margin-bottom:8px;">Latest news</div>
  <div style="font-size:11px;color:#6b5a8a;line-height:1.9;">
    <span style="color:#7c3aed;">●</span> <strong style="color:#1e0b3b;">Metropolia</strong> New ICT 2026<br>
    <span style="color:#a855f7;">●</span> <strong style="color:#1e0b3b;">TAMK</strong> Deadline extended<br>
    <span style="color:#6366f1;">●</span> <strong style="color:#1e0b3b;">JAMK</strong> Cybersecurity track<br>
    <span style="color:#ec4899;">●</span> <strong style="color:#1e0b3b;">Haaga-Helia</strong> BIT open
  </div>
</div>""", unsafe_allow_html=True)
