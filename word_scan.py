import spacy

nlp = spacy.load("en_core_web_sm")

# Words that signal risk to the reader
RISK_KEYWORDS = [
    "penalty", "forfeited", "liable", "terminate",
    "forfeit", "damages", "legal action", "eviction",
    "default", "breach", "seized"
]

# Words that signal an obligation on the reader
OBLIGATION_WORDS = ["shall", "must", "required to", "obligated"]


def extract_entities(text):
    """
    Run spaCy NER + custom keyword scan on a chunk of text.
    Returns a dict with everything found.
    """
    doc = nlp(text)

    # --- Named Entity Recognition ---
    money_found = []
    dates_found = []
    persons_found = []

    for ent in doc.ents:
        if ent.label_ == "MONEY":
            money_found.append(ent.text)
        elif ent.label_ in ["DATE", "TIME"]:
            dates_found.append(ent.text)
        elif ent.label_ == "PERSON":
            persons_found.append(ent.text)

    # --- Risk Keyword Scan ---
    text_lower = text.lower()
    risks_found = [w for w in RISK_KEYWORDS if w in text_lower]

    # --- Obligation Sentences ---
    obligations = []
    for sent in doc.sents:
        if any(word in sent.text.lower() for word in OBLIGATION_WORDS):
            obligations.append(sent.text.strip())

    return {
        "money": money_found,
        "dates": dates_found,
        "persons": persons_found,
        "risk_keywords": risks_found,
        "obligations": obligations
    }


if __name__ == "__main__":
    sample = """The Lessee shall pay ₹50,000 deposit before moving in.
    The deposit shall be forfeited if the tenant leaves before 11 months.
    The Lessee must pay 2 months rent as penalty for early termination."""

    result = extract_entities(sample)
    for key, val in result.items():
        print(f"{key}: {val}")