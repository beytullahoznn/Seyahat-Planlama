from __future__ import annotations

import json
from pathlib import Path

from seyahat import Seyahat


class SeyahatRepository:
    """Seyahat verilerini JSON dosyasinda saklar."""

    def __init__(self, file_path: Path) -> None:
        self._file_path = file_path
        self._file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self._file_path.exists():
            self._file_path.write_text("[]", encoding="utf-8")

    def tumunu_getir(self) -> list[Seyahat]:
        with self._file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        return [Seyahat.from_dict(item) for item in data]

    def tumunu_kaydet(self, seyahatler: list[Seyahat]) -> None:
        with self._file_path.open("w", encoding="utf-8") as file:
            json.dump(
                [item.to_dict() for item in seyahatler],
                file,
                ensure_ascii=False,
                indent=4,
            )
