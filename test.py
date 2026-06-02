import os
from dotenv import load_dotenv

load_dotenv()

import streamlit as st
from google import genai


client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)
# --- UI SETUP ---
st.set_page_config(page_title="Fake News Detector", page_icon="🧠")

st.title("🧠 AI Fake News Detector")
st.write("Paste any news/article and get credibility analysis")



def analyze(article):
    prompt = f"""
You are a misinformation detection system.

Return ONLY in this format:

Main Claim: <text>
Evidence Quality: <number out of 100>
Credibility Score: <number out of 100>
Verdict: <True / Misleading / False>
Reasoning: <write all reasoning in one paragraph>

Article:
{article}
"""

    import time

    for attempt in range(3):
       try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text

       except Exception as e:
        time.sleep(2)

    return "Service temporarily unavailable. Please try again."


# --- INPUT ---
article = st.text_area("Enter article text:", height=200)

# --- BUTTON ---
if st.button("Analyze"):
    if article.strip() != "":
        with st.spinner("Analyzing with AI..."):
            result = analyze(article)

        
        st.subheader("📊 Analysis Report")

        lines = result.split("\n")

        data = {}

        for line in lines:
           if ":" in line:
              key, value = line.split(":", 1)
              data[key.strip()] = value.strip()

# Display nicely
        st.markdown("---")

        st.write("🧾 Main Claim:")
        st.info(data.get("Main Claim", "N/A"))

        st.write("📊 Credibility Score:")

        score_text = data.get("Credibility Score", "0")

        try:
           score = int(score_text.split("/")[0].strip())

           st.progress(score / 100)
           st.write(f"{score}/100")

        except Exception as e:
           st.write(score_text)

        st.write("⚖️ Verdict:")

        verdict = data.get("Verdict", "N/A").lower()

        if "true" in verdict:
           st.success(data.get("Verdict", "N/A"))

        elif "misleading" in verdict:
           st.warning(data.get("Verdict", "N/A"))

        elif "false" in verdict:
           st.error(data.get("Verdict", "N/A"))

        else:
           st.info(data.get("Verdict", "N/A"))

        st.write("🧠 Reasoning:")
        st.write(data.get("Reasoning", "N/A"))
    else:
        st.warning("Please enter some text")