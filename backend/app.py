print("1")
from flask import Flask, request, jsonify
from flask_cors import CORS
print("3")

import joblib
print("4")

import numpy as np
print("5")

from newspaper import Article
print("6")

from transformers import pipeline
print("7")
from sklearn.feature_extraction.text import TfidfVectorizer
print("8")

import traceback
print("9")


# -----------------------------------
# FLASK APP
# -----------------------------------

app = Flask(__name__)
CORS(app)

print("STEP 2: Flask App Created")

# -----------------------------------
# LOAD ML MODEL
# -----------------------------------

print("STEP 3: Loading Fake News Model...")

model = joblib.load(
    r"C:\Users\UDAY\Desktop\fakenews\backend\model.pkl"
)

print("STEP 4: Model Loaded")

vectorizer = joblib.load(
    r"C:\Users\UDAY\Desktop\fakenews\backend\vectorizer.pkl"
)

print("STEP 5: Vectorizer Loaded")

# -----------------------------------
# NLP MODELS
# -----------------------------------

print("STEP 6: Loading Sentiment Model...")

sentiment_model = pipeline(
    "sentiment-analysis",
    model="distilbert-base-uncased-finetuned-sst-2-english"
)

print("STEP 7: Sentiment Model Loaded")

print("STEP 8: Loading Summarizer...")

summarizer = pipeline(
    "summarization",
    model="sshleifer/distilbart-cnn-12-6"
)

print("STEP 9: Summarizer Loaded")

print("STEP 10: Loading KeyBERT...")



print("STEP 11: KeyBERT Loaded")

print("=" * 60)
print("ALL MODELS LOADED SUCCESSFULLY")
print("=" * 60)

# -----------------------------------
# FUNCTIONS
# -----------------------------------

def extract_article(url):
    try:
        print("Extracting article from URL...")

        article = Article(url)
        article.download()
        article.parse()

        print("Article extracted successfully")

        return article.title + " " + article.text

    except Exception as e:
        print("Article Extraction Error:")
        print(e)
        return ""


def generate_summary(text):
    try:
        print("Generating summary...")

        if len(text) < 200:
            return text

        summary = summarizer(
            text[:1024],
            max_length=120,
            min_length=40,
            do_sample=False
        )

        print("Summary generated")

        return summary[0]["summary_text"]

    except Exception as e:
        print("Summary Error:")
        print(e)
        return "Summary unavailable."


def get_sentiment(text):
    try:
        print("Running sentiment analysis...")

        result = sentiment_model(text[:512])[0]

        print("Sentiment complete")

        return {
            "label": result["label"],
            "score": round(result["score"] * 100, 2)
        }

    except Exception as e:
        print("Sentiment Error:")
        print(e)

        return {
            "label": "UNKNOWN",
            "score": 0
        }


def extract_keywords(text):
    try:
        print("Extracting keywords...")

        vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=8
        )

        vectorizer.fit([text])

        keywords = list(vectorizer.get_feature_names_out())

        print("Keywords extracted")

        return keywords

    except Exception as e:
        print("Keyword Error:")
        print(e)
        return []
# -----------------------------------
# ROUTES
# -----------------------------------

@app.route("/")
def home():
    return "🚀 Fake News Detection API Running"


@app.route("/predict", methods=["POST"])
def predict():
    try:

        print("\n")
        print("=" * 60)
        print("NEW REQUEST RECEIVED")
        print("=" * 60)

        data = request.get_json()

        print("Request Data:", data)

        input_type = data.get("type", "text")
        content = data.get("content", "").strip()

        print("Input Type:", input_type)
        print("Content Length:", len(content))

        if not content:
            return jsonify({
                "status": "error",
                "message": "No content provided"
            }), 400

        # -------------------------------
        # URL ANALYSIS
        # -------------------------------

        if input_type == "url":

            text = extract_article(content)

            if not text:
                return jsonify({
                    "status": "error",
                    "message": "Could not extract article."
                }), 400

        else:
            text = content

        print("Text Ready")

        # -------------------------------
        # FAKE NEWS PREDICTION
        # -------------------------------

        print("Vectorizing...")

        text_vec = vectorizer.transform([text])

        print("Predicting...")

        prediction = model.predict(text_vec)[0]

        print("Prediction:", prediction)

        print("Calculating confidence...")

        decision_score = float(
            model.decision_function(text_vec)[0]
        )

        print("Decision Score:", decision_score)

        confidence = round(
            100 / (1 + np.exp(-abs(decision_score))),
            2
        )

        real_prob = round(
            100 / (1 + np.exp(-decision_score)),
            2
        )

        fake_prob = round(
            100 - real_prob,
            2
        )

        result = "REAL" if prediction == 1 else "FAKE"

        print("Result:", result)

        # -------------------------------
        # NLP FEATURES
        # -------------------------------

        summary = generate_summary(text)

        sentiment = get_sentiment(text)

        keywords = extract_keywords(text)

        print("All NLP tasks completed")

        # -------------------------------
        # RESPONSE
        # -------------------------------

        response = {
            "status": "success",
            "prediction": result,
            "confidence": confidence,
            "real_probability": real_prob,
            "fake_probability": fake_prob,
            "article_length": len(text),
            "summary": summary,
            "sentiment": sentiment,
            "keywords": keywords
        }

        print("Response sent successfully")

        return jsonify(response)

    except Exception as e:

        print("\n")
        print("=" * 60)
        print("ERROR OCCURRED")
        print("=" * 60)

        traceback.print_exc()

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# -----------------------------------
# START SERVER
# -----------------------------------

if __name__ == "__main__":

    print("\n")
    print("=" * 60)
    print("STARTING FLASK SERVER")
    print("=" * 60)

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )