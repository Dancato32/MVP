# list_models.py
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')

if api_key:
    genai.configure(api_key=api_key)
    
    # List all available models
    print("Available models:")
    for model in genai.list_models():
        print(f"  - {model.name}")
        print(f"    Supported methods: {model.supported_generation_methods}")
        print()
else:
    print("Please set GEMINI_API_KEY in your .env file")