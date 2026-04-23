from __future__ import annotations

from seyahat import Seyahat


class SeyahatManager:
    """Tum seyahat kurallarini tek yerde toplar."""

    def __init__(self, repository) -> None:
        self._repository = repository
        self._seyahatler = self._repository.tumunu_getir()

    def _persist(self) -> None:
        self._repository.tumunu_kaydet(self._seyahatler)

    def tum_seyahatler(self) -> list[Seyahat]:
        return sorted(self._seyahatler, key=lambda item: item.tarih_getir())

    def seyahat_getir(self, seyahat_id: int) -> Seyahat | None:
        return next((item for item in self._seyahatler if item.seyahat_id_getir() == seyahat_id), None)

    def yeni_id_uret(self) -> int:
        if not self._seyahatler:
            return 1
        return max(item.seyahat_id_getir() for item in self._seyahatler) + 1

    def seyahat_ekle(self, seyahat: Seyahat) -> None:
        self._seyahatler.append(seyahat)
        self._persist()

    def seyahat_sil(self, seyahat_id: int) -> bool:
        seyahat = self.seyahat_getir(seyahat_id)
        if not seyahat:
            return False
        self._seyahatler.remove(seyahat)
        self._persist()
        return True

    def seyahat_guncelle(self, seyahat_id: int, **kwargs) -> bool:
        seyahat = self.seyahat_getir(seyahat_id)
        if not seyahat:
            return False

        seyahat.seyahat_guncelle(**kwargs)
        self._persist()
        return True

    def ara(self, query: str) -> list[Seyahat]:
        temiz = query.strip().lower()
        if not temiz:
            return self.tum_seyahatler()

        results = []
        for seyahat in self._seyahatler:
            aktiviteler = " ".join(seyahat.plan_getir().aktiviteler_getir()).lower()
            rota = seyahat.plan_getir().rota_getir().lower()
            hotel = seyahat.konaklama_getir().otel_adi_getir().lower()
            if (
                temiz in seyahat.gidis_yeri_getir().lower()
                or temiz in hotel
                or temiz in rota
                or temiz in aktiviteler
            ):
                results.append(seyahat)
        return sorted(results, key=lambda item: item.tarih_getir())

    def duruma_gore_filtrele(self, durum: str) -> list[Seyahat]:
        if not durum or durum == "Tumu":
            return self.tum_seyahatler()
        return [item for item in self.tum_seyahatler() if item.durum_getir() == durum]

    def yaklasan_seyahatler(self, limit: int | None = None) -> list[Seyahat]:
        trips = [item for item in self.tum_seyahatler() if item.kalan_gun() >= 0]
        return trips[:limit] if limit else trips

    def gecmis_seyahatler(self) -> list[Seyahat]:
        return [item for item in self.tum_seyahatler() if item.kalan_gun() < 0]

    def toplam_butce(self) -> float:
        return round(sum(item.toplam_butce() for item in self._seyahatler), 2)
