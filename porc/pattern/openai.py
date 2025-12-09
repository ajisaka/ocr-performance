import base64
import json
import mimetypes
import time
from pathlib import Path

from openai import OpenAI
from openai.types.chat import ChatCompletion

from porc.pattern.base import BasePattern, Result


class Pattern(BasePattern):
    def __init__(
        self,
        model: str = "gpt-4o-mini",
        input_usd: float = 0.00015,
        output_usd: float = 0.00060,
    ) -> None:
        self.name: str = f"openai-{model}"

        self.model: str = model
        self.client: OpenAI = OpenAI()
        self.input_usd: float = input_usd
        self.output_usd: float = output_usd

    def process(self, target_file: Path) -> Result:
        data_url: str = _data_url(target_file)

        before = time.perf_counter()

        completion: ChatCompletion = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "Extract the Japanese text from this image. "
                                "Return a JSON object with a single key content_text containing the OCR result."
                            ),
                        },
                        {"type": "image_url", "image_url": {"url": data_url}},
                    ],
                }
            ],
            tools=[
                {
                    "type": "function",
                    "function": {
                        "name": "store_content",
                        "description": "Return OCR text for the provided image.",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "content_text": {
                                    "type": "string",
                                    "description": "Extracted Japanese text from the image.",
                                }
                            },
                            "required": ["content_text"],
                        },
                    },
                }
            ],
            tool_choice={"type": "function", "function": {"name": "store_content"}},
        )

        process_time = time.perf_counter() - before

        arguments: str = completion.choices[0].message.tool_calls[0].function.arguments
        payload = json.loads(arguments)
        content_text: str = payload["content_text"]

        prompt_tokens: int = completion.usage.prompt_tokens
        completion_tokens: int = completion.usage.completion_tokens
        price: float = (
            prompt_tokens * self.input_usd + completion_tokens * self.output_usd
        ) / 1_000_000

        return Result(
            content_text=content_text.strip(),
            time=process_time,
            input_tokens=prompt_tokens,
            output_tokens=completion_tokens,
            price=price,
        )


def _data_url(target_file: Path) -> str:
    mime: str = mimetypes.guess_type(target_file)[0] or "image/png"
    encoded: str = base64.b64encode(target_file.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"
