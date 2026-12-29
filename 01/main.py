import os
from dotenv import load_dotenv

if __name__ == "__main__":
    from Incident_analyzer import AnalyzerCLI
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("GEMINI_API_KEY is not set.")
    app = AnalyzerCLI(api_key=api_key)
    app.start()