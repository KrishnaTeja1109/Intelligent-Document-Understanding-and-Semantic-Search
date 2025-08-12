# metadata_extraction.py
import spacy

from config import SPACY_MODEL

nlp = spacy.load(SPACY_MODEL)

def extract_metadata(text: str, max_snippet_chars: int = 300):
    doc = nlp(text)
    entities = [(ent.text, ent.label_) for ent in doc.ents]

    tokens = [token.lemma_.lower() for token in doc if token.is_alpha and not token.is_stop and token.pos_ in ("NOUN", "PROPN")]
    freq = {}
    for t in tokens:
        freq[t] = freq.get(t, 0) + 1
    keywords = [t for t, _ in sorted(freq.items(), key=lambda x: x[1], reverse=True)[:20]]

    snippet = text[:max_snippet_chars].replace("\n", " ")
    return entities, keywords, snippet