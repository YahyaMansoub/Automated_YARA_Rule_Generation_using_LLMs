from typing import Optional
import requests
from .config import GROQ_API_KEY, GROQ_MODEL


class GroqClient:
    """Client for Groq API."""

    def __init__(self, api_key: Optional[str] = None, model: str = GROQ_MODEL):
        self.api_key = api_key or GROQ_API_KEY
        self.model = model
        
        if not self.api_key:
            raise ValueError(
                "GROQ_API_KEY not found. Set it in .env file or pass as parameter."
            )
        
        self.base_url = "https://api.groq.com/openai/v1"

    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        top_p: float = 0.9,
    ) -> str:
        """Generate text completion using Groq.
        
        Raises:
            RuntimeError if API fails or returns unexpected format.
            Note: Does NOT catch cases where API returns empty/None content.
        """
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "top_p": top_p,
        }

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                headers=headers,
                timeout=60,
            )
            response.raise_for_status()
            
            result = response.json()
            if "choices" not in result or len(result["choices"]) == 0:
                raise RuntimeError(f"No choices in Groq response: {result}")
            
            content = result["choices"][0]["message"].get("content")
            if content is None:
                raise RuntimeError(f"Groq returned null content: {result}")
            
            return content

        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Groq API request failed: {e}")
        except Exception as e:
            raise RuntimeError(f"Failed to parse Groq response: {e}")


def get_groq_client(
    api_key: Optional[str] = None, model: str = GROQ_MODEL
) -> GroqClient:
    """Get a Groq client instance."""
    return GroqClient(api_key=api_key, model=model)
