"""
The backend.NLPmodels package provides an interface for working with NLP models.

The NLPmodels module contains:

- OpenRouter class:
    A wrapper for the OpenRouter API, allowing chat-based predictions.
    Uses the OpenAI client with OpenRouter's base URL.

- Model class:
    An abstract base class for implementing any models with a predict method.

Example usage:

    from backend.NLPmodels import OpenRouter

    model = OpenRouter(config={"model_name": "openai/gpt-3.5-turbo"})
    response = model.predict(
        system="You are an assistant helping the user.",
        user="Hi, how are you?"
    )
"""
from backend.NLPmodels.open_router import OpenRouter


__all__ = [
    OpenRouter
]
