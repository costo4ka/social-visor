import os
from openai import OpenAI
from backend.NLPmodels.base_model import Model
from dotenv import load_dotenv

load_dotenv()


class OpenRouter(Model):
    def __init__(self, config=None):
        super().__init__(config)

        api_key = os.getenv("OPEN_ROUTER_KEY")
        if not api_key:
            raise ValueError("OpenRouterModel: требуется OPENROUTER_API_KEY в .env или переменных окружения")

        self.client = OpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1"
        )

        self.model_name = self.config.get("model_name", "openai/gpt-3.5-turbo")

    def predict(self, system: str, user: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            print("Ошибка при вызове OpenRouter API:", e)
            return None
