import React, { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";

const QuizPage = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const quiz = location.state?.quiz || [];
  const fileName = location.state?.fileName || "unknown_file.txt";
  const [userAnswers, setUserAnswers] = useState(new Array(quiz.length).fill(""));
  const [score, setScore] = useState(null);
  const [submitStatus, setSubmitStatus] = useState("");

  const handleOptionChange = (index, value) => {
    const updated = [...userAnswers];
    updated[index] = value;
    setUserAnswers(updated);
  };

  const handleSubmit = async () => {
    let userScore = 0;
    quiz.forEach((q, idx) => {
      if (q.type !== "Short" && userAnswers[idx]?.toLowerCase() === q.answer?.toLowerCase()) {
        userScore++;
      }
    });

    setScore(userScore);

    const submissionData = quiz.map((q, idx) => ({
      user_id: "user123",
      question: q.question,
      selected_option: userAnswers[idx],
      correct_option: q.answer,
      is_correct: userAnswers[idx]?.toLowerCase() === q.answer?.toLowerCase(),
      score: userScore,
      file_name: fileName,
      attempted_on: new Date().toISOString(),
    }));

    try {
      const response = await fetch("http://localhost:8000/api/quiz/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(submissionData),
      });

      if (response.ok) {
        setSubmitStatus("✅ Your answers have been saved.");
      } else {
        setSubmitStatus("⚠️ Score shown locally. Failed to save quiz.");
      }
    } catch {
      setSubmitStatus("⚠️ Score shown locally. Error occurred while saving.");
    }
  };

  return (
    <div className="max-w-3xl mx-auto p-6">
      <h2 className="text-4xl font-extrabold mb-6 text-center">🧠 Quiz Time!</h2>

      {quiz.map((q, idx) => (
        <div key={idx} className="container">
          <p><strong>Q{idx + 1}:</strong> {q.question}</p>

          {q.type === "MCQ" &&
            q.options?.map((opt, i) => (
              <label key={i} className="quiz-option">
                <input
                  type="radio"
                  name={`q-${idx}`}
                  value={opt}
                  checked={userAnswers[idx] === opt}
                  onChange={() => handleOptionChange(idx, opt)}
                />{" "}
                {opt}
              </label>
            ))}

          {q.type === "TrueFalse" &&
            ["True", "False"].map((val, i) => (
              <label key={i} className="quiz-option">
                <input
                  type="radio"
                  name={`q-${idx}`}
                  value={val}
                  checked={userAnswers[idx] === val}
                  onChange={() => handleOptionChange(idx, val)}
                />{" "}
                {val}
              </label>
            ))}

          {q.type === "Short" && (
            <input
              type="text"
              className="quiz-option"
              value={userAnswers[idx] || ""}
              onChange={(e) => handleOptionChange(idx, e.target.value)}
            />
          )}
        </div>
      ))}

      <button onClick={handleSubmit} className="mt-6 bg-red">
        ✅ Submit Quiz
      </button>

      {score !== null && (
        <div className="mt-6 container">
          <h3 className="text-xl font-semibold">🎉 You scored {score} / {quiz.length}</h3>
          <p className="status-msg mt-1">{submitStatus}</p>
          <button onClick={() => navigate("/")} className="mt-4 bg-red">
            🔙 Back to Home
          </button>
        </div>
      )}
    </div>
  );
};

export default QuizPage;
