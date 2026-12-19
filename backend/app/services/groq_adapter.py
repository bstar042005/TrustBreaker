
from groq import Groq
from config import Config


class GroqAdapter:

    def __init__(self):
        if not Config.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is missing from environment variables")

        if not Config.GROQ_MODEL:
            raise ValueError("GROQ_MODEL is missing from environment variables")

        self.client = Groq(
            api_key=Config.GROQ_API_KEY
        )

        self.model_name = Config.GROQ_MODEL

    def generate_response(self, question):
        if not question:
            raise ValueError("Question cannot be empty")

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "user", "content": question}
            ]
        )

        return {
            "model": self.model_name,
            "response": response.choices[0].message.content
        }
