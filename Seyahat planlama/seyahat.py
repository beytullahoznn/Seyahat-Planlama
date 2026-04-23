from __future__ import annotations

from datetime import date, datetime

from base_entity import BaseEntity
from konaklama import Konaklama
from plan import Plan


class Seyahat(BaseEntity):
    """Seyahat ana modeli. Konaklama ve Plan nesneleri composition ile tutulur."""

    def __init__(
        self,
        seyahat_id: int,
        gidis_yeri: str,
        tarih: str,
        konaklama: Konaklama,
        plan: Plan,
        ulasim_tipi: str = "",
        ulasim_maliyeti: float = 0,
        hatirlatma_gunleri: list[int] | None = None,
        gorsel_yolu: str = "",
    ) -> None:
        super().__init__(seyahat_id)
        self._gidis_yeri = gidis_yeri
        self._tarih = tarih
        self._konaklama = konaklama
        self._plan = plan
        self._ulasim_tipi = ulasim_tipi
        self._ulasim_maliyeti = float(ulasim_maliyeti)
        self._hatirlatma_gunleri = hatirlatma_gunleri or [7, 3, 1]
        self._gorsel_yolu = gorsel_yolu

    def seyahat_id_getir(self) -> int:
        return self.entity_id_getir()

    def gidis_yeri_getir(self) -> str:
        return self._gidis_yeri

    def gidis_yeri_ata(self, value: str) -> None:
        self._gidis_yeri = value

    def tarih_getir(self) -> str:
        return self._tarih

    def tarih_ata(self, value: str) -> None:
        self._tarih = value

    def tarih_objesi(self) -> date:
        return datetime.strptime(self._tarih, "%Y-%m-%d").date()

    def konaklama_getir(self) -> Konaklama:
        return self._konaklama

    def konaklama_ata(self, value: Konaklama) -> None:
        self._konaklama = value

    def plan_getir(self) -> Plan:
        return self._plan

    def plan_ata(self, value: Plan) -> None:
        self._plan = value

    def ulasim_tipi_getir(self) -> str:
        return self._ulasim_tipi

    def ulasim_tipi_ata(self, value: str) -> None:
        self._ulasim_tipi = value

    def ulasim_maliyeti_getir(self) -> float:
        return self._ulasim_maliyeti

    def ulasim_maliyeti_ata(self, value: float) -> None:
        self._ulasim_maliyeti = float(value)

    def hatirlatma_gunleri_getir(self) -> list[int]:
        return self._hatirlatma_gunleri

    def hatirlatma_gunleri_ata(self, values: list[int]) -> None:
        self._hatirlatma_gunleri = sorted(set(values), reverse=True)

    def gorsel_yolu_getir(self) -> str:
        return self._gorsel_yolu

    def gorsel_yolu_ata(self, value: str) -> None:
        self._gorsel_yolu = value

    def kalan_gun(self, today: date | None = None) -> int:
        bugun = today or date.today()
        return (self.tarih_objesi() - bugun).days

    def durum_getir(self) -> str:
        kalan = self.kalan_gun()
        if kalan < 0:
            return "Gecmis"
        if kalan == 0:
            return "Bugun"
        return "Yaklasan"

    def toplam_butce(self) -> float:
        return round(self._konaklama.fiyat_getir() + self._ulasim_maliyeti, 2)

    def hatirlatma_uygun_mu(self, today: date | None = None) -> bool:
        kalan = self.kalan_gun(today)
        return kalan >= 0 and (kalan == 0 or kalan in self._hatirlatma_gunleri)

    def seyahat_guncelle(
        self,
        gidis_yeri: str,
        tarih: str,
        konaklama: Konaklama,
        plan: Plan,
        ulasim_tipi: str,
        ulasim_maliyeti: float,
        hatirlatma_gunleri: list[int],
        gorsel_yolu: str,
    ) -> None:
        self.gidis_yeri_ata(gidis_yeri)
        self.tarih_ata(tarih)
        self.konaklama_ata(konaklama)
        self.plan_ata(plan)
        self.ulasim_tipi_ata(ulasim_tipi)
        self.ulasim_maliyeti_ata(ulasim_maliyeti)
        self.hatirlatma_gunleri_ata(hatirlatma_gunleri)
        self.gorsel_yolu_ata(gorsel_yolu)

    def gosterim_metni(self) -> str:
        return f"{self._gidis_yeri} | {self._tarih}"

    def to_dict(self) -> dict:
        return {
            "seyahat_id": self.seyahat_id_getir(),
            "gidis_yeri": self._gidis_yeri,
            "tarih": self._tarih,
            "konaklama": self._konaklama.to_dict(),
            "plan": self._plan.to_dict(),
            "ulasim_tipi": self._ulasim_tipi,
            "ulasim_maliyeti": self._ulasim_maliyeti,
            "hatirlatma_gunleri": self._hatirlatma_gunleri,
            "gorsel_yolu": self._gorsel_yolu,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Seyahat":
        return cls(
            seyahat_id=data.get("seyahat_id", 0),
            gidis_yeri=data.get("gidis_yeri", ""),
            tarih=data.get("tarih", ""),
            konaklama=Konaklama.from_dict(data.get("konaklama", {})),
            plan=Plan.from_dict(data.get("plan", {})),
            ulasim_tipi=data.get("ulasim_tipi", ""),
            ulasim_maliyeti=data.get("ulasim_maliyeti", 0),
            hatirlatma_gunleri=data.get("hatirlatma_gunleri", [7, 3, 1]),
            gorsel_yolu=data.get("gorsel_yolu", ""),
        )
