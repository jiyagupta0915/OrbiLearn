import json
import re
import torch
from transformers import pipeline

try:
    quiz_generator_pipeline = pipeline(
        "text2text-generation",
        model="google/flan-t5-large",
        device=0 if torch.cuda.is_available() else -1,
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
    )
    print(" Flan-T5-large pipeline loaded successfully.")
except Exception as e:
    print(f" Error loading Flan-T5-large pipeline: {e}")
    quiz_generator_pipeline = None


# === Prompt Template ===
def generate_quiz_prompt(text: str) -> str:
    return (
        "You are an expert quiz creator. Based on the given passage, generate exactly 5 multiple-choice questions "
        "(MCQs) in a **valid JSON array format**. Each object must have keys: "
        "\"type\" (always \"MCQ\"), \"question\", \"options\" (4 strings), and \"answer\" (A/B/C/D).\n\n"
        "--- PASSAGE ---\n"
        f"{text.strip()}\n\n"
        "--- JSON QUIZ ---"
    )


# === Run model with error-safe inference ===
def run_model(prompt: str) -> str:
    if not quiz_generator_pipeline:
        print(" Model not initialized.")
        return ""
    print("Running inference...")
    try:
        output = quiz_generator_pipeline(
            prompt,
            max_new_tokens=512,
            do_sample=False,
            temperature=0.7,
            top_p=0.9,
            repetition_penalty=1.2
        )[0]["generated_text"]
        return output.strip()
    except Exception as e:
        print(f" Model inference failed: {e}")
        return ""


# === Parse raw output safely into questions ===
def parse_quiz_output(raw_output: str) -> list:
    print("🔍 Parsing model output...")

    # Try direct JSON parse first
    try:
        if raw_output.startswith("["):
            parsed = json.loads(raw_output)
            return validate_questions(parsed)
    except json.JSONDecodeError:
        pass  # Fallback to regex parse below

    # Clean up extra tokens or weird formats
    cleaned = raw_output.strip()

    # Try to isolate JSON array block
    match = re.search(r"\[\s*{.*?}\s*]", cleaned, re.DOTALL)
    if match:
        try:
            parsed = json.loads(match.group(0))
            return validate_questions(parsed)
        except json.JSONDecodeError as e:
            print(f" JSON parse error: {e}")

    print(" Could not parse JSON properly.")
    return []


# === Validate structure of parsed quiz questions ===
def validate_questions(parsed_list: list) -> list:
    valid = []
    option_letters = ["A", "B", "C", "D"]

    for i, q in enumerate(parsed_list):
        try:
            if not all(k in q for k in ["type", "question", "options", "answer"]):
                continue
            if not isinstance(q["options"], list) or len(q["options"]) != 4:
                continue
            if q["answer"] not in option_letters:
                continue
            valid.append(q)
        except Exception:
            continue

    print(f"✅ {len(valid)} valid questions parsed.")
    return valid[:5]


# === Fallback questions ===
def get_fallback_questions() -> list:
    return [
        {
            "type": "MCQ",
            "question": "Who proposed the theory of relativity?",
            "options": ["Isaac Newton", "Albert Einstein", "Niels Bohr", "Galileo Galilei"],
            "answer": "Albert Einstein",
        },
        {
            "type": "MCQ",
            "question": "Which phenomenon is explained by General Relativity?",
            "options": ["Gravity", "Magnetism", "Electricity", "Light speed"],
            "answer": "Gravity",
        },
        {
            "type": "MCQ",
            "question": "Which experiment first demonstrated the isotropy of light speed?",
            "options": ["Ives–Stilwell", "Michelson–Morley", "Kennedy–Thorndike", "Planck’s Experiment"],
            "answer": "Michelson-Morley",
        },
        {
            "type": "MCQ",
            "question": "What unified concept did relativity introduce?",
            "options": ["Quantum fields", "Wave–particle duality", "Spacetime", "Atomic nuclei"],
            "answer": "Spacetime",
        },
        {
            "type": "MCQ",
            "question": "Which modern technology must account for relativistic effects to work accurately?",
            "options": ["Bluetooth", "GPS", "WiFi", "Radar"],
            "answer": "GPS",
        },
    ]


# === Main Quiz Generator ===
def generate_quiz(text: str) -> list:
    if quiz_generator_pipeline is None:
        print(" Falling back: Model not available.")
        return get_fallback_questions()

    input_text = text[:500].strip()  # Truncate to reduce token load
    print(f" Input length: {len(input_text)} chars")

    prompt = generate_quiz_prompt(input_text)
    raw_output = run_model(prompt)

    # Save for debug
    with open("raw_output.txt", "w", encoding="utf-8") as f:
        f.write(raw_output)

    questions = parse_quiz_output(raw_output)
    if len(questions) < 5:
        print(" Generated quiz is incomplete. Using fallback.")
        return get_fallback_questions()

    return questions
