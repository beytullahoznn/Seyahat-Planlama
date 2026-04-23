class Plan:
    """Rota ve aktiviteleri bir arada tutar."""

    def __init__(self, rota: str, aktiviteler: list[str] | None = None, notlar: str = "") -> None:
        self._rota = rota
        self._aktiviteler = aktiviteler or []
        self._notlar = notlar

    def rota_getir(self) -> str:
        return self._rota

    def rota_ata(self, value: str) -> None:
        self._rota = value

    def aktiviteler_getir(self) -> list[str]:
        return self._aktiviteler

    def aktiviteler_ata(self, value: list[str]) -> None:
        self._aktiviteler = value

    def notlar_getir(self) -> str:
        return self._notlar

    def notlar_ata(self, value: str) -> None:
        self._notlar = value

    def aktivite_ekle(self, aktivite: str) -> None:
        temiz = aktivite.strip()
        if temiz:
            self._aktiviteler.append(temiz)

    def to_dict(self) -> dict:
        return {
            "rota": self._rota,
            "aktiviteler": self._aktiviteler,
            "notlar": self._notlar,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Plan":
        return cls(
            rota=data.get("rota", ""),
            aktiviteler=data.get("aktiviteler", []),
            notlar=data.get("notlar", ""),
        )
