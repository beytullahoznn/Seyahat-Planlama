class AnalyticsService:
    """Dashboard ekranlari icin ozet veriler uretir."""

    def __init__(self, seyahat_manager, reminder_service) -> None:
        self._seyahat_manager = seyahat_manager
        self._reminder_service = reminder_service

    def istatistikler(self) -> dict:
        upcoming = self._seyahat_manager.yaklasan_seyahatler()
        return {
            "toplam_seyahat": len(self._seyahat_manager.tum_seyahatler()),
            "yaklasan_seyahat": len(upcoming),
            "gecmis_seyahat": len(self._seyahat_manager.gecmis_seyahatler()),
            "toplam_butce": self._seyahat_manager.toplam_butce(),
            "bugunku_hatirlatma": len(self._reminder_service.bugunku_hatirlatmalar()),
        }

    def siradaki_seyahatler(self, limit: int = 4) -> list:
        return self._seyahat_manager.yaklasan_seyahatler(limit=limit)

    def en_pahali_seyahatler(self, limit: int = 3) -> list:
        return sorted(
            self._seyahat_manager.tum_seyahatler(),
            key=lambda item: item.toplam_butce(),
            reverse=True,
        )[:limit]
