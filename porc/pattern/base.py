from pathlib import Path

from pydantic import BaseModel


class Result(BaseModel):
    content_text: str
    time: float
    input_tokens: int | None = None
    output_tokens: int | None = None
    price: float | None = None  # USD


class BasePattern:
    name: str

    def process(self, target_file: Path) -> Result:
        raise NotImplementedError("Subclasses should implement this method.")
