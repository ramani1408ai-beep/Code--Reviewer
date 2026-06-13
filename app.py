import streamlit as st
from google import genai
from google.genai import types
import time

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Code Review Assistant",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Inter:wght@300;400;500;600;700&display=swap');

  /* ── Global reset ── */
  html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
  }

  /* ── Background ── */
  .stApp {
    background: #0d1117;
    color: #e6edf3;
  }

  /* ── Sidebar ── */
  [data-testid="stSidebar"] {
    background: #161b22;
    border-right: 1px solid #21262d;
  }
  [data-testid="stSidebar"] * {
    color: #c9d1d9 !important;
  }

  /* ── Hero header ── */
  .hero {
    padding: 2.5rem 0 1.5rem;
    border-bottom: 1px solid #21262d;
    margin-bottom: 2rem;
  }
  .hero-eyebrow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.12em;
    color: #58a6ff;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
  }
  .hero-title {
    font-size: 2.4rem;
    font-weight: 700;
    color: #f0f6fc;
    line-height: 1.15;
    margin: 0 0 0.6rem;
    letter-spacing: -0.02em;
  }
  .hero-title span {
    color: #58a6ff;
  }
  .hero-sub {
    font-size: 1rem;
    color: #8b949e;
    font-weight: 400;
    max-width: 560px;
    line-height: 1.6;
  }

  /* ── Code textarea ── */
  .stTextArea textarea {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.82rem !important;
    background: #0d1117 !important;
    color: #e6edf3 !important;
    border: 1px solid #30363d !important;
    border-radius: 8px !important;
    padding: 1rem !important;
    line-height: 1.6 !important;
  }
  .stTextArea textarea:focus {
    border-color: #58a6ff !important;
    box-shadow: 0 0 0 3px rgba(88,166,255,0.12) !important;
  }

  /* ── Label override ── */
  .stTextArea label, .stSelectbox label {
    color: #8b949e !important;
    font-size: 0.78rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
    font-weight: 600 !important;
  }

  /* ── Button ── */
  .stButton > button {
    background: #238636 !important;
    color: #ffffff !important;
    border: 1px solid #2ea043 !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    padding: 0.6rem 1.6rem !important;
    letter-spacing: 0.02em !important;
    transition: background 0.15s ease, transform 0.1s ease !important;
  }
  .stButton > button:hover {
    background: #2ea043 !important;
    transform: translateY(-1px) !important;
  }
  .stButton > button:active {
    transform: translateY(0) !important;
  }

  /* ── Results card ── */
  .result-card {
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 10px;
    padding: 1.8rem 2rem;
    margin-top: 1.5rem;
  }
  .result-header {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 1rem;
    padding-bottom: 0.8rem;
    border-bottom: 1px solid #21262d;
  }
  .result-header-text {
    font-size: 0.75rem;
    font-family: 'JetBrains Mono', monospace;
    color: #8b949e;
    text-transform: uppercase;
    letter-spacing: 0.1em;
  }
  .status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #3fb950;
    display: inline-block;
    animation: pulse 2s infinite;
  }
  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.4; }
  }

  /* ── Language pill ── */
  .lang-pill {
    display: inline-block;
    background: #1f2937;
    border: 1px solid #374151;
    border-radius: 999px;
    padding: 0.1rem 0.6rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: #9ca3af;
    margin-left: 0.5rem;
    vertical-align: middle;
  }

  /* ── Divider ── */
  hr {
    border-color: #21262d !important;
    margin: 1.5rem 0 !important;
  }

  /* ── Markdown inside result card ── */
  .result-card h3 {
    color: #f0f6fc !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    margin-top: 1rem !important;
  }
  .result-card p, .result-card li {
    color: #c9d1d9 !important;
    line-height: 1.7 !important;
    font-size: 0.93rem !important;
  }
  .result-card code {
    background: #0d1117 !important;
    color: #79c0ff !important;
    border-radius: 4px !important;
    padding: 0.15em 0.4em !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.82em !important;
  }
  .result-card strong {
    color: #f0f6fc !important;
  }

  /* ── Sidebar key input ── */
  [data-testid="stSidebar"] input[type="password"] {
    background: #0d1117 !important;
    border: 1px solid #30363d !important;
    color: #e6edf3 !important;
    border-radius: 6px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.82rem !important;
  }

  /* ── Warning / info overrides ── */
  .stAlert {
    border-radius: 8px !important;
  }

  /* ── Footer ── */
  .footer {
    margin-top: 3rem;
    padding-top: 1.5rem;
    border-top: 1px solid #21262d;
    text-align: center;
    color: #484f58;
    font-size: 0.78rem;
  }
  .footer a { color: #58a6ff !important; text-decoration: none; }
  .footer a:hover { text-decoration: underline; }

  /* ── Spinner text ── */
  .stSpinner > div {
    border-top-color: #58a6ff !important;
  }

  /* ── Selectbox ── */
  .stSelectbox > div > div {
    background: #161b22 !important;
    border: 1px solid #30363d !important;
    color: #e6edf3 !important;
    border-radius: 6px !important;
  }

  /* ── Stats row ── */
  .stats-row {
    display: flex;
    gap: 1rem;
    margin-bottom: 1.5rem;
  }
  .stat-chip {
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 6px;
    padding: 0.5rem 0.9rem;
    font-size: 0.78rem;
    color: #8b949e;
    font-family: 'JetBrains Mono', monospace;
  }
  .stat-chip span {
    color: #58a6ff;
    font-weight: 600;
  }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    st.markdown("---")

    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        placeholder="AIza...",
        help="Your key is never stored — it exists only for this session.",
    )
    st.markdown(
        "🔑 [Get a free API key at Google AI Studio](https://aistudio.google.com/app/apikey)",
        unsafe_allow_html=False,
    )

    st.markdown("---")
    st.markdown("### 🎯 Review Focus")
    focus = st.selectbox(
        "Prioritise",
        ["Balanced (default)", "Readability", "Performance", "Security", "Maintainability"],
        index=0,
    )

    st.markdown("---")
    st.markdown("### 📖 How it works")
    st.markdown("""
1. Paste your code snippet below  
2. Click **Run Code Review**  
3. Receive **3 improvements** + **1 positive note**  

> Powered by `gemini-1.5-flash` — fast, free, and built for developers.
""")

    st.markdown("---")
    st.markdown(
        "<div style='color:#484f58; font-size:0.75rem;'>Built with Streamlit · Gemini API</div>",
        unsafe_allow_html=True,
    )


# ── Main layout ────────────────────────────────────────────────────────────────
col_main, col_pad = st.columns([5, 1])

with col_main:
    # Hero
    st.markdown("""
    <div class="hero">
      <div class="hero-eyebrow">// AI-Powered · Senior-Level · Instant</div>
      <h1 class="hero-title">Code Review <span>Assistant</span></h1>
      <p class="hero-sub">
        Paste any code snippet. Get three actionable improvements and one positive note —
        formatted for engineers, not marketing decks.
      </p>
    </div>
    """, unsafe_allow_html=True)

    # Language selector
    lang = st.selectbox(
        "Language hint (optional)",
        ["Auto-detect", "Python", "JavaScript / TypeScript", "Java", "C / C++",
         "C#", "Go", "Rust", "SQL", "Shell / Bash", "Other"],
        index=0,
        label_visibility="visible",
    )

    # Code input
    code_input = st.text_area(
        "Paste your code snippet",
        height=280,
        placeholder="# Paste your code here — any language, any length\ndef calculate_total(items):\n    total = 0\n    for item in items:\n        total = total + item['price'] * item['qty']\n    return total",
        label_visibility="visible",
    )

    # Stats row (live)
    line_count = len(code_input.splitlines()) if code_input.strip() else 0
    char_count = len(code_input)
    st.markdown(f"""
    <div class="stats-row">
      <div class="stat-chip">Lines&nbsp;<span>{line_count}</span></div>
      <div class="stat-chip">Characters&nbsp;<span>{char_count}</span></div>
      <div class="stat-chip">Focus&nbsp;<span>{focus.split(" ")[0]}</span></div>
    </div>
    """, unsafe_allow_html=True)

    # Submit button
    run_btn = st.button("🔍  Run Code Review", use_container_width=False)

    # ── Logic ──────────────────────────────────────────────────────────────────
    if run_btn:
        if not api_key:
            st.warning("⚠️ Add your Gemini API key in the sidebar to get started.", icon="🔑")
        elif not code_input.strip():
            st.warning("⚠️ Paste some code first — the input box is empty.", icon="📋")
        else:
            focus_instruction = (
                "" if focus.startswith("Balanced")
                else f" Pay particular attention to **{focus.split(' ')[0].lower()}**."
            )
            lang_hint = (
                "" if lang == "Auto-detect"
                else f" The code is written in **{lang}**."
            )

            prompt = f"""Review the following code snippet.{lang_hint}{focus_instruction}

```
{code_input}
```

Provide your review now."""

            system_instruction = (
                "You are a Senior Code Review Assistant with 10+ years of engineering experience. "
                "Evaluate the provided code snippet and output exactly:\n"
                "1) **Three specific improvements** — each with a short title and a 1–3 sentence explanation "
                "(focus on readability, maintainability, or performance). Number them clearly.\n"
                "2) **One positive note** — highlight something the developer did well, with a brief reason.\n\n"
                "Format your response using markdown. Use bold for section headers. "
                "Be precise and direct — no filler phrases. Do NOT rewrite or reproduce the full code. "
                "If you reference a specific line or variable, use inline code formatting."
            )

            try:
                # 1. Initialize the new Client with your API key
                client = genai.Client(api_key=api_key)

                with st.spinner("Analysing your code… (this may take a moment)"):
                    max_retries = 3
                    for attempt in range(max_retries):
                        try:
                            response = client.models.generate_content(
                                model="gemini-3.5-flash", # Updated to the latest stable model
                                contents=prompt,
                                config=types.GenerateContentConfig(
                                    system_instruction=system_instruction,
                                )
                            )
                            review_text = response.text
                            break # Success! Exit the retry loop.
                            
                        except Exception as e:
                            # INNER exception handling (inside the loop)
                            if "429" in str(e) or "quota" in str(e).lower():
                                if attempt < max_retries - 1:
                                    st.toast("⚠️ Rate limit hit. Pausing for 25 seconds...", icon="⏳")
                                    time.sleep(25) # Give the quota window time to reset
                                    continue # This correctly loops back to try again
                            raise e # If it's not a rate limit, or we are out of retries, throw the error

                # Display result card
                st.markdown("""
                <div class="result-card">
                  <div class="result-header">
                    <span class="status-dot"></span>
                    <span class="result-header-text">Review complete — gemini-1.5-flash</span>
                  </div>
                </div>
                """, unsafe_allow_html=True)

                # Render the markdown from Gemini inside a styled container
                with st.container():
                    st.markdown(
                        f"<div class='result-card' style='margin-top:0; border-top:none; border-radius:0 0 10px 10px; padding-top:0.5rem;'>{review_text}</div>",
                        unsafe_allow_html=True,
                    )

                # Copy-friendly expander
                with st.expander("📋 Copy raw review text"):
                    st.code(review_text, language=None)

            except Exception as e:
                # OUTER exception handling (If it totally fails, render a standard Streamlit error)
                if "429" in str(e) or "quota" in str(e).lower():
                    st.error("⏱️ ❌ Rate limit or quota exceeded. Please wait a minute and try again.")
                else:
                    st.error(f"❌ An error occurred: {e}")

    # ── Footer ──────────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="footer">
      Code Review Assistant · Built with 
      <a href="https://streamlit.io">Streamlit</a> and 
      <a href="https://aistudio.google.com">Google Gemini</a>
    </div>
    """, unsafe_allow_html=True)
