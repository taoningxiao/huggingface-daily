from openai import OpenAI
from loguru import logger
from time import sleep

GLOBAL_LLM = None


class LLM:
    def __init__(self, api_key: str, base_url: str, model: str):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

    def generate(self, messages: list[dict]) -> str:
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    messages=messages, temperature=0, model=self.model
                )
                return response.choices[0].message.content
            except Exception as e:
                logger.error(f"Attempt {attempt + 1} failed: {e}")
                if attempt == max_retries - 1:
                    raise
                sleep(3)


def set_global_llm(api_key: str, base_url: str, model: str):
    global GLOBAL_LLM
    GLOBAL_LLM = LLM(api_key=api_key, base_url=base_url, model=model)


def get_llm() -> LLM:
    if GLOBAL_LLM is None:
        raise RuntimeError("Global LLM not set. Call set_global_llm() first.")
    return GLOBAL_LLM
