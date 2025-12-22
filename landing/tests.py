# test_gemini_key.py
import google.generativeai as genai
import os

# Your API key from settings
API_KEY = 'AIzaSyBrLreOcYhNGtEMaNkSNfD2KhVH-i7Jql4'

print(f"Testing API Key: {API_KEY[:10]}...")
print(f"Key length: {len(API_KEY)}")

try:
    # Configure the API
    genai.configure(api_key=API_KEY)
    
    # List available models
    print("\nAvailable models:")
    for model in genai.list_models():
        print(f"- {model.name}")
    
    # Try to generate content
    print("\nTesting generation...")
    model = genai.GenerativeModel('gemini-pro')
    response = model.generate_content("Hello, say hi back in one word.")
    
    print(f"Success! Response: {response.text}")
    
except Exception as e:
    print(f"\nError: {type(e).__name__}")
    print(f"Message: {str(e)}")
    
    # Check for specific errors
    if "API_KEY_INVALID" in str(e):
        print("\n❌ API Key is invalid. Please regenerate it from Google AI Studio.")
    elif "not enabled" in str(e).lower():
        print("\n❌ Gemini API is not enabled. Go to:")
        print("https://console.cloud.google.com/apis/library/generativelanguage.googleapis.com")
        print("Enable the API for your project.")
    elif "quota" in str(e).lower():
        print("\n❌ Quota exceeded. Check your Google Cloud Console.")
    elif "permission" in str(e).lower():
        print("\n❌ Permission denied. Make sure billing is enabled.")