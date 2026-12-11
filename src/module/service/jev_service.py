import os
import httpx


class JevService:
    def __init__(self):
        self.url = os.getenv("JEV_API_URL")
        self.model = os.getenv("JEV_MODEL")
        if not self.url or not self.model:
            raise ValueError("JEV_API_URL or JEV_MODEL is missing")

    async def classify(self, message: str, history: list) -> dict:
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY is not configured")
        payload = {
            "model": self.model,
            "state": {"message": message, "history": history},
            "questions": {
                "intent": {
                    "type": "choice",
                    "instructions": (
                        "Classify the user's request into exactly one "
                        "category. Use the conversation history to "
                        "understand follow-up messages and references."
                        "Requests to submit an existing order for "
                        "confirmation or approval must always be classified as 'order'."
                    ),
                    "criteria": {
                        "menu": (
                            "The user asks about the menu, pizza "
                            "ingredients, prices, availability or "
                            "recommendations."
                        ),
                        "order": (
                            "The user wants to create or modify an order, add pizzas, "
                            "change quantities, or submit an existing order for confirmation "
                            "or approval. This includes messages such as 'submit for confirmation', "
                            "'submit order', 'request for approval', 'confirm my order' or "
                            "similar expressions referring to the current order."
                        ),
                        "sum": (
                            "The user wants to calculate the sum "
                            "of two or more numbers."
                        ),
                        "other": (
                            "The request is unrelated to the restaurant "
                            "menu or ordering pizzas."
                        ),
                    },
                }
            },
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.url,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        result = data["answers"]["intent"]

        print("\n--- JEV CLASSIFICATION ---")
        print(f"Selected category: {result['choice']}")
        print(f"Confidence: {result['confidence']:.2%}")
        print("Probabilities:")
        for category, probability in result["probabilities"].items():
            print(f"  {category}: {probability:.2%}")

        return result
