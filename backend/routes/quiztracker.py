
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from llm.db import get_connection  
from datetime import datetime

router = APIRouter()

class QuizAttempt(BaseModel):
    user_id: str
    question: str
    selected_option: str
    correct_option: str
    is_correct: bool
    score: int
    file_name:str
    attempted_on: datetime

@router.post("/quiz/submit")
def submit_quiz(attempts: List[QuizAttempt]):
    conn = get_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="DB connection failed")
    cursor = conn.cursor()

    for att in attempts:
        cursor.execute(
            """
            INSERT INTO quiz_attempts
              (user_id, question, selected_option, correct_option, is_correct, score, attempted_at, filename)
            VALUES
              (%s, %s, %s, %s, %s,%s,%s,%s)
            """,
            (
                att.user_id,
                att.question,
                att.selected_option,
                att.correct_option,
                att.is_correct,
                att.score,
                att.attempted_on,
                att.file_name
                
            ),
        )

    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Quiz attempts recorded successfully"}


@router.get("/api/quiz/history/{user_id}")
def get_quiz_history(user_id: str):
    conn = get_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="DB connection failed")
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM quiz_attempts WHERE user_id = %s ORDER BY timestamp DESC",
        (user_id,),
    )
    records = cursor.fetchall()
    cursor.close()
    conn.close()
    return {"history": records}
