import porc.pattern.azure
import porc.pattern.google
import porc.pattern.openai
import porc.pattern.tesseract
import porc.pattern.yomitoku
from porc.pattern.base import BasePattern

all_patterns: list[BasePattern] = [
    porc.pattern.tesseract.Pattern(),
    porc.pattern.yomitoku.Pattern(),
    porc.pattern.yomitoku.Pattern(device="cpu"),
    porc.pattern.azure.Pattern(),
    porc.pattern.google.Pattern(),
    # OpenAI https://platform.openai.com/docs/models
    porc.pattern.openai.Pattern(
        model="gpt-4o-mini-2024-07-18", input_usd=0.15, output_usd=0.6
    ),
    porc.pattern.openai.Pattern(
        model="gpt-5.1-2025-11-13", input_usd=1.25, output_usd=10,
    ),
    porc.pattern.openai.Pattern(
        model="gpt-5-mini-2025-08-07", input_usd=0.25, output_usd=2.0
    ),
    porc.pattern.openai.Pattern(
        model="gpt-5-nano-2025-08-07", input_usd=0.05, output_usd=0.4,
    ),
    # porc.pattern.openai.Pattern(
    #     model="gpt-image-1", input_usd=5.0, output_usd=40.0
    # ),
    # porc.pattern.openai.Pattern(
    #     model="gpt-image-1-mini", input_usd=2.0, output_usd=8.0
    # ),
    # porc.pattern.openai.Pattern(
    #     model="gpt-5-pro-2025-10-06", input_usd=15.0, output_usd=120
    # ),
]
