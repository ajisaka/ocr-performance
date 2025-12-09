import time
from pathlib import Path

import pytesseract
from PIL import Image

from porc.pattern.base import BasePattern, Result


class Pattern(BasePattern):
    name: str = "tesseract"

    def __init__(self, lang: str = "jpn+jpn_vert") -> None:
        self.lang: str = lang

    def process(self, target_file: Path) -> Result:
        with Image.open(target_file) as image:
            before = time.perf_counter()
            text: str = pytesseract.image_to_string(image, lang=self.lang)
            process_time = time.perf_counter() - before

        content_text: str = text.strip().replace(" ", "")

        return Result(content_text=content_text, time=process_time)
