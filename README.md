# 📄 Indian Legal Document Simplifier

An NLP + LLM pipeline that takes legal documents and explains them in plain English and Hindi — page by page. Built for everyday people who struggle to understand legal language.

---

## 🔍 What It Does

Upload any legal document (rental agreement, court notice, NDA, employment contract) and the app will:

- Explain each page in simple English and Hindi
- Extract all money amounts, deadlines, and obligations
- Flag HIGH / MEDIUM / LOW risks in plain language
- Handle multi-page PDFs page by page

---

## 🧠 How It Works

```
PDF / Text Input
      ↓
Ingestion (PyMuPDF)         → extracts raw text per page
      ↓
Chunking (spaCy)            → splits into overlapping sentence chunks
      ↓
NLP Extraction (spaCy NER)  → finds money, dates, risk keywords locally (CPU, free)
      ↓
Prompt Builder              → injects chunk + NLP findings into structured prompt
      ↓
Groq API (LLaMA 3.3 70B)   → returns JSON with summary, key details, risks
      ↓
Streamlit UI                → renders results page by page
```

---

## 🗂️ Project Structure

```
legal-simplifier/
├── app.py                  # Streamlit UI — main entry point
├── ingest.py               # PDF and TXT reader (PyMuPDF)
├── chunker.py              # Sentence-aware overlapping chunker (spaCy)
├── word_scan.py            # spaCy NER + risk keyword extractor
├── llm_integration.py      # Groq API prompt builder and response parser
├── .env                    # API keys 
├── requirements.txt        # All dependencies
├── packages.txt 

```

---



## 🚀 Run Locally

**1. Clone the repo**
```bash
git clone https://github.com/YOUR_USERNAME/legal-simplifier.git
cd legal-simplifier
```

**2. Create virtual environment**
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

**4. Add your API key**

Create a `.env` file in the root folder:
```
GROQ_API_KEY=your_groq_api_key_here
```

Get a free key at [console.groq.com](https://console.groq.com)

**5. Run the app**
```bash
streamlit run app.py
```

Opens at `http://localhost:8501`

---


## 💡 Example Use Cases

- Tenant checking a rental agreement before signing
- Employee reviewing an employment contract
- Anyone who received a legal notice.

---

