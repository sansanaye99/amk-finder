"""
components.py — Landing page + Chat page HTML components
"""

LANDING_PAGE = """
<div style="min-height:100vh;display:flex;flex-direction:column;padding:0;">

  <!-- Navbar -->
  <div style="display:flex;align-items:center;gap:10px;padding:20px 48px;
      background:rgba(255,255,255,0.6);backdrop-filter:blur(8px);
      border-bottom:0.5px solid rgba(124,58,237,0.1);">
    <div style="width:34px;height:34px;border-radius:10px;
        background:linear-gradient(135deg,#7c3aed,#a855f7);
        display:flex;align-items:center;justify-content:center;font-size:18px;">🎓</div>
    <div style="font-size:16px;font-weight:500;color:#3b0764;">AMK<span style="color:#7c3aed;">Finder</span></div>
    <div style="margin-left:auto;display:flex;gap:28px;align-items:center;">
      <span style="font-size:13px;color:#7c3aed;cursor:pointer;">Schools</span>
      <span style="font-size:13px;color:#7c3aed;cursor:pointer;">Programmes</span>
      <span style="font-size:13px;color:#7c3aed;cursor:pointer;">Admissions</span>
    </div>
  </div>

  <!-- Hero -->
  <div style="display:flex;align-items:center;flex:1;padding:40px 48px;gap:40px;min-height:calc(100vh - 80px);">

    <!-- Left -->
    <div style="flex:1;max-width:520px;">
      <div style="display:inline-flex;align-items:center;gap:6px;
          background:rgba(124,58,237,0.08);border:1px solid rgba(124,58,237,0.18);
          border-radius:20px;padding:5px 14px;font-size:11px;color:#7c3aed;margin-bottom:22px;">
        🇫🇮 Finnish AMK / UAS AI Assistant
      </div>
      <div style="font-size:42px;font-weight:500;color:#1e0b3b;line-height:1.15;margin-bottom:18px;">
        Find your<br>perfect
        <span style="color:#7c3aed;"> programme</span><br>in Finland
      </div>
      <div style="font-size:14px;color:#6b5a8a;line-height:1.8;margin-bottom:28px;max-width:420px;">
        Discover all 24 Finnish AMK schools and 200+ programmes in one place.
        Get instant AI-powered answers about admissions, study fields, and campus life
        — powered by real-time web search and Groq AI.
      </div>
      <div style="display:flex;gap:12px;align-items:center;margin-bottom:24px;">
        <div style="background:#1e0b3b;color:white;border-radius:12px;
            padding:13px 26px;font-size:13px;font-weight:500;cursor:pointer;
            display:inline-flex;align-items:center;gap:8px;">
          🚀 Start exploring
        </div>
        <div style="font-size:12px;color:#9ca3af;">No account needed · Free forever</div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <div style="background:white;border:1px solid #e5e0fa;border-radius:20px;
            padding:5px 13px;font-size:11px;color:#7c3aed;">🤖 AI powered</div>
        <div style="background:white;border:1px solid #e5e0fa;border-radius:20px;
            padding:5px 13px;font-size:11px;color:#7c3aed;">🌐 Live web search</div>
        <div style="background:white;border:1px solid #e5e0fa;border-radius:20px;
            padding:5px 13px;font-size:11px;color:#7c3aed;">📚 24 AMK schools</div>
        <div style="background:white;border:1px solid #e5e0fa;border-radius:20px;
            padding:5px 13px;font-size:11px;color:#7c3aed;">⚡ Groq API</div>
      </div>
    </div>

    <!-- Right: Balloon placeholder (real button overlaid via Streamlit) -->
    <div style="flex:1;display:flex;align-items:center;justify-content:center;
        position:relative;min-height:340px;" id="balloon-area">
      <div style="position:absolute;top:20px;right:80px;width:44px;height:44px;
          border-radius:50%;background:linear-gradient(135deg,#c084fc,#a855f7);
          opacity:0.5;"></div>
      <div style="position:absolute;bottom:60px;left:60px;width:26px;height:26px;
          border-radius:50%;background:linear-gradient(135deg,#a78bfa,#7c3aed);
          opacity:0.35;"></div>
      <div style="position:absolute;top:100px;left:40px;width:18px;height:18px;
          border-radius:50%;background:#c084fc;opacity:0.25;"></div>
      <div style="text-align:center;">
        <div style="font-size:11px;color:#9ca3af;margin-top:180px;">
          ✨ Click the balloon above to enter
        </div>
      </div>
    </div>

  </div>
</div>
"""

BALLOON_CSS = """
<style>
@keyframes float {
    0%,100% { transform: translateY(0px); }
    50%      { transform: translateY(-18px); }
}
.balloon-btn {
    width: 180px !important;
    height: 180px !important;
    border-radius: 50% !important;
    background: linear-gradient(135deg,#a78bfa,#7c3aed,#c084fc) !important;
    border: none !important;
    color: white !important;
    font-size: 52px !important;
    cursor: pointer !important;
    animation: float 3s ease-in-out infinite !important;
    box-shadow: 0 20px 60px rgba(124,58,237,0.35) !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    text-align: center !important;
    padding: 0 !important;
    line-height: 1 !important;
    transition: box-shadow .2s !important;
}
.balloon-btn:hover {
    box-shadow: 0 24px 70px rgba(124,58,237,0.5) !important;
    background: linear-gradient(135deg,#c084fc,#7c3aed,#a855f7) !important;
}
[data-testid="stButton"].balloon-wrap > button {
    width: 180px !important;
    height: 180px !important;
    border-radius: 50% !important;
    background: linear-gradient(135deg,#a78bfa,#7c3aed,#c084fc) !important;
    border: none !important;
    color: white !important;
    font-size: 52px !important;
    animation: float 3s ease-in-out infinite !important;
    box-shadow: 0 20px 60px rgba(124,58,237,0.35) !important;
    padding: 0 !important;
}
</style>
"""

CHAT_TOPBAR = """
<div style="padding:14px 20px 12px;background:rgba(255,255,255,0.75);
    border-bottom:0.5px solid #e5e0fa;
    display:flex;align-items:center;justify-content:space-between;
    backdrop-filter:blur(8px);">
  <div style="display:flex;align-items:center;gap:10px;">
    <div style="width:36px;height:36px;border-radius:50%;
        background:linear-gradient(135deg,#7c3aed,#a855f7);
        display:flex;align-items:center;justify-content:center;font-size:18px;">🤖</div>
    <div>
      <div style="font-size:15px;font-weight:500;color:#1e0b3b;">AMK Finder Assistant</div>
      <div style="font-size:11px;color:#9ca3af;margin-top:1px;">Powered by Groq AI · Auto web search</div>
    </div>
  </div>
  <div style="display:flex;gap:6px;">
    <span style="font-size:10px;font-weight:500;padding:4px 10px;border-radius:20px;
        background:rgba(124,58,237,0.1);border:1px solid rgba(124,58,237,0.2);color:#7c3aed;">⚡ Groq</span>
    <span style="font-size:10px;font-weight:500;padding:4px 10px;border-radius:20px;
        background:rgba(124,58,237,0.1);border:1px solid rgba(124,58,237,0.2);color:#7c3aed;">🌐 Live</span>
    <span style="font-size:10px;font-weight:500;padding:4px 10px;border-radius:20px;
        background:rgba(124,58,237,0.1);border:1px solid rgba(124,58,237,0.2);color:#7c3aed;">💬 Memory</span>
  </div>
</div>
"""

SUGGESTION_PILLS = """
<div style="display:flex;flex-wrap:wrap;gap:7px;margin:8px 0 4px;">
  <div style="background:white;border:1px solid #e5e0fa;border-radius:10px;
      padding:6px 13px;font-size:12px;color:#7c3aed;cursor:pointer;">💻 Software engineering</div>
  <div style="background:white;border:1px solid #e5e0fa;border-radius:10px;
      padding:6px 13px;font-size:12px;color:#7c3aed;cursor:pointer;">🏥 Nursing</div>
  <div style="background:white;border:1px solid #e5e0fa;border-radius:10px;
      padding:6px 13px;font-size:12px;color:#7c3aed;cursor:pointer;">📊 Business</div>
  <div style="background:white;border:1px solid #e5e0fa;border-radius:10px;
      padding:6px 13px;font-size:12px;color:#7c3aed;cursor:pointer;">📝 How to apply</div>
</div>
"""

SIDEBAR_LOGO = """
<div style="padding:18px 14px 14px;border-bottom:0.5px solid #e5e0fa;margin:-1rem -1rem 0;">
  <div style="display:flex;align-items:center;gap:9px;margin-bottom:16px;">
    <div style="width:34px;height:34px;border-radius:10px;
        background:linear-gradient(135deg,#7c3aed,#a855f7);
        display:flex;align-items:center;justify-content:center;font-size:18px;">🎓</div>
    <div>
      <div style="font-size:15px;font-weight:500;color:#1e0b3b;">AMK<span style="color:#7c3aed;">Finder</span></div>
      <div style="font-size:10px;color:#9ca3af;margin-top:1px;">Finnish UAS assistant</div>
    </div>
  </div>
</div>
"""

SIDEBAR_NAV = """
<div style="padding:10px 0;">
  <div style="font-size:10px;font-weight:500;letter-spacing:.08em;text-transform:uppercase;
      color:#c4b5d4;padding:6px 8px 8px;">Navigation</div>

  <div style="display:flex;align-items:center;gap:9px;padding:9px 10px;border-radius:10px;
      background:#f5f3ff;border:1px solid #e5e0fa;margin-bottom:3px;">
    <span style="font-size:16px;">🏠</span>
    <span style="font-size:12px;color:#7c3aed;font-weight:500;">Home</span>
  </div>
  <div style="display:flex;align-items:center;gap:9px;padding:9px 10px;border-radius:10px;margin-bottom:3px;cursor:pointer;">
    <span style="font-size:16px;">🏫</span>
    <span style="font-size:12px;color:#6b5a8a;">Schools</span>
  </div>
  <div style="display:flex;align-items:center;gap:9px;padding:9px 10px;border-radius:10px;margin-bottom:3px;cursor:pointer;">
    <span style="font-size:16px;">🎯</span>
    <span style="font-size:12px;color:#6b5a8a;">Programmes</span>
    <div style="width:6px;height:6px;border-radius:50%;background:#a855f7;margin-left:auto;"></div>
  </div>
  <div style="display:flex;align-items:center;gap:9px;padding:9px 10px;border-radius:10px;margin-bottom:3px;cursor:pointer;">
    <span style="font-size:16px;">📋</span>
    <span style="font-size:12px;color:#6b5a8a;">Admissions</span>
  </div>
  <div style="display:flex;align-items:center;gap:9px;padding:9px 10px;border-radius:10px;margin-bottom:3px;cursor:pointer;">
    <span style="font-size:16px;">💬</span>
    <span style="font-size:12px;color:#6b5a8a;">Chat history</span>
  </div>
  <div style="display:flex;align-items:center;gap:9px;padding:9px 10px;border-radius:10px;margin-bottom:3px;cursor:pointer;">
    <span style="font-size:16px;">🌐</span>
    <span style="font-size:12px;color:#6b5a8a;">Web search</span>
  </div>
</div>
"""

def sidebar_stat_panel(csv_count, pdf_count, ready):
    color = "#7c3aed" if ready else "#ef4444"
    label = "✓ Ready" if ready else "✗ Not ready"
    bg    = "rgba(124,58,237,0.08)" if ready else "rgba(239,68,68,0.08)"
    return f"""
<div style="background:white;border:0.5px solid #e5e0fa;border-radius:12px;padding:12px 13px;margin-bottom:6px;">
  <div style="display:flex;justify-content:space-between;margin-bottom:6px;">
    <span style="font-size:11px;color:#9ca3af;">CSV files</span>
    <span style="font-size:12px;font-weight:500;color:#1e0b3b;">{csv_count}</span>
  </div>
  <div style="display:flex;justify-content:space-between;margin-bottom:6px;">
    <span style="font-size:11px;color:#9ca3af;">PDF files</span>
    <span style="font-size:12px;font-weight:500;color:#1e0b3b;">{pdf_count}</span>
  </div>
  <div style="display:flex;justify-content:space-between;align-items:center;">
    <span style="font-size:11px;color:#9ca3af;">Vector DB</span>
    <span style="font-size:10px;font-weight:500;color:{color};background:{bg};
        border:1px solid {color}33;padding:2px 8px;border-radius:20px;">{label}</span>
  </div>
</div>"""

def chat_history_panel(messages):
    items = [m for m in messages if m["role"] == "user"][-8:]
    if not items:
        return """
<div style="padding:8px 0;">
  <div style="font-size:11px;color:#c4b5d4;text-align:center;padding:16px 0;">
    No history yet.<br>Start asking!
  </div>
</div>"""
    html = '<div style="padding:4px 0;">'
    html += '<div style="font-size:10px;font-weight:500;letter-spacing:.05em;text-transform:uppercase;color:#c4b5d4;margin-bottom:8px;">Today</div>'
    for msg in reversed(items):
        txt = msg["content"][:45] + "…" if len(msg["content"]) > 45 else msg["content"]
        html += f"""
<div style="display:flex;align-items:center;gap:8px;padding:7px 8px;
    border-radius:8px;cursor:pointer;margin-bottom:2px;"
    onmouseover="this.style.background='#f5f3ff'"
    onmouseout="this.style.background='transparent'">
  <div style="width:6px;height:6px;border-radius:50%;background:#e5e0fa;flex-shrink:0;"></div>
  <div style="font-size:11px;color:#6b5a8a;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{txt}</div>
</div>"""
    html += "</div>"
    return html

ROBOT_HTML = """
<div style="text-align:center;padding:12px 0 8px;">
  <div style="font-size:48px;display:inline-block;animation:float2 3s ease-in-out infinite;">🤖</div>
  <div style="font-size:11px;color:#9ca3af;margin-top:6px;">Your AI assistant</div>
  <div style="font-size:10px;color:#c4b5d4;margin-top:2px;">Groq · llama-3.3-70b</div>
</div>
<style>
@keyframes float2{0%,100%{transform:translateY(0);}50%{transform:translateY(-8px);}}
</style>
"""

FOOTER = """
<div style="padding-top:10px;border-top:0.5px solid #e5e0fa;
    font-size:11px;color:#c4b5d4;text-align:center;line-height:1.6;">
  Groq API (free) · ChromaDB · Auto web search<br>
  <a href="https://studyinfo.fi" target="_blank"
  style="color:#7c3aed;text-decoration:none;">Studyinfo.fi</a>
</div>
"""
