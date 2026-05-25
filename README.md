# 🛡️ PhishShield — AI Phishing Email Analyzer

Analyzes suspicious emails using LLMs to detect every manipulation tactic being used.

## What it does
- Paste any email → instantly detects phishing tactics with explanations
- **14 tactic types** identified: urgency, impersonation, fear, link deception, info harvesting and more
- **Risk score 0–100** with severity breakdown per tactic
- **Train yourself mode** — AI generates realistic phishing simulations, you try to spot the tactics
- **Tactic library** — encyclopedia of every manipulation technique attackers use

## Features
- 🔍 Real-time email analysis with highlighted triggering phrases
- 🎯 Interactive quiz mode with score tracking
- 📚 Full tactic library with explanations
- ⚡ Powered by LLaMA 3.3 70B via Groq

## Tech stack
`Python` `Groq API` `LLaMA 3.3 70B` `Streamlit`

## Run locally
```bash
pip install -r requirements.txt
export GROQ_API_KEY="your-key"   # Windows: $env:GROQ_API_KEY="your-key"
streamlit run app.py
```