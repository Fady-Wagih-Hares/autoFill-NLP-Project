# NLP Autofill System

A next-word prediction engine (bigram-style autofill system) that leverages Google's Gemini AI to suggest the most likely following words based on user input. Built using Python, Flask, and the Gemini API.

## Features

- **Next-Word Prediction:** Predicts the top 5 most likely next words.
- **Probability Scores:** Displays a confidence percentage for each suggested word.
- **Interactive Web Interface:** A simple, clean UI built with HTML, CSS, and JavaScript.
- **Gemini AI Backend:** Uses the `gemini-2.5-flash` model via the Google GenAI SDK.

## Prerequisites

Before running the project, ensure you have the following installed:
- Python 3.7+
- A Google Gemini API Key

## Setup and Installation

1. **Clone or Download the Project:**
   Ensure you have the project files in your local directory.

2. **Install Dependencies:**
   You will need to install the required Python packages. You can do this using `pip`:
   ```bash
   pip install flask python-dotenv google-genai
   ```

3. **Configure Environment Variables:**
   Create a `.env` file in the root directory of the project (if it doesn't already exist) and add your Gemini API key:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

4. **Add to `.gitignore` (Optional but recommended):**
   Ensure `.env` is listed in your `.gitignore` to prevent leaking your API key.

## Usage

1. **Run the Server:**
   Start the Flask web server by executing the main Python script:
   ```bash
   python autofill_nlp.py
   ```

2. **Access the Web App:**
   Open your web browser and navigate to:
   ```
   http://127.0.0.1:5000
   ```

3. **Get Predictions:**
   - Type a word or phrase into the text box (e.g., "natural language").
   - Click the **"🔮 Predict Next Word"** button.
   - The top 5 predictions along with their probabilities will be displayed below.

## How It Works

1. **Frontend:** The user interacts with a web page containing a text input and a prediction button. When clicked, JavaScript sends the current text to the backend API via an asynchronous `fetch` request.
2. **Backend (Flask):** The Flask server receives the text and passes it to the `get_suggestions_from_gemini` function.
3. **Gemini API:** A specific system prompt is sent to the `gemini-2.5-flash` model, instructing it to act as a bigram-style next-word prediction engine. It evaluates the input and returns a structured JSON array containing the top 5 predicted words and their probabilities.
4. **Display:** The backend parses the response and sends the JSON data back to the frontend, which dynamically updates the UI with the suggested words and loading states.

## Project Structure

- `autofill_nlp.py`: The main application file containing the Flask server, the Gemini API integration logic, and the embedded HTML/JS frontend.
- `.env`: Environment configuration file for securely storing the `GEMINI_API_KEY`.
- `.gitignore`: Specifies intentionally untracked files to ignore (like `.env` and `__pycache__`).
