"""
styles.py — Lavender Purple theme for AMK Finder
"""

def get_landing_css() -> str:
    return """
<style>
html, body, [data-testid="stApp"] {
    background: linear-gradient(135deg,#f0edff 0%,#e8e4f8 40%,#f5f0ff 100%) !important;
    min-height: 100vh;
}
[data-testid="stMain"] {
    background: transparent !important;
}
[data-testid="block-container"] {
    padding: 0 !important;
    max-width: 100% !important;
}
[data-testid="stSidebar"] { display: none !important; }
[data-testid="stHeader"]  { display: none !important; }
footer                    { display: none !important; }
#MainMenu                 { display: none !important; }
.stDeployButton           { display: none !important; }
</style>
"""

def get_chat_css() -> str:
    return """
<style>
html, body, [data-testid="stApp"] {
    background: linear-gradient(160deg,#f5f3ff 0%,#ede9fe 30%,#f0f9ff 100%) !important;
    min-height: 100vh;
}
[data-testid="stMain"]       { background: transparent !important; }
[data-testid="block-container"] { padding: 0 !important; max-width: 100% !important; }
[data-testid="stSidebar"]    { background: white !important; border-right: 0.5px solid #e5e0fa !important; }
[data-testid="stSidebar"] *  { color: #6b5a8a !important; }
[data-testid="stHeader"]     { display: none !important; }
footer                       { display: none !important; }
#MainMenu                    { display: none !important; }
.stDeployButton              { display: none !important; }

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
[data-testid="stChatMessage"] th { color: #1e0b3b !important; font-size: 14px !important; }
[data-testid="stChatMessage"] table { border-collapse:collapse !important; width:100% !important; margin-top:8px !important; }
[data-testid="stChatMessage"] th {
    color: #9ca3af !important; font-size: 11px !important;
    text-transform: uppercase !important; letter-spacing:.05em !important;
    border-bottom: 0.5px solid #e5e0fa !important; padding: 6px 10px !important;
}
[data-testid="stChatMessage"] td { padding: 7px 10px !important; border-bottom: 0.5px solid #f5f3ff !important; }
[data-testid="stChatMessage"] a      { color: #7c3aed !important; }
[data-testid="stChatMessage"] strong { color: #1e0b3b !important; }

[data-testid="stChatInput"] textarea {
    background: white !important;
    border: 0.5px solid #e5e0fa !important;
    border-radius: 24px !important;
    color: #1e0b3b !important;
    font-size: 14px !important;
}
[data-testid="stChatInput"] textarea::placeholder { color: #c4b5d4 !important; }

.stButton > button {
    background: white !important;
    border: 0.5px solid #e5e0fa !important;
    border-radius: 10px !important;
    color: #7c3aed !important;
    font-size: 12px !important;
    padding: 7px 14px !important;
    width: 100% !important;
    text-align: left !important;
    transition: all .15s !important;
}
.stButton > button:hover {
    background: #f5f3ff !important;
    border-color: #7c3aed !important;
}

[data-testid="stSpinner"] { color: #7c3aed !important; }
::-webkit-scrollbar       { width: 4px; }
::-webkit-scrollbar-track { background: #f5f3ff; }
::-webkit-scrollbar-thumb { background: #c4b5d4; border-radius: 4px; }
hr { border-color: #e5e0fa !important; }

[data-testid="stInfo"] {
    background: white !important; border: 0.5px solid #e5e0fa !important;
    border-radius: 10px !important; color: #7c3aed !important; font-size: 12px !important;
}
code, pre {
    background: #f5f3ff !important; color: #7c3aed !important;
    border: 0.5px solid #e5e0fa !important; border-radius: 8px !important;
}
[data-testid="column"] { padding: 0 !important; }
</style>
"""
