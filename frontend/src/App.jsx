import { useState } from "react";
import "./App.css";

export default function App() {
  const [inputType, setInputType] = useState("text");
  const [content, setContent] = useState("");
  const [loading, setLoading] = useState(false);

  const [result, setResult] = useState(null);
  const [keywords, setKeywords] = useState([]);
  const [sentiment, setSentiment] = useState(null);

  const analyzeContent = async () => {
    if (!content.trim()) return;

    setLoading(true);
    setResult(null);
    setKeywords([]);
    setSentiment(null);

    try {
      const response = await fetch("http://127.0.0.1:5000/predict", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          type: inputType,
          content,
        }),
      });

      const data = await response.json();

      if (data.status === "success") {
        setResult(data);
        setKeywords(data.keywords || []);
        setSentiment(data.sentiment || null);
      } else {
        setResult({
          status: "error",
          message: data.message || "Something went wrong",
        });
      }
    } catch (error) {
      console.error(error);
      setResult({
        status: "error",
        message: "Server connection failed",
      });
    }

    setLoading(false);
  };

  return (
    <div className="app">
      <div className="background"></div>

      <div className="container">
        {/* HERO */}
        <div className="hero">
          <h1>📰 AI Fake News Detector</h1>
          <p>Analyze articles, sentiment, and credibility using AI</p>
        </div>

        {/* INPUT CARD */}
        <div className="card">
          <div className="toggle">
            <button
              className={inputType === "text" ? "active" : ""}
              onClick={() => setInputType("text")}
            >
              Text
            </button>

            <button
              className={inputType === "url" ? "active" : ""}
              onClick={() => setInputType("url")}
            >
              URL
            </button>
          </div>

          <textarea
            placeholder={
              inputType === "text"
                ? "Paste news article here..."
                : "Paste article URL here..."
            }
            value={content}
            onChange={(e) => setContent(e.target.value)}
          />

          <button
            className="analyze-btn"
            onClick={analyzeContent}
            disabled={loading}
          >
            {loading ? "Analyzing..." : "Analyze Content"}
          </button>
        </div>

        {/* LOADING */}
        {loading && (
          <div className="loading-card">
            <div className="spinner"></div>
            <h3>Analyzing News...</h3>
          </div>
        )}

        {/* ERROR */}
        {result && result.status === "error" && (
          <div className="error-card">
            <h3>⚠️ Error</h3>
            <p>{result.message}</p>
          </div>
        )}

        {/* DASHBOARD */}
        {result && result.status === "success" && (
          <div className="result-card">

            <h2>📊 Analysis Dashboard</h2>

            {/* BADGE */}
            <div
              className={`badge ${
                result.prediction === "FAKE" ? "fake" : "real"
              }`}
            >
              {result.prediction}
            </div>

            {/* STATS GRID */}
            <div className="stats">
              <div className="stat-box">
                <h4>Confidence</h4>
                <p>{result.confidence}%</p>
              </div>

              <div className="stat-box">
                <h4>Real Score</h4>
                <p>{result.real_probability}%</p>
              </div>

              <div className="stat-box">
                <h4>Fake Score</h4>
                <p>{result.fake_probability}%</p>
              </div>

              <div className="stat-box">
                <h4>Length</h4>
                <p>{result.article_length}</p>
              </div>
            </div>

            {/* CONFIDENCE BAR */}
            <div className="confidence">
              <label>Confidence Meter</label>

              <div className="progress">
                <div
                  className="progress-fill"
                  style={{ width: `${result.confidence}%` }}
                ></div>
              </div>
            </div>

            {/* SENTIMENT */}
            {sentiment && (
              <div className="sentiment-box">
                <h3>🧠 Sentiment Analysis</h3>
                <p>
                  {sentiment.label} ({sentiment.score}%)
                </p>
              </div>
            )}

            {/* KEYWORDS */}
            {keywords.length > 0 && (
              <div className="keywords">
                <h3>🔑 Key Topics</h3>

                <div className="keyword-list">
                  {keywords.map((k, i) => (
                    <span key={i} className="keyword">
                      {k}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* SUMMARY */}
            <h3>📝 Article Summary</h3>
            <p>{result.summary}</p>
          </div>
        )}
      </div>
    </div>
  );
}