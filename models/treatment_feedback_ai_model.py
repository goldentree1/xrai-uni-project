import requests
import os
from dotenv import load_dotenv

load_dotenv()

GM_API_KEY = os.getenv("GEMINI_API_KEY")

GM_API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GM_API_KEY}"

headers = {"Content-Type": "application/json"}

def generate_treatment_feedback(description: str) -> str:
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": f"Patient X-ray description: {description}\nProvide comprehensive treatment suggestions (if you pose a question in the feedback answer it as well), make sure to include these 5 sections: I. Assessment & Confirmation, II. Treatment Options, III. Recommendations and Next Steps, IV. Specifics to Discuss with the Orthopedic Surgeon, V. Conclusion (make sure to double check the output for correctness and completeness)"}
                ]
            }
        ]
    }
    try:
        response = requests.post(GM_API_URL, headers=headers, json=payload, timeout=30)
        if response.status_code == 200:
            result = response.json()
            return result["candidates"][0]["content"]["parts"][0]["text"]
        elif response.status_code == 503:
            return "Model is loading, please try again in a few seconds."
        else:
            return f"Error {response.status_code}: {response.text}"
    except requests.exceptions.RequestException as e:
        return f"Request error: {str(e)}"
