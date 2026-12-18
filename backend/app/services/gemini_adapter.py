
from google import genai
from config import Config


class GeminiAdapter:

    def __init__(self):
        if not Config.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is missing from environment variables")

        self.client = genai.Client(
            api_key=Config.GEMINI_API_KEY
        )

        self.model_name = "gemini-3.8-flash"

    def generate_response(self, question):
        if not question:
            raise ValueError("Question cannot be empty")

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=question
        )

        return {
            "model": self.model_name,
            "response": response.text
        }
