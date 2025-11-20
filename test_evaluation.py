"""
Functional Evaluation Script for Text-to-Graph Generator
Compares Hybrid System vs Baseline System and prints a results table.
"""
import os
import json
import pandas as pd
from io import StringIO
import nlu_core
import generation_engine
import baseline_generator
import validator

# --- API Key (SET THIS ENVIRONMENT VARIABLE) ---
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    print("WARNING: GEMINI_API_KEY not set. Evaluation will fail.")
    print("Please set it in your terminal: export GEMINI_API_KEY='your_key_here'")

# --- Dummy Data for Testing ---
DUMMY_CSV_DATA = """region,sales,year,product,units_sold
North,100,2023,A,5
South,150,2023,B,8
East,80,2023,A,3
West,200,2023,C,10
North,120,2024,A,6
South,180,2024,B,9
East,110,2024,A,4
West,230,2024,C,12
"""
DUMMY_DF = pd.read_csv(StringIO(DUMMY_CSV_DATA))
DUMMY_COLUMNS = DUMMY_DF.columns.tolist()
DUMMY_DATA_PATH = "eval_temp_data.csv"
DUMMY_OUTPUT_PATH = "eval_temp_chart.png"

# --- UPDATED: Test Prompts ---
test_prompts = [
    "Show bar chart of sales by region",
    "Create line plot of sales over year",
    "Make a scatter plot comparing sales and units_sold",
    "Display pie chart of total sales by product",
    "histogram of sales",
    "a boxplot of sales by region",
    "a correlation heatmap",
    "plot sales and region", # Ambiguous
    "show me a graph" # Very ambiguous
]

def run_hybrid_system(prompt: str) -> (bool, str):
    """Runs the full Hybrid pipeline."""
    try:
        chart_details = nlu_core.get_json_from_prompt(prompt, DUMMY_COLUMNS, API_KEY)
        hybrid_code = generation_engine.generate_code_from_json(chart_details, DUMMY_DATA_PATH, DUMMY_OUTPUT_PATH)
        is_safe, violations = validator.validate_code(hybrid_code)
        if not is_safe:
            return False, f"Validation Failed: {violations}"
        
        exec_globals = {"pd": pd, "plt": __import__("matplotlib.pyplot"), "sns": __import__("seaborn"), "df": DUMMY_DF}
        
        exec(hybrid_code, exec_globals)
        return True, "Success"
    except Exception as e:
        return False, f"Error: {str(e)}"

def run_baseline_system(prompt: str) -> (bool, str):
    """Runs the full Baseline pipeline."""
    try:
        df_sample = DUMMY_DF.head().to_string()
        baseline_code = baseline_generator.generate_code_baseline(
            prompt, df_sample, DUMMY_DATA_PATH, DUMMY_OUTPUT_PATH, API_KEY
        )
        is_safe, violations = validator.validate_code(baseline_code)
        if not is_safe:
            return False, f"Validation Failed: {violations}"
        
        exec_globals = {"pd": pd, "plt": __import__("matplotlib.pyplot"), "sns": __import__("seaborn"), "df": DUMMY_DF}
        baseline_code = baseline_code.replace(f"df = pd.read_csv('{DUMMY_DATA_PATH}')", "pass # df already in scope")
        
        exec(baseline_code, exec_globals)
        return True, "Success"
    except Exception as e:
        return False, f"Error: {str(e)}"

def run_evaluation():
    """
    Runs the full evaluation and prints a markdown table for your report.
    """
    if not API_KEY:
        print("Aborting evaluation. API key is not set.")
        return

    DUMMY_DF.to_csv(DUMMY_DATA_PATH, index=False)
    
    results = []
    print("Running evaluation...")
    print(f"Test Columns: {DUMMY_COLUMNS}\n")

    for i, prompt in enumerate(test_prompts):
        print(f"Running Prompt {i+1}/{len(test_prompts)}: '{prompt}'")
        
        hybrid_success, hybrid_notes = run_hybrid_system(prompt)
        baseline_success, baseline_notes = run_baseline_system(prompt)
        
        results.append({
            "Prompt": prompt,
            "Hybrid Success": "✅ Yes" if hybrid_success else "❌ No",
            "Baseline Success": "✅ Yes" if baseline_success else "❌ No",
            "Hybrid Notes": hybrid_notes.replace("\n", " "),
            "Baseline Notes": baseline_notes.replace("\n", " "),
        })

    # Clean up temp files
    if os.path.exists(DUMMY_DATA_PATH): os.remove(DUMMY_DATA_PATH)
    if os.path.exists(DUMMY_OUTPUT_PATH): os.remove(DUMMY_OUTPUT_PATH)

    # Print results as markdown table
    print("\n--- Evaluation Results ---")
    print("\n| Prompt | Hybrid Success | Baseline Success | Hybrid Notes | Baseline Notes |")
    print("|---|---|---|---|---|")
    for res in results:
        print(f"| {res['Prompt']} | {res['Hybrid Success']} | {res['Baseline Success']} | {res['Hybrid Notes']} | {res['Baseline Notes']} |")

if __name__ == "__main__":
    run_evaluation()