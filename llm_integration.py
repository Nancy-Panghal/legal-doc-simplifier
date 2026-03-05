from groq import Groq
import json, os
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def build_prompt(chunk_text, entities, page_num=None):
    page_context = f"PAGE {page_num}" if page_num else "SECTION"
    return f"""
You are a legal assistant helping everyday Indians understand difficult legal documents.
Many people reading this have never read a legal document before. Your job is to explain 
everything clearly — like you are explaining to a friend, not a lawyer.

{page_context} CONTENT:
{chunk_text}

ALREADY EXTRACTED BY NLP SYSTEM:
- Money amounts found: {entities['money']}
- Dates/durations found: {entities['dates']}
- Risk keywords found: {entities['risk_keywords']}
- Obligation sentences: {entities['obligations'][:3]}

YOUR TASK: Respond ONLY with valid JSON. No extra text, no markdown backticks, nothing else.

Return exactly this structure:
{{
  "summary_english": "Write 4-6 sentences. Explain what this section is about, what the person must do, what deadlines they must meet, and what will happen if they don't follow the rules. Use simple words. No legal jargon.",
  "summary_hindi": "Same full explanation in simple Hindi. 4-6 sentences.",
  "key_details": {{
    "amounts": ["every money value mentioned"],
    "deadlines": ["every time limit or date mentioned"],
    "obligations": ["every must/shall/required sentence simplified in plain English"]
  }},
  "risks": [
    {{
      "level": "HIGH or MEDIUM or LOW",
      "description": "Plain English: what is the risk, when does it happen, what does the reader lose or owe"
    }}
  ]
}}
"""

def analyze_chunk(chunk_text, entities, page_num=None):
    prompt = build_prompt(chunk_text, entities, page_num)
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=1500
        )
        raw_text = response.choices[0].message.content.strip()
        raw_text = raw_text.replace("```json", "").replace("```", "").strip()
        return json.loads(raw_text)

    except json.JSONDecodeError:
        return {
            "summary_english": "Could not parse this section.",
            "summary_hindi": "यह हिस्सा पढ़ा नहीं जा सका।",
            "key_details": {"amounts": [], "deadlines": [], "obligations": []},
            "risks": []
        }

if __name__ == "__main__":
    test_chunk = "The Lessee shall pay ₹50,000 deposit. If tenant leaves before 11 months, deposit is forfeited and 2 months penalty applies."
    test_entities = {
        "money": ["₹50,000"], "dates": ["11 months"],
        "risk_keywords": ["forfeited", "penalty"],
        "obligations": ["Lessee shall pay ₹50,000"]
    }
    result = analyze_chunk(test_chunk, test_entities, page_num=1)
    print(json.dumps(result, indent=2, ensure_ascii=False))