import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import UploadNotes from "./components/UploadNotes";
import QuizPage from "./components/QuizPage";
import "./App.css";

const App = () => (
  <div className="App">
    <Router>
      <Routes>
        <Route path="/" element={<UploadNotes />} />
        <Route path="/quiz" element={<QuizPage />} />

      </Routes>
    </Router>
  </div>
);

export default App;
