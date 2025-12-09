import difflib
import re
from io import StringIO
from pathlib import Path
from typing import Iterator

from pydantic import BaseModel

from porc.processor import Processed


def text_all(root: Path, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    for it in root.glob("**/*.json"):
        model = it.parent.parent.stem

        processed = Processed.model_validate_json(it.read_text(encoding="utf-8"))
        source = Path(processed.source.path).with_suffix(".txt")

        noise = Path(processed.source.path).parent.stem
        source_name = Path(processed.source.path).stem

        model_noise_file = output_dir / f"{model}__{noise}__{source_name}.txt"

        with model_noise_file.open("w", encoding="utf-8") as f:
            f.write(processed.result.content_text)
