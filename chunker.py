import spacy

nlp = spacy.load("en_core_web_sm")

def chunk_text(text, max_tokens=450, overlap=2):
    """
    Split text into overlapping chunks using real sentences.
    overlap = how many sentences to repeat at start of next chunk
    """

    # spaCy splits into proper sentences
    doc = nlp(text)
    sentences = [sent.text.strip() for sent in doc.sents]

    chunks = []
    current_chunk = []
    current_length = 0

    for i, sentence in enumerate(sentences):
        word_count = len(sentence.split())
        print(f"Processing sentence {i+1}/{len(sentences)}: '{sentence[:50]}...' ({word_count} words)")
        current_chunk.append(sentence)
        print(f"Current chunk length (in words): {current_chunk}")
        current_length += word_count
        print(f"Current chunk total length: {current_length} words")

        # When chunk is big enough, save it
        if current_length >= max_tokens:
            chunks.append(" ".join(current_chunk))

            # Keep last N sentences as overlap for next chunk
            current_chunk = current_chunk[-overlap:]
            current_length = sum(len(s.split()) for s in current_chunk)

    # Don't forget the last chunk
    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks


if __name__ == "__main__":
    from ingest import read_document
    text = read_document("data/samples/test.txt")
    chunks = chunk_text(text)

    print(f"Total chunks: {len(chunks)}")
    print("\n--- CHUNK 1 ---\n")
    print(chunks[0])