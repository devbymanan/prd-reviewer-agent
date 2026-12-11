"""List the Gemini models your API key can use.  Run:  python check_models.py"""

import tomllib

from google import genai

with open(".streamlit/secrets.toml", "rb") as f:
    key = tomllib.load(f)["GEMINI_API_KEY"]

client = genai.Client(api_key=key)
for model in client.models.list():
    if "generateContent" in (model.supported_actions or []):
        print(model.name)
