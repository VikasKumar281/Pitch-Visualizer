import re

_nltk_ready = False

try:
    import nltk
    try:
        nltk.data.find("tokenizers/punkt_tab")
        _nltk_ready = True
    except LookupError:
        try:
            nltk.download("punkt_tab", quiet=True)
            nltk.download("punkt", quiet=True)
            _nltk_ready = True
        except Exception:
            pass

    if _nltk_ready:
        from nltk.tokenize import sent_tokenize
        print("[Segmenter] Using NLTK sentence tokenizer.")
    else:
        print("[Segmenter] NLTK punkt unavailable, using regex fallback.")

except ImportError:
    print("[Segmenter] NLTK not installed, using regex fallback.")


def _regex_sentence_split(text: str) -> list[str]:
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s.strip() for s in sentences if s.strip()]


def segment_narrative(text: str, min_scenes: int = 3, max_scenes: int = 8) -> list[dict]:
    text = text.strip()

    if not text:
        return [{"index": 1, "text": "No text provided.", "word_count": 3}]

    if _nltk_ready:
        sentences = sent_tokenize(text)
    else:
        sentences = _regex_sentence_split(text)

    sentences = [s.strip() for s in sentences if s.strip()]

    if not sentences:
        sentences = [text]

    while len(sentences) < min_scenes and len(sentences) > 1:
        longest_idx = max(range(len(sentences)), key=lambda i: len(sentences[i]))
        s = sentences[longest_idx]

        parts = re.split(r'[,;]\s+', s, maxsplit=1)

        if len(parts) == 2 and all(p.strip() for p in parts):
            sentences = sentences[:longest_idx] + parts + sentences[longest_idx + 1:]
        else:
            break

    if len(sentences) > max_scenes:
        merged = []
        bucket = []

        target = len(sentences) // max_scenes + 1

        for s in sentences:
            bucket.append(s)

            if len(bucket) >= target:
                merged.append(" ".join(bucket))
                bucket = []

        if bucket:
            merged.append(" ".join(bucket))

        sentences = merged[:max_scenes]

    return [
        {
            "index": i + 1,
            "text": s,
            "word_count": len(s.split()),
        }
        for i, s in enumerate(sentences)
    ]