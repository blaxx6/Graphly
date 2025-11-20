Text-to-Graph Generator

This project is a Streamlit web application that generates data visualizations from natural language prompts using a novel hybrid AI architecture.

Project Structure

app.py: The main Streamlit web application.

nlu_core.py: Handles converting natural language to a structured JSON object.

generation_engine.py: The "Hybrid Engine" (Novelty). Generates Python code from JSON using safe templates.

baseline_generator.py: The "Baseline Engine". Asks an LLM to generate raw Python code directly for comparison.

validator.py: A safety checker that uses AST to validate generated code before execution.

test_evaluation.py: A script to automatically run the evaluation and produce a comparison table for the report.

requirements.txt: Required Python libraries.

How to Run

Set up Environment:

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt


Set API Key:
You must provide your Google Gemini API Key. You can do this in two ways:

(Recommended) Set an Environment Variable:

# On macOS/Linux
export GEMINI_API_KEY='YOUR_API_KEY_HERE'

# On Windows (PowerShell)
$env:GEMINI_API_KEY='YOUR_API_KEY_HERE'


(Or) Paste it into the App: The app has a password field where you can paste the key.

Run the Streamlit App:

streamlit run app.py


Run the Evaluation (for your report):
Make sure your API key is set as an environment variable, then run:

python test_evaluation.py


This will print a markdown table with the comparison results.