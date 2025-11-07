# backend/check_models.py (Diagnostic Tool)
import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load the environment variables from .env file
load_dotenv()

print("--- Checking Available Gemini Models ---")

try:
    # Configure the API key
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY not found in .env file.")
        exit()
        
    genai.configure(api_key=api_key)

    print("Successfully configured API key.")
    print("Fetching list of available models...\n")

    # List all models and find the ones that support 'generateContent'
    found_models = False
    for m in genai.list_models():
      if 'generateContent' in m.supported_generation_methods:
        print(f"-> Found usable model: {m.name}")
        found_models = True

    if not found_models:
        print("\nERROR: No models supporting 'generateContent' were found for your API key.")
        print("This might be an issue with the API key permissions or the service region.")
    else:
        print("\n--- Test Complete ---")
        print("Please copy one of the model names listed above (e.g., 'models/gemini-pro') and provide it back.")

except Exception as e:
    print(f"\nAn unexpected error occurred: {e}")
    print("Please ensure your GEMINI_API_KEY is correct and you have an active internet connection.")