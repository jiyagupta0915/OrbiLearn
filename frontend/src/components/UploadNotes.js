import React, { useState } from "react";
import { useNavigate } from "react-router-dom";

const UploadNotes = () => {
  const [file, setFile] = useState(null);
  const [summary, setSummary] = useState("");
  const [quiz, setQuiz] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
    setSummary("");
    setQuiz([]);
    setError("");
  };

  const handleGenerate = async () => {
    if (!file) {
      setError("Please select a file first.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setLoading(true);
    setError("");

    try {
      const summaryRes = await fetch("http://localhost:8000/api/summarize", {
        method: "POST",
        body: formData,
      });
      const summaryData = await summaryRes.json();
      setSummary(summaryData.summary);

      const quizRes = await fetch("http://localhost:8000/api/quiz", {
        method: "POST",
        body: formData,
      });
      const quizData = await quizRes.json();
      setQuiz(quizData.quiz || []);
    } catch (err) {
      setError("Error generating content. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleTakeQuiz = () => {
    navigate("/quiz", { state: { quiz, fileName: file.name } });
  };

  return (
    <div>
      {/* Header/Navbar */}
      <header className="app-header">
        <img src="/logo.svg" alt="logo" className="logo-placeholder" />
        <div>
          <h1 className="main-title">Study Assistant</h1>
          <p className="subtitle">An AI-powered student companion</p>
        </div>
      </header>

      <div className="max-w-3xl mx-auto p-6">
        <h2 className="text-2xl font-semibold text-center mb-6">📚 Summarizer and Quiz Generator</h2>
        <div className="container">
          <input type="file" accept=".pdf,.txt,.docx" onChange={handleFileChange} />
          <button onClick={handleGenerate} className="mt-4 bg-red">
            Generate Summary & Quiz
          </button>

          {loading && <p className="mt-4">⏳ Generating...</p>}
          {error && <p className="error-text mt-4">❌ {error}</p>}

          {summary && (
            <div className="mt-6">
              <h2 className="text-xl font-semibold">📝 Summary:</h2>
              <div className="container">
                <p>{summary}</p>
              </div>

              {quiz.length > 0 && (
                <button onClick={handleTakeQuiz} className="mt-4 bg-red">
                  🧠 Take Quiz
                </button>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default UploadNotes;
