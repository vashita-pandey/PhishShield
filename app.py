import streamlit as st
import json
import os
import random
from groq import Groq

# ── Config ─────────────────────────────────────────────────────
client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))

st.set_page_config(page_title="PhishShield", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
  .main { background-color: #0f1117; }
  .risk-high   { background:#3a1a1a; border-left:4px solid #e05c2a; border-radius:0 8px 8px 0; padding:1rem; margin:0.5rem 0; }
  .risk-medium { background:#2a2a1a; border-left:4px solid #f0c040; border-radius:0 8px 8px 0; padding:1rem; margin:0.5rem 0; }
  .risk-low    { background:#1a2a1a; border-left:4px solid #1d9e75; border-radius:0 8px 8px 0; padding:1rem; margin:0.5rem 0; }
  .tactic-card { background:#1a1d27; border:1px solid #2a2d3a; border-radius:10px; padding:1rem; margin:0.5rem 0; }
  .tactic-name { font-size:13px; font-weight:600; color:#e05c2a; text-transform:uppercase; letter-spacing:0.05em; }
  .tactic-desc { font-size:13px; color:#ccc; margin-top:4px; }
  .phrase-box  { background:#2a1a1a; border:1px solid #e05c2a44; border-radius:6px; padding:6px 10px; font-family:monospace; font-size:12px; color:#e05c2a; margin:4px 0; }
  .score-box   { text-align:center; padding:1.5rem; border-radius:12px; margin-bottom:1rem; }
  .metric-card { background:#1a1d27; border:1px solid #2a2d3a; border-radius:10px; padding:1rem 1.25rem; }
  .metric-label{ font-size:11px; color:#888; text-transform:uppercase; letter-spacing:0.05em; }
  .metric-value{ font-size:26px; font-weight:600; color:#eee; }
  h1,h2,h3    { color:#eee !important; }
</style>
""", unsafe_allow_html=True)

# ── Tactic library ─────────────────────────────────────────────
TACTIC_INFO = {
    "urgency":          {"icon":"⏰", "desc":"Creates artificial time pressure to prevent careful thinking"},
    "impersonation":    {"icon":"🎭", "desc":"Pretends to be a trusted entity (bank, employer, government)"},
    "fear":             {"icon":"😨", "desc":"Threatens negative consequences to trigger panic"},
    "fake_authority":   {"icon":"👮", "desc":"Uses official-sounding titles or organizations to seem legitimate"},
    "reward_lure":      {"icon":"🎁", "desc":"Promises prizes, refunds, or money to entice action"},
    "social_proof":     {"icon":"👥", "desc":"Claims others have already done this to create FOMO"},
    "link_deception":   {"icon":"🔗", "desc":"Uses misleading URLs that look legitimate but aren't"},
    "info_harvesting":  {"icon":"🕵️", "desc":"Requests sensitive personal or financial information"},
    "pretexting":       {"icon":"📖", "desc":"Creates a false backstory to make the request seem plausible"},
    "reciprocity":      {"icon":"🤝", "desc":"Does you a fake favor first so you feel obligated to respond"},
    "isolation":        {"icon":"🔇", "desc":"Tells you to keep this secret or not tell others"},
    "familiarity":      {"icon":"👋", "desc":"Uses your name or personal details to seem like they know you"},
    "scarcity":         {"icon":"📉", "desc":"Claims limited availability to force quick decisions"},
    "consensus":        {"icon":"✅", "desc":"Falsely claims official approval or verification"},
}

# ── LLM Analysis ───────────────────────────────────────────────
def analyze_email(email_text):
    prompt = f"""You are a cybersecurity expert specializing in phishing detection.
Analyze this email and identify every manipulation tactic used.

EMAIL:
{email_text}

Return a JSON object with exactly these fields:
{{
  "is_phishing": true or false,
  "risk_score": number 0-100,
  "verdict": "one sentence overall verdict",
  "tactics": [
    {{
      "name": "tactic_name (one of: urgency, impersonation, fear, fake_authority, reward_lure, social_proof, link_deception, info_harvesting, pretexting, reciprocity, isolation, familiarity, scarcity, consensus)",
      "severity": "high/medium/low",
      "explanation": "exactly what in this email uses this tactic",
      "triggering_phrases": ["exact phrase 1", "exact phrase 2"]
    }}
  ],
  "red_flags": ["red flag 1", "red flag 2", "red flag 3"],
  "what_they_want": "what the attacker is actually trying to achieve",
  "safe_action": "what the recipient should do"
}}

Return ONLY the JSON object, no other text."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )
    raw = response.choices[0].message.content.strip()
    if "```" in raw:
        raw = raw.split("```")[1]
        if raw.startswith("json"): raw = raw[4:]
    try:
        return json.loads(raw)
    except:
        return None

# ── Generate phishing simulation ───────────────────────────────
def generate_simulation(scenario):
    prompt = f"""Generate a realistic phishing email for the scenario: "{scenario}"
The email should contain 3-5 subtle manipulation tactics that are realistic but detectable.

Return a JSON object:
{{
  "subject": "email subject line",
  "body": "the full email body text",
  "hidden_tactics": ["tactic1", "tactic2", "tactic3"],
  "difficulty": "easy/medium/hard"
}}

Make it realistic — not obviously fake. Return ONLY the JSON."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )
    raw = response.choices[0].message.content.strip()
    if "```" in raw:
        raw = raw.split("```")[1]
        if raw.startswith("json"): raw = raw[4:]
    try:
        return json.loads(raw)
    except:
        return None

# ══════════════════════════════════════════════════════════════
# UI
# ══════════════════════════════════════════════════════════════
st.title("🛡️ PhishShield")
st.markdown("*AI-powered phishing email analyzer and security trainer*")
st.divider()

tab1, tab2, tab3 = st.tabs(["🔍 Analyze Email", "🎯 Train Yourself", "📚 Tactic Library"])

# ════════════════════════════════════════════════════
# Tab 1 — Analyze
# ════════════════════════════════════════════════════
with tab1:
    st.subheader("Paste a suspicious email")
    
    # Sample emails
    samples = {
        "Select a sample...": "",
        "🏦 Bank alert": """From: security@bankofamerica-alerts.net
Subject: URGENT: Your account has been suspended

Dear Valued Customer,

We have detected unusual activity on your Bank of America account. Your account has been temporarily suspended for your protection.

You must verify your identity within 24 hours or your account will be permanently closed and funds frozen.

Click here to verify: http://bankofamerica.secure-verify.net/login

You will need to provide:
- Full name and date of birth  
- Account number and PIN
- Social Security Number

This is an automated security alert. Do not share this email with anyone.

Bank of America Security Team""",

        "💼 Job offer": """From: hr@google-careers-hiring.com
Subject: You've been selected! - Google Senior Engineer Position

Hi,

Congratulations! You have been selected from over 50,000 applicants for a Senior Engineer position at Google.

Salary: $180,000 + benefits. Work from home. Start immediately.

Only 2 positions remain. You must confirm within 48 hours or we will offer to the next candidate.

To secure your position, please send:
1. Copy of your ID/passport
2. Current address
3. Processing fee of $150 (refunded on first paycheck)

Reply directly to this email. Please keep this offer confidential until officially announced.

HR Team, Google Careers"""
    }
    
    selected = st.selectbox("Or load a sample:", list(samples.keys()))
    email_input = st.text_area(
        "Email content:",
        value=samples[selected],
        height=250,
        placeholder="Paste the full email here including subject, sender, and body..."
    )
    
    if st.button("🔍 Analyze", type="primary") and email_input.strip():
        with st.spinner("Analyzing for manipulation tactics..."):
            result = analyze_email(email_input)
        
        if result:
            st.divider()
            
            # Risk score display
            score = result.get("risk_score", 0)
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if score >= 70:
                    color = "#e05c2a"
                    label = "HIGH RISK"
                    bg    = "#3a1a1a"
                elif score >= 40:
                    color = "#f0c040"
                    label = "MEDIUM RISK"
                    bg    = "#2a2a1a"
                else:
                    color = "#1d9e75"
                    label = "LOW RISK"
                    bg    = "#1a2a1a"
                
                st.markdown(f"""
                <div style="background:{bg}; border:2px solid {color}; border-radius:12px; 
                            padding:1.5rem; text-align:center; margin-bottom:1rem;">
                  <div style="font-size:48px; font-weight:700; color:{color};">{score}</div>
                  <div style="font-size:14px; font-weight:600; color:{color}; letter-spacing:0.1em;">{label}</div>
                  <div style="font-size:13px; color:#aaa; margin-top:8px;">{result.get('verdict','')}</div>
                </div>
                """, unsafe_allow_html=True)
            
            # Metrics
            col1, col2, col3 = st.columns(3)
            tactics = result.get("tactics", [])
            high_tactics = [t for t in tactics if t.get("severity") == "high"]
            with col1:
                st.markdown(f'<div class="metric-card"><div class="metric-label">Tactics detected</div><div class="metric-value">{len(tactics)}</div></div>', unsafe_allow_html=True)
            with col2:
                st.markdown(f'<div class="metric-card"><div class="metric-label">High severity</div><div class="metric-value">{len(high_tactics)}</div></div>', unsafe_allow_html=True)
            with col3:
                verdict = "⚠️ PHISHING" if result.get("is_phishing") else "✅ LIKELY SAFE"
                st.markdown(f'<div class="metric-card"><div class="metric-label">Verdict</div><div class="metric-value" style="font-size:18px;">{verdict}</div></div>', unsafe_allow_html=True)
            
            st.divider()
            
            # Tactics breakdown
            if tactics:
                st.subheader("🎭 Manipulation tactics detected")
                for tactic in tactics:
                    name     = tactic.get("name", "unknown")
                    severity = tactic.get("severity", "medium")
                    info     = TACTIC_INFO.get(name, {"icon":"⚠️", "desc":""})
                    sev_color= "#e05c2a" if severity=="high" else "#f0c040" if severity=="medium" else "#1d9e75"
                    
                    st.markdown(f"""
                    <div class="tactic-card">
                      <div style="display:flex; justify-content:space-between; align-items:center;">
                        <div class="tactic-name">{info['icon']} {name.replace('_',' ').upper()}</div>
                        <div style="font-size:11px; font-weight:600; color:{sev_color}; 
                                    background:{sev_color}22; padding:2px 8px; border-radius:20px;">
                          {severity.upper()}
                        </div>
                      </div>
                      <div class="tactic-desc">{info['desc']}</div>
                      <div style="font-size:13px; color:#aaa; margin-top:8px;">
                        {tactic.get('explanation','')}
                      </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    phrases = tactic.get("triggering_phrases", [])
                    if phrases:
                        for phrase in phrases[:2]:
                            st.markdown(f'<div class="phrase-box">"{phrase}"</div>', unsafe_allow_html=True)
            
            st.divider()
            
            # Red flags + action
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("🚩 Red flags")
                for flag in result.get("red_flags", []):
                    st.markdown(f"• {flag}")
            with col2:
                st.subheader("🎯 What they want")
                st.markdown(result.get("what_they_want", ""))
                st.subheader("✅ What to do")
                st.success(result.get("safe_action", ""))

# ════════════════════════════════════════════════════
# Tab 2 — Train Yourself
# ════════════════════════════════════════════════════
with tab2:
    st.subheader("Test your phishing detection skills")
    st.markdown("The AI generates a realistic phishing email. You try to identify the tactics before the reveal.")
    
    if "quiz_score" not in st.session_state:
        st.session_state.quiz_score   = 0
        st.session_state.quiz_total   = 0
        st.session_state.sim_email    = None
        st.session_state.show_answer  = False
    
    scenarios = [
        "banking security alert",
        "job offer from a tech company",
        "university financial aid notification",
        "package delivery failure",
        "social media account verification",
        "government tax refund",
        "IT department password reset",
        "prize winner notification"
    ]
    
    col1, col2 = st.columns([2, 1])
    with col1:
        scenario = st.selectbox("Choose a scenario:", scenarios)
    with col2:
        st.markdown("<br/>", unsafe_allow_html=True)
        if st.button("🎲 Generate phishing email", type="primary"):
            with st.spinner("Generating realistic phishing email..."):
                st.session_state.sim_email   = generate_simulation(scenario)
                st.session_state.show_answer = False
    
    if st.session_state.sim_email:
        sim = st.session_state.sim_email
        
        st.divider()
        st.markdown(f"**Subject:** {sim.get('subject','')}")
        st.markdown(f"**Difficulty:** `{sim.get('difficulty','medium').upper()}`")
        st.text_area("Email body:", value=sim.get("body",""), height=200, disabled=True)
        
        st.markdown("**Which tactics do you spot?**")
        tactic_options = list(TACTIC_INFO.keys())
        user_guesses = st.multiselect("Select all that apply:", tactic_options,
                                      format_func=lambda x: f"{TACTIC_INFO[x]['icon']} {x.replace('_',' ').title()}")
        
        if st.button("✅ Reveal answer"):
            st.session_state.show_answer = True
            hidden  = set(sim.get("hidden_tactics", []))
            guessed = set(user_guesses)
            correct = len(hidden & guessed)
            st.session_state.quiz_score += correct
            st.session_state.quiz_total += len(hidden)
        
        if st.session_state.show_answer and st.session_state.sim_email:
            hidden = sim.get("hidden_tactics", [])
            st.divider()
            st.markdown("### Answer reveal")
            for t in hidden:
                info = TACTIC_INFO.get(t, {"icon":"⚠️", "desc":""})
                st.markdown(f"**{info['icon']} {t.replace('_',' ').title()}** — {info['desc']}")
            
            guessed = set(user_guesses)
            correct = len(set(hidden) & guessed)
            if correct == len(hidden):
                st.success(f"Perfect! You caught all {len(hidden)} tactics!")
            else:
                st.warning(f"You caught {correct}/{len(hidden)} tactics. Keep practicing!")
    
    # Score tracker
    if st.session_state.quiz_total > 0:
        pct = int(st.session_state.quiz_score / st.session_state.quiz_total * 100)
        st.divider()
        st.markdown(f"**Your score: {st.session_state.quiz_score}/{st.session_state.quiz_total} ({pct}%)**")
        st.progress(pct / 100)

# ════════════════════════════════════════════════════
# Tab 3 — Tactic Library
# ════════════════════════════════════════════════════
with tab3:
    st.subheader("📚 Phishing tactic library")
    st.markdown("Every manipulation technique attackers use, explained.")
    
    cols = st.columns(2)
    for i, (name, info) in enumerate(TACTIC_INFO.items()):
        with cols[i % 2]:
            st.markdown(f"""
            <div class="tactic-card">
              <div class="tactic-name">{info['icon']} {name.replace('_',' ').upper()}</div>
              <div class="tactic-desc">{info['desc']}</div>
            </div>
            """, unsafe_allow_html=True)