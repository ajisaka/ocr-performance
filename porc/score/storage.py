from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import duckdb

if TYPE_CHECKING:
    from . import Result


CREATE_SCORES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS scores (
    model TEXT,
    noise TEXT,
    source TEXT,
    time FLOAT,
    cer FLOAT,
    accuracy FLOAT,
    similarity FLOAT,
    reference TEXT,
    hypothesis TEXT,
    price float
)
"""

DELETE_SCORE_SQL = "DELETE FROM scores WHERE model = ? AND noise = ? AND source = ?"

INSERT_SCORE_SQL = """
INSERT INTO scores (model, noise, source, time, cer, accuracy, similarity, reference, hypothesis, price)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""


class ScoreStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.connection = duckdb.connect(str(self.db_path))
        self.connection.execute(CREATE_SCORES_TABLE_SQL)

    def persist(self, result: Result) -> None:
        self.connection.execute(
            DELETE_SCORE_SQL,
            [result.model, result.noise, str(result.source)],
        )
        self.connection.execute(
            INSERT_SCORE_SQL,
            [
                result.model,
                result.noise,
                str(result.source),
                result.time,
                result.scores.cer,
                result.scores.accuracy,
                result.scores.similarity,
                result.reference,
                result.hypothesis,
                result.price,
            ],
        )

    def close(self) -> None:
        self.connection.close()

    def __enter__(self) -> "ScoreStore":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()
