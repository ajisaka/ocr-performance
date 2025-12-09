import hashlib
from pathlib import Path

from pydantic import BaseModel

from porc.pattern.base import BasePattern, Result


class Source(BaseModel):
    path: Path
    md5: str

    @staticmethod
    def from_path(path: Path) -> "Source":
        md5 = compute_file_hash(path)
        return Source(path=path, md5=md5)


class Processed(BaseModel):
    result: Result
    source: Source


def process(source: Source, results: Path, pattern: BasePattern) -> Processed:
    print(f"Processing with pattern: {pattern.name}")

    result_dir = results / pattern.name / source.md5
    cached_file = result_dir / "processed.json"

    if cached_file.exists():
        print("  Using cached result.")
        with cached_file.open("r", encoding="utf-8") as f:
            return Processed.model_validate_json(f.read())

    result = pattern.process(source.path)

    processed = Processed(result=result, source=source)

    cached_file.parent.mkdir(parents=True, exist_ok=True)
    with cached_file.open("w", encoding="utf-8") as f:
        f.write(processed.model_dump_json())

    return processed


def compute_file_hash(file_path: Path) -> str:
    hash_md5 = hashlib.md5()
    with file_path.open("rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()
