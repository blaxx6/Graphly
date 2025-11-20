import os
import re
from typing import Optional, Any
import google.generativeai as genai

# --- Helpers ---
def _extract_text_from_response(response: Any) -> str:
    """Robustly extract text from different generative client response shapes."""
    try:
        # Check for safety/other blocks first
        if not response.candidates:
            if response.prompt_feedback and response.prompt_feedback.block_reason:
                return f"Error: Model call blocked. Reason: {response.prompt_feedback.block_reason}"
            return f"Error: No candidates found in response. {response}"

        candidate = response.candidates[0]
        
        # The finish_reason is an enum (IntEnum).
        # 1 = STOP
        # 2 = MAX_TOKENS
        # 3 = SAFETY
        finish_reason = candidate.finish_reason

        # Check for non-text finish_reasons
        if finish_reason != 1:  # 1 is 'STOP'
            if finish_reason == 2:  # 2 is 'MAX_TOKENS'
                return f"Error: Model stopped generating due to MAX_TOKENS (FinishReason 2). The response is incomplete."
            if finish_reason == 3:  # 3 is 'SAFETY'
                return f"Error: Model call blocked for SAFETY (FinishReason 3). Reason: {candidate.safety_ratings}"
            return f"Error: Model generation stopped for an unusual reason: {finish_reason}"
        
        # Now check for content parts
        if not candidate.content.parts:
            return f"Error: Model returned empty parts despite a 'STOP' (FinishReason 1) finish reason. {response}"
        
        # Happy path
        return candidate.content.parts[0].text
    
    except Exception as e:
        return f"Error: Failed to extract text: {e}. Full response: {str(response)}"

def _strip_code_fences(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```(?:python)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()

def _call_genai(model: str, prompt: str, temperature: float = 0.0) -> Any:
    try:
        model_instance = genai.GenerativeModel(model)
        response = model_instance.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=4096  # <-- FIX: Increased from 1024 to 4096
            )
        )
        return response
    except Exception as e:
        raise RuntimeError(f"Failed to call Generative AI: {e}")

# --- Main Baseline Function ---
def generate_code_baseline(
    user_prompt: str, 
    df_sample: str, 
    data_path: str, 
    output_path: str, 
    api_key: Optional[str]
) -> str:
    """Baseline: Direct code generation using Google Gemini."""
    
    if api_key:
        genai.configure(api_key=api_key)
    else:
        env_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not env_key:
            raise RuntimeError("No API key provided and GEMINI_API_KEY/GOOGLE_API_KEY not set.")
        genai.configure(api_key=env_key)

    # --- UPDATED: Prompt includes new chart types ---
    prompt = f"""
You are a Python data visualization code generator.
Your task is to write complete, runnable Python code using pandas, matplotlib, and seaborn.
Chart types available: bar, line, scatter, pie, histogram, boxplot, heatmap.

Here is the user's request:
"{user_prompt}"

Here is a sample of the data:
{df_sample}

Rules:
1.  Load the data from the file path '{data_path}'. (e.g., df = pd.read_csv('{data_path}'))
2.  Create the plot based on the user's request.
3.  For 'pie' charts, use groupby() and sum() on the numerical column.
4.  For 'heatmap', calculate the correlation matrix first: corr = df.select_dtypes(include='number').corr()
5.  Save the final plot to the file path '{output_path}'. (e.g., plt.savefig('{output_path}'))
6.  Return ONLY the complete Python code. Do not add any explanations, markdown, or commentary.
"""

    response = _call_genai(
        model="gemini-2.5-pro", # Use current model
        prompt=prompt,
        temperature=0.0
    )

    code = _extract_text_from_response(response)
    
    # Check if the robust extractor returned an error
    if code.startswith("Error:"):
        raise ValueError(f"Failed to get valid model response: {code}")
        
    code = _strip_code_fences(code)
    
    return code