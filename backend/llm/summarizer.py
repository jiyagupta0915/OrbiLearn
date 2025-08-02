from transformers import pipeline, AutoTokenizer


model_name = "facebook/bart-large-cnn"
summarizer_pipeline = pipeline("summarization", model=model_name, device=-1)
tokenizer = AutoTokenizer.from_pretrained(model_name)

MAX_TOKENS = 1024

def split_text(text: str) -> list:
    inputs = tokenizer(text, return_tensors="pt", truncation=False)
    input_ids = inputs["input_ids"][0]

    chunks = []
    for i in range(0, len(input_ids), MAX_TOKENS):
        chunk_ids = input_ids[i:i + MAX_TOKENS]
        if len(chunk_ids) == 0:
            continue
        try:
            chunk_text = tokenizer.decode(chunk_ids, skip_special_tokens=True).strip()
            if chunk_text and len(chunk_text.split()) > 10:
                print(f"[CHUNK OK] {len(chunk_text)} chars, {len(chunk_ids)} tokens")
                chunks.append(chunk_text)
            else:
                print("[CHUNK SKIPPED] Too short or empty")
        except Exception as e:
            print(f"[CHUNK DECODE ERROR] {e}")
            continue
    return chunks

def summarize_text(text: str) -> str:
    if not text.strip():
        return "No content to summarize."

    try:
        chunks = split_text(text)
        summaries = []

        for chunk in chunks:
            try:
                result = summarizer_pipeline(
                    chunk,
                    max_length=350,
                    min_length=200,
                    do_sample=False
                )
                summary = result[0].get("summary_text", "")
                if summary:
                    summaries.append(summary.strip())
            except Exception as e:
                print(f"[CHUNK SUMMARIZE ERROR] {e}")
                continue

        if not summaries:
            return "No valid content to summarize."

        return " ".join(summaries)

    except Exception as e:
        print(f"[SUMMARIZATION ERROR] {e}")
        return "Error during summarization"
