from fastapi import APIRouter, UploadFile, File
from routes.process import extract_text_from_file
from llm.quiz_generator import generate_quiz

router = APIRouter()

@router.post("/quiz")
async def generate_quiz_from_file(file: UploadFile = File(...)):
    try:
        # Read file and extract text
        text = await extract_text_from_file(file)

        # Truncate text to avoid token length errors
        max_length = 1500  # Adjust as needed to fit your model
        truncated_text = text[:max_length]

        # Generate quiz from truncated text
        quiz = generate_quiz(truncated_text)
        print("📝 Truncated Text:", truncated_text[:300], "...")


        # Log for debugging
        print("✅ QUIZ GENERATED:", quiz)

        # If quiz is empty, fallback dummy quiz (for frontend confirmation)
        if not quiz:
            quiz = [
                {
                    "question": "What is the capital of France?",
                    "type": "MCQ",
                    "options": ["Berlin", "Madrid", "Paris", "Rome"],
                    "answer": "Paris"
                },
                {
                    "question": "True or False: The sun rises in the west.",
                    "type": "TrueFalse",
                    "answer": "False"
                },
                {
                    "question": "Name a programming language that starts with 'P'.",
                    "type": "Short",
                    "answer": "Python"
                }
            ]
            print("⚠️ Using fallback dummy quiz.")

        return {"quiz": quiz}

    except Exception as e:
        print("❌ QUIZ GENERATION ERROR:", e)
        return {"error": str(e), "quiz": []}
