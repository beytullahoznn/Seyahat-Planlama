class Konaklama:
    """Seyahatin konaklama detaylarini tutar."""

    def __init__(self, otel_adi: str, fiyat: float, gece_sayisi: int = 1) -> None:
        self._otel_adi = otel_adi
        self._fiyat = float(fiyat)
        self._gece_sayisi = int(gece_sayisi)

    def otel_adi_getir(self) -> str:
        return self._otel_adi

    def otel_adi_ata(self, value: str) -> None:
        self._otel_adi = value

    def fiyat_getir(self) -> float:
        return self._fiyat

    def fiyat_ata(self, value: float) -> None:
        self._fiyat = float(value)

    def gece_sayisi_getir(self) -> int:
        return self._gece_sayisi

    def gece_sayisi_ata(self, value: int) -> None:
        self._gece_sayisi = int(value)

    def to_dict(self) -> dict:
        return {
            "otel_adi": self._otel_adi,
            "fiyat": self._fiyat,
            "gece_sayisi": self._gece_sayisi,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Konaklama":
        return cls(
            otel_adi=data.get("otel_adi", ""),
            fiyat=data.get("fiyat", 0),
            gece_sayisi=data.get("gece_sayisi", 1),
        )
