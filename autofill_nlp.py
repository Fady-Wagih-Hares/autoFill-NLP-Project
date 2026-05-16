# ============================================================
# Autofill System using Gemini API + Bigram Language Model
# ============================================================
# This program predicts the next word you might type.
# It uses Google's Gemini AI to suggest the next words.
#
# Setup:
#   1. Put your Gemini API key in the .env file
#   2. Run: python autofill_nlp.py
#   3. Open browser: http://127.0.0.1:5000
# ============================================================

import os
import re
import json
from flask import Flask, render_template_string, request, jsonify
from dotenv import load_dotenv
from google import genai

# Load the API key from the .env file
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Create the Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)

# ============================================================
# THE SYSTEM PROMPT FOR GEMINI
# ============================================================
# This tells Gemini how to behave. We ask it to act like a
# bigram language model and return only the predicted next words.
# ============================================================

SYSTEM_PROMPT = """You are a next-word prediction engine (bigram-style autofill system).

The user will give you a sentence or a few words. Your job is to predict the 5 most likely next words that could follow.

Rules:
- Return ONLY a JSON array of objects, nothing else.
- Each object has "word" (the predicted next word) and "probability" (a number from 0 to 100 showing how likely it is).
- The probabilities should add up to roughly 100.
- Order them from most likely to least likely.
- Only return single words, not phrases.
- Do not include any explanation, just the JSON array.

Example input: "natural language"
Example output: [{"word": "processing", "probability": 65}, {"word": "understanding", "probability": 15}, {"word": "model", "probability": 10}, {"word": "generation", "probability": 5}, {"word": "analysis", "probability": 5}]
"""

# ============================================================
# FUNCTION: Ask Gemini for next-word predictions
# ============================================================
def get_suggestions_from_gemini(user_input):
    """
    Send the user's text to Gemini API and get next-word suggestions back.
    """
    try:
        # Call the Gemini API
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_input,
            config={
                "system_instruction": SYSTEM_PROMPT,
                "temperature": 0.3,  # low temperature = more predictable answers
            },
        )

        # Get the text from Gemini's response
        raw_text = response.text.strip()

        # Sometimes Gemini wraps JSON in ```json ... ```, so we remove that
        if raw_text.startswith("```"):
            raw_text = raw_text.split("\n", 1)[1]  # remove first line
            raw_text = raw_text.rsplit("```", 1)[0]  # remove last ```

        # Parse the JSON array
        suggestions = json.loads(raw_text)
        return suggestions

    except Exception as e:
        # If anything goes wrong, return an error message
        print(f"Error calling Gemini: {e}")
        return [{"word": f"Error: {str(e)}", "probability": 0}]


# ============================================================
# FLASK APP (the web server)
# ============================================================

app = Flask(__name__)

# The HTML page with a text box and a "Predict" button
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>NLP Autofill</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            padding: 40px;
            background-color: #f4f4f9;
        }
        .container {
            max-width: 600px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }
        h1 { color: #333; }

        input[type="text"] {
            width: 100%;
            padding: 10px;
            font-size: 16px;
            border: 1px solid #ccc;
            border-radius: 5px;
            margin-bottom: 10px;
            box-sizing: border-box;
        }

        button {
            padding: 10px 24px;
            font-size: 16px;
            background-color: #4f6df5;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            margin-bottom: 20px;
        }
        button:hover { background-color: #3b5bdb; }
        button:disabled { background-color: #aaa; cursor: not-allowed; }

        ul { list-style-type: none; padding: 0; }
        li {
            background: #e2e8f0;
            margin: 5px 0;
            padding: 10px;
            border-radius: 5px;
            font-size: 16px;
        }
        .prob { color: #555; font-size: 14px; float: right; }
        .loading { color: #888; font-style: italic; }
    </style>
</head>
<body>

<div class="container">
    <h1>📝 NLP Autofill System</h1>
    <p>Type some words, then press the button to get predictions from Gemini AI.</p>

    <input type="text" id="userInput" placeholder="example: natural language ...">
    <br>
    <button id="predictBtn" onclick="fetchSuggestions()">🔮 Predict Next Word</button>

    <h3>Suggestions:</h3>
    <ul id="suggestionList">
        <li style="background: transparent; color: #888;">
            Type something and press the button.
        </li>
    </ul>
</div>

<script>
    // This function runs ONLY when the button is clicked
    function fetchSuggestions() {
        let text = document.getElementById("userInput").value;
        let list = document.getElementById("suggestionList");
        let btn = document.getElementById("predictBtn");

        // Don't do anything if the input is empty
        if (text.trim() === "") {
            list.innerHTML = '<li style="background:transparent;color:#888;">Please type something first.</li>';
            return;
        }

        // Show loading message and disable the button
        list.innerHTML = '<li class="loading">⏳ Asking Gemini AI...</li>';
        btn.disabled = true;
        btn.textContent = "Loading...";

        // Send the text to our Python server
        fetch("/suggest?q=" + encodeURIComponent(text))
            .then(response => response.json())
            .then(data => {
                list.innerHTML = "";

                if (data.length === 0) {
                    list.innerHTML = '<li style="background:transparent;color:#d9534f;">No suggestions found.</li>';
                } else {
                    for (let i = 0; i < data.length; i++) {
                        let li = document.createElement("li");
                        li.innerHTML = '<b>' + (i+1) + '. ' + data[i].word + '</b>' +
                                       '<span class="prob">' + data[i].probability + '%</span>';
                        list.appendChild(li);
                    }
                }

                // Re-enable the button
                btn.disabled = false;
                btn.textContent = "🔮 Predict Next Word";
            })
            .catch(err => {
                list.innerHTML = '<li style="color:red;">Something went wrong. Check the console.</li>';
                btn.disabled = false;
                btn.textContent = "🔮 Predict Next Word";
            });
    }
</script>

</body>
</html>
"""

# Route 1: Show the webpage
@app.route("/")
def home():
    return render_template_string(HTML_PAGE)

# Route 2: The API that JavaScript calls when button is pressed
@app.route("/suggest")
def suggest():
    user_query = request.args.get("q", "")

    if user_query.strip() == "":
        return jsonify([])

    # Ask Gemini for suggestions
    suggestions = get_suggestions_from_gemini(user_query)
    return jsonify(suggestions)


# ============================================================
# RUN THE APP
# ============================================================
if __name__ == "__main__":
    print("Starting NLP Autofill server...")
    print("Open your browser at: http://127.0.0.1:5000")
    app.run(debug=True)


# ============================================================
# MODULE EXPLANATION
# ============================================================
#
# HOW THIS PROGRAM WORKS:
# -----------------------
#
# 1. GEMINI API:
#    Instead of building our own bigram model from scratch,
#    we use Google's Gemini AI. We send it a "system prompt"
#    that tells it to act like a next-word prediction engine.
#    It returns the top 5 most likely next words as JSON.
#
# 2. SYSTEM PROMPT:
#    The system prompt is the secret sauce. It tells Gemini:
#    "You are a next-word prediction engine. Given some words,
#     predict the 5 most likely next words with probabilities."
#    This makes Gemini behave exactly like a bigram autofill.
#
# 3. FLASK SERVER:
#    Flask runs a small web server on your computer.
#    It has two URLs:
#      "/" -> shows the HTML web page
#      "/suggest?q=..." -> asks Gemini and returns predictions
#
# 4. FRONTEND (HTML + JAVASCRIPT):
#    The webpage has a text box and a "Predict" button.
#    When you click the button, JavaScript sends your text
#    to the "/suggest" URL, gets the predictions back from
#    Gemini, and shows them on the page.
#
# 5. .ENV FILE:
#    Your API key is stored in a .env file (not in the code).
#    The python-dotenv library loads it automatically.
#    This keeps your key safe and private.
#
# That's it! Type words -> press button -> Gemini predicts -> done.
# ============================================================
