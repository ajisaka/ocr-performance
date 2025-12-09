import difflib
import re
from io import StringIO
from pathlib import Path
from typing import Iterator

from Levenshtein import distance as levenshtein_distance
from pydantic import BaseModel

from porc.processor import Processed


class Scores(BaseModel):
    cer: float
    accuracy: float
    similarity: float


class Result(BaseModel):
    model: str
    noise: str
    source: Path
    scores: Scores
    time: float
    reference: str
    hypothesis: str
    price: float | None

    def __str__(self) -> str:
        buffer = StringIO()
        print("----------------------------------------", file=buffer)
        print(f"Model: {self.model}", file=buffer)
        print(f"Noise: {self.noise}", file=buffer)
        print(f"Path: {self.source}", file=buffer)
        print(f"Score: {self.scores.cer}", file=buffer)
        return buffer.getvalue()


def calculate_cer(reference: str, hypothesis: str) -> float:
    """CER = (挿入 + 削除 + 置換) / 元の文字数"""
    distance = levenshtein_distance(reference, hypothesis)
    return distance / len(reference) if len(reference) > 0 else 0.0


def calculate_accuracy(reference: str, hypothesis: str) -> float:
    return 1.0 - calculate_cer(reference, hypothesis)


def calculate_similarity(reference: str, hypothesis: str) -> float:
    return difflib.SequenceMatcher(None, reference, hypothesis).ratio()


def calculate_scores(reference: str, hypothesis: str) -> Scores:
    cer = calculate_cer(reference, hypothesis)
    accuracy = calculate_accuracy(reference, hypothesis)
    similarity = calculate_similarity(reference, hypothesis)
    return Scores(cer=cer, accuracy=accuracy, similarity=similarity)


def cleanup(s: str) -> str:
    s = re.sub(r"""[\n\r\t\s]+""", "", s)
    return s


def score_all(root: Path) -> Iterator[Result]:
    from porc.score.storage import ScoreStore

    with ScoreStore(root / "scores.duckdb") as store:
        for it in root.glob("**/*.json"):
            model = it.parent.parent.stem

            processed = Processed.model_validate_json(it.read_text(encoding="utf-8"))
            source = Path(processed.source.path).with_suffix(".txt")

            reference = cleanup(source.read_text())
            hypothesis = cleanup(processed.result.content_text)

            scores = calculate_scores(reference, hypothesis)

            noise = Path(processed.source.path).parent.stem
            source_name = Path(processed.source.path).stem

            result = Result(
                noise=noise,
                model=model,
                scores=scores,
                source=source_name,
                time=processed.result.time,
                reference=reference,
                hypothesis=hypothesis,
                price=processed.result.price,
            )
            store.persist(result)
            yield result
