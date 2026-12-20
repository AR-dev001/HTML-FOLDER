import config
from openai import OpenAI
GROQ_URL = "https://api.groq.com/openai/v1"
MODELS = getattr(config, "GROQ_MODELS", [
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "minimaxai/minimax-m2.7"
])
def generate_response(prompt: str, temperature: float = 0.3, max_tokens: int = 512) -> str:
    key = getattr(config, "GROQ_API_KEY", None)
    if not key:
        return "Error: GROQ_API_KEY is not configured in .env or Streamlit secrets."
    c = OpenAI(api_key=key, base_url=GROQ_URL)
    last_err = None
    for model in MODELS:
        try:
            r = c.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            content = r.choices[0].message.content if r.choices else None
            if content and content.strip():
                return content
            last_err = f"{model} returned an empty response"
        except Exception as e:
            last_err = e
    return f"Error: Groq request failed: {last_err or 'no models configured'}"

