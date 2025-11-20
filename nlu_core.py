import os
import re
import json
from typing import List, Dict, Any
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
    """Remove surrounding ``` or ```json fences if present."""
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()

def _call_genai(model: str, prompt: str, temperature: float = 0.0) -> Any:
    """Call google.generativeai with a modern client."""
    try:
        model_instance = genai.GenerativeModel(model)
        response = model_instance.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=1024
            )
        )
        return response
    except Exception as e:
        raise RuntimeError(f"Failed to call Generative AI: {e}")

# --- Validation ---
def _validate_and_normalize(parsed: dict, df_columns: List[str]) -> dict:
    """Validate chart JSON and normalize fields based on chart type."""
    
    # --- UPDATED: Added new chart types ---
    allowed = {"bar", "line", "scatter", "pie", "histogram", "boxplot", "heatmap"}
    
    if "chart_type" not in parsed:
        raise ValueError("Missing 'chart_type' in generated JSON.")
    
    chart_type = parsed["chart_type"].strip().lower()
    if chart_type not in allowed:
        raise ValueError(f"Invalid chart_type '{chart_type}'. Allowed: {sorted(allowed)}")
    
    result = {"chart_type": chart_type}
    title = parsed.get("title", "").strip()
    result["title"] = title if title else f"{chart_type.title()} Chart"

    # --- UPDATED: Axis validation logic per chart type ---

    # Type 1: No axes needed
    if chart_type == "heatmap":
        result["x_axis"] = None
        result["y_axis"] = None
        return result

    # Type 2: X-axis only
    if chart_type == "histogram":
        if "x_axis" not in parsed or not parsed["x_axis"]:
            raise ValueError("Missing 'x_axis' for histogram.")
        x_axis = parsed["x_axis"].strip()
        if x_axis not in df_columns:
            raise ValueError(f"x_axis '{x_axis}' not in available columns: {df_columns}")
        result["x_axis"] = x_axis
        result["y_axis"] = None
        return result

    # Type 3: Both X and Y axes required
    if chart_type in ["bar", "line", "scatter", "pie", "boxplot"]:
        if "x_axis" not in parsed or not parsed["x_axis"]:
            raise ValueError(f"Missing 'x_axis' for {chart_type} chart.")
        x_axis = parsed["x_axis"].strip()
        if x_axis not in df_columns:
            raise ValueError(f"x_axis '{x_axis}' not in available columns: {df_columns}")
        result["x_axis"] = x_axis
        
        if "y_axis" not in parsed or not parsed["y_axis"]:
            raise ValueError(f"Missing 'y_axis' for {chart_type} chart.")
        y_axis = parsed["y_axis"].strip()
        if y_axis not in df_columns:
            raise ValueError(f"y_axis '{y_axis}' not in available columns: {df_columns}")
        result["y_axis"] = y_axis
        
        return result

    # Fallback in case a new type was added to `allowed` but not logic
    raise NotImplementedError(f"Validation logic for '{chart_type}' is not implemented.")

# --- Main Function ---
def get_json_from_prompt(user_prompt: str, df_columns: List[str], api_key: str = None) -> Dict[str, Any]:
    """
    Convert natural language prompt to structured JSON using Google Gemini.
    """
    if api_key:
        genai.configure(api_key=api_key)
    else:
        env_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not env_key:
            raise RuntimeError("No API key provided and GEMINI_API_KEY/GOOGLE_API_KEY not set.")
        genai.configure(api_key=env_key)

    # --- UPDATED: System prompt with new charts and rules ---
    system_prompt = (
        "You are a data visualization JSON generator.\n"
        f"Available columns: {df_columns}\n\n"
        "Return ONLY valid JSON with this exact structure:\n"
        "{\n"
        '  "chart_type": "bar|line|scatter|pie|histogram|boxplot|heatmap",\n'
        '  "x_axis": "column_name" | null,\n'
        '  "y_axis": "column_name" | null,\n'
        '  "title": "Chart Title"\n'
        "}\n\n"
        "Rules:\n"
        "- Use ONLY columns from the provided list.\n"
        "- **IMPORTANT**: If the user asks for a 'histogram' but provides TWO columns (one categorical, one numerical), they actually want a 'bar' chart. Set 'chart_type' to 'bar', use the categorical column for 'x_axis' and the numerical column for 'y_axis'.\n"
        "- **bar, line, scatter, pie, boxplot**: MUST have BOTH 'x_axis' and 'y_axis'.\n"
        "  - For 'pie', x_axis is the label (categorical) and y_axis is the value (numerical).\n"
        "  - For 'boxplot', x_axis is categorical and y_axis is numerical.\n"
        "- **histogram**: MUST have 'x_axis' (numerical), 'y_axis' MUST be null. This is for a single column's distribution.\n"
        "- **heatmap**: MUST have 'x_axis' as null AND 'y_axis' as null.\n"
        "- Return strictly JSON (no extra commentary or markdown fences).\n"
    )

    prompt = system_prompt + "\nUser: " + user_prompt

    response = _call_genai(
        model="gemini-2.5-flash",  # Use current model
        prompt=prompt,
        temperature=0.0
    )

    raw_text = _extract_text_from_response(response)
    
    # Check if the robust extractor returned an error
    if raw_text.startswith("Error:"):
        raise ValueError(f"Failed to get valid model response: {raw_text}")
    
    raw_text = _strip_code_fences(raw_text)

    # Find the first { and last } to extract the JSON object
    first_brace = raw_text.find("{")
    last_brace = raw_text.rfind("}")
    
    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        raw_text = raw_text[first_brace:last_brace + 1]
    else:
        raise ValueError(f"Could not find valid JSON in model response: {raw_text}")

    try:
        parsed = json.loads(raw_text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON from model output: {e}\nOutput was: {raw_text}")

    return _validate_and_normalize(parsed, df_columns)