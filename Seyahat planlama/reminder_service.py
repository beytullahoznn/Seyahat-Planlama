from __future__ import annotations

from datetime import date


class ReminderService:
    """Yaklasan tarihleri kontrol edip hatirlatma listeleri uretir."""

    def __init__(self, seyahat_manager) -> None:
        self._seyahat_manager = seyahat_manager

    def _etiket_uret(self, kalan_gun: int) -> str:
        if kalan_gun < 0:
            return "Gecmis"
        if kalan_gun == 0:
            return "Bugun yola cikiyorsun"
        if kalan_gun == 1:
            return "1 gun kaldi"
        return f"{kalan_gun} gun kaldi"

    def tum_hatirlatmalar(self, max_days: int = 30, today: date | None = None) -> list[dict]:
        bugun = today or date.today()
        items = []
        for seyahat in self._seyahat_manager.tum_seyahatler():
            kalan = seyahat.kalan_gun(bugun)
            if kalan < 0 or kalan > max_days:
                continue
            if seyahat.hatirlatma_uygun_mu(bugun):
                items.append(
                    {
                        "seyahat": seyahat,
                        "kalan_gun": kalan,
                        "etiket": self._etiket_uret(kalan),
                    }
                )
        return sorted(items, key=lambda item: item["kalan_gun"])

    def bugunku_hatirlatmalar(self) -> list[dict]:
        return [item for item in self.tum_hatirlatmalar(max_days=0) if item["kalan_gun"] == 0]

    def bugun_hatirlat(self) -> list[dict]:
        """Bugünkü hatırlatmaları döndür (aynı şey, takma ad)"""
        return self.bugunku_hatirlatmalar()

    def yaklasan_hatirlatmalar(self, limit: int = 5, max_days: int = 14) -> list[dict]:
        items = self.tum_hatirlatmalar(max_days=max_days)
        return items[:limit]
