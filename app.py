import streamlit as st
import tempfile, os
from ingest import read_document, read_document_by_pages
from chunker import chunk_text
from word_scan import extract_entities
from llm_integration import analyze_chunk

st.set_page_config(page_title="Legal Simplifier", layout="wide")
st.title("📄 Legal Document Simplifier")
st.caption("Upload any legal document — get plain English + Hindi explanation, page by page")

col1, col2 = st.columns([1, 1])
with col1:
    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])
with col2:
    pasted_text = st.text_area("Or paste text here", height=150)

if st.button("🔍 Analyze Document", type="primary"):

    if uploaded_file:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(uploaded_file.getvalue())
            tmp_path = tmp.name

        pages = read_document_by_pages(tmp_path)
        os.unlink(tmp_path)

        st.markdown("---")
        st.markdown(f"### 📑 Document has {len(pages)} pages")

        for page_num, page_text in pages:
            st.markdown(f"## 📄 Page {page_num}")

            chunks = chunk_text(page_text)
            page_results = []

            for chunk in chunks:
                entities = extract_entities(chunk)
                result = analyze_chunk(chunk, entities, page_num=page_num)
                page_results.append(result)

            # Merge all chunk results for this page
            merged = {
                "summary_english": " ".join(r.get("summary_english", "") for r in page_results),
                "summary_hindi": " ".join(r.get("summary_hindi", "") for r in page_results),
                "risks": sum((r.get("risks", []) for r in page_results), []),
                "key_details": {
                    "amounts": sum((r.get("key_details", {}).get("amounts", []) for r in page_results), []),
                    "deadlines": sum((r.get("key_details", {}).get("deadlines", []) for r in page_results), []),
                    "obligations": sum((r.get("key_details", {}).get("obligations", []) for r in page_results), []),
                }
            }

            # Summary
            c1, c2 = st.columns(2)
            with c1:
                st.info(f"🇬🇧 **What this page says (English):**\n\n{merged['summary_english']}")
            with c2:
                st.info(f"🇮🇳 **इस पेज का मतलब (Hindi):**\n\n{merged['summary_hindi']}")

            # Key Details
            if any(merged["key_details"].values()):
                st.markdown("#### 🔍 Key Details")
                if merged["key_details"]["amounts"]:
                    st.markdown(f"**💰 Money:** {', '.join(set(merged['key_details']['amounts']))}")
                if merged["key_details"]["deadlines"]:
                    st.markdown(f"**📅 Deadlines:** {', '.join(set(merged['key_details']['deadlines']))}")
                if merged["key_details"]["obligations"]:
                    st.markdown("**📋 Obligations:**")
                    for ob in set(merged["key_details"]["obligations"]):
                        st.markdown(f"- {ob}")

            # Risks
            if merged["risks"]:
                st.markdown("#### 🚨 Risk Flags")
                for risk in merged["risks"]:
                    level = risk.get("level", "LOW")
                    desc = risk.get("description", "")
                    if level == "HIGH":
                        st.error(f"🔴 HIGH RISK: {desc}")
                    elif level == "MEDIUM":
                        st.warning(f"🟡 MEDIUM RISK: {desc}")
                    else:
                        st.success(f"🟢 LOW RISK: {desc}")

            st.markdown("---")

    elif pasted_text:
        st.markdown("---")
        chunks = chunk_text(pasted_text)

        for i, chunk in enumerate(chunks):
            entities = extract_entities(chunk)
            result = analyze_chunk(chunk, entities)

            st.markdown(f"## Section {i+1}")

            # Summary
            c1, c2 = st.columns(2)
            with c1:
                st.info(f"🇬🇧 **English:**\n\n{result.get('summary_english', '')}")
            with c2:
                st.info(f"🇮🇳 **Hindi:**\n\n{result.get('summary_hindi', '')}")

            # Key Details
            kd = result.get("key_details", {})
            if any(kd.values()):
                st.markdown("#### 🔍 Key Details")
                if kd.get("amounts"):
                    st.markdown(f"**💰 Money:** {', '.join(set(kd['amounts']))}")
                if kd.get("deadlines"):
                    st.markdown(f"**📅 Deadlines:** {', '.join(set(kd['deadlines']))}")
                if kd.get("obligations"):
                    st.markdown("**📋 Obligations:**")
                    for ob in set(kd["obligations"]):
                        st.markdown(f"- {ob}")

            # Risks
            if result.get("risks"):
                st.markdown("#### 🚨 Risk Flags")
                for risk in result.get("risks", []):
                    level = risk.get("level", "LOW")
                    desc = risk.get("description", "")
                    if level == "HIGH":
                        st.error(f"🔴 HIGH RISK: {desc}")
                    elif level == "MEDIUM":
                        st.warning(f"🟡 MEDIUM RISK: {desc}")
                    else:
                        st.success(f"🟢 LOW RISK: {desc}")

            st.markdown("---")

    else:
        st.warning("Please upload a PDF or paste some text first.")