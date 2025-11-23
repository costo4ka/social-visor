import os
from openai import OpenAI
from .base_model import Model
from dotenv import load_dotenv

load_dotenv()


class DeapSeek(Model):
    def __init__(self, config=None):
        super().__init__(config)

        api_key = os.getenv("DEEPSEEK_API_KEY", "")
        if not api_key:
            raise ValueError("DeepSeek: требуется api_key")

        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com"
        )
        self.model_name = "DeepSeek-V3.2-Exp"

    def predict(self, system, user):
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ]
        )
        return response.choices[0].message["content"]
