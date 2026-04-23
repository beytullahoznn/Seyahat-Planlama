from datetime import datetime
from typing import List, Dict, Any
from seyahat_manager import SeyahatManager


class Badge:
    """Rozetler için veri yapısı."""

    def __init__(
        self,
        badge_id: str,
        name: str,
        description: str,
        icon: str,
        unlock_condition,
        rarity: str = "common",  # common, rare, epic, legendary
    ) -> None:
        self.id = badge_id
        self.name = name
        self.description = description
        self.icon = icon
        self.unlock_condition = unlock_condition
        self.rarity = rarity

    def is_unlocked(self, manager: SeyahatManager) -> bool:
        """Rozetin açılıp açılmadığını kontrol et."""
        try:
            return self.unlock_condition(manager)
        except Exception:
            return False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "icon": self.icon,
            "rarity": self.rarity,
        }


class AchievementsService:
    """Gamifikasyon sistemi - seviye, XP, rozetler ve streak yönetimi."""

    LEVEL_THRESHOLDS = {
        1: 0,
        2: 100,
        3: 250,
        4: 450,
        5: 700,  # Elite Traveler
    }

    LEVEL_NAMES = {
        1: "Explorer",
        2: "Traveler",
        3: "Seasoned Traveler",
        4: "Adventure Seeker",
        5: "Elite Traveler",
    }

    def __init__(self, manager: SeyahatManager) -> None:
        self.manager = manager
        self._badges = self._initialize_badges()

    def _initialize_badges(self) -> List[Badge]:
        """Tüm rozetleri tanımla."""
        return [
            Badge(
                "first_trip",
                "🌍 İlk Yurtdışı Seyahati",
                "İlk uluslararası seyahatini planlasın",
                "🌎",
                lambda m: len([s for s in m.tum_seyahatler() if s.gidis_yeri_getir() != "Istanbul"]) > 0,
                "common",
            ),
            Badge(
                "five_cities",
                "🏙️ 5 Şehir Gezgini",
                "5 farklı şehre seyahat planla",
                "🌆",
                lambda m: len(set(s.gidis_yeri_getir() for s in m.tum_seyahatler())) >= 5,
                "rare",
            ),
            Badge(
                "luxury_traveler",
                "✨ Lüks Yolcu",
                "2.000 ₺ ve üzeri bütçeli seyahat planla",
                "💎",
                lambda m: any(s.toplam_butce() >= 2000 for s in m.tum_seyahatler()),
                "rare",
            ),
            Badge(
                "budget_master",
                "💰 Bütçe Ustası",
                "500 ₺ veya daha az bütçeyle seyahat planla",
                "🎯",
                lambda m: any(s.toplam_butce() <= 500 for s in m.tum_seyahatler()),
                "common",
            ),
            Badge(
                "long_journey",
                "🗺️ Uzun Yolcu",
                "7+ gece konaklama planlama",
                "🛤️",
                lambda m: any(s.konaklama_getir().gece_sayisi_getir() >= 7 for s in m.tum_seyahatler()),
                "epic",
            ),
            Badge(
                "quick_planner",
                "⚡ Hızlı Planlayıcı",
                "3 geceden kısa seyahat planla",
                "⏱️",
                lambda m: any(s.konaklama_getir().gece_sayisi_getir() <= 2 for s in m.tum_seyahatler()),
                "common",
            ),
            Badge(
                "completed_traveler",
                "✅ Tamamlanmış Seyahatçı",
                "Bir seyahatı tamamla",
                "🏁",
                lambda m: any(s.durum_getir() == "Gecmis" for s in m.tum_seyahatler()),
                "rare",
            ),
            Badge(
                "planner_pro",
                "📋 Planlama Ustası",
                "10 seyahat planla",
                "📊",
                lambda m: len(m.tum_seyahatler()) >= 10,
                "epic",
            ),
            Badge(
                "activity_lover",
                "🎭 Aktivite Severim",
                "5'ten fazla aktivite planla",
                "🎪",
                lambda m: sum(len(s.plan_getir().aktiviteler_getir()) for s in m.tum_seyahatler()) >= 5,
                "rare",
            ),
            Badge(
                "collector",
                "🎨 Koleksiyoncu",
                "5'ten fazla seyahat planla",
                "🏆",
                lambda m: len(m.tum_seyahatler()) >= 5,
                "legendary",
            ),
        ]

    def calculate_xp(self) -> int:
        """Toplam XP hesapla."""
        trips = self.manager.tum_seyahatler()
        xp = 0

        # Her seyahat için temel XP
        xp += len(trips) * 50

        # Tamamlanan seyahatlar için bonus
        completed = [s for s in trips if s.durum_getir() == "Gecmis"]
        xp += len(completed) * 25

        # Aktivite sayısına göre bonus
        total_activities = sum(len(s.plan_getir().aktiviteler_getir()) for s in trips)
        xp += total_activities * 10

        # Bütçe planlamasına göre bonus (2000+ ₺)
        luxury_trips = [s for s in trips if s.toplam_butce() >= 2000]
        xp += len(luxury_trips) * 30

        return xp

    def get_current_level(self) -> int:
        """Mevcut seviyeyi al."""
        xp = self.calculate_xp()
        for level in sorted(self.LEVEL_THRESHOLDS.keys(), reverse=True):
            if xp >= self.LEVEL_THRESHOLDS[level]:
                return level
        return 1

    def get_level_name(self, level: int | None = None) -> str:
        """Seviye adını al."""
        level = level or self.get_current_level()
        return self.LEVEL_NAMES.get(level, "Explorer")

    def get_xp_progress(self) -> Dict[str, int]:
        """Mevcut seviye için XP ilerleme bilgisi."""
        current_level = self.get_current_level()
        current_xp = self.calculate_xp()

        current_threshold = self.LEVEL_THRESHOLDS[current_level]
        next_level = current_level + 1
        next_threshold = self.LEVEL_THRESHOLDS.get(next_level, current_threshold + 1000)

        xp_in_level = current_xp - current_threshold
        xp_needed = next_threshold - current_threshold

        return {
            "current_level": current_level,
            "next_level": next_level,
            "current_xp": current_xp,
            "xp_in_level": max(0, xp_in_level),
            "xp_needed": max(1, xp_needed),
            "progress_percentage": min(100, max(0, int((xp_in_level / xp_needed) * 100))),
        }

    def get_unlocked_badges(self) -> List[Badge]:
        """Açılmış rozetleri al."""
        return [badge for badge in self._badges if badge.is_unlocked(self.manager)]

    def get_all_badges(self) -> List[Badge]:
        """Tüm rozetleri al."""
        return self._badges

    def get_badge_count(self) -> Dict[str, int]:
        """Rozet sayılarını al."""
        unlocked = len(self.get_unlocked_badges())
        total = len(self._badges)
        return {"unlocked": unlocked, "total": total}

    def calculate_streak(self) -> Dict[str, Any]:
        """Seyahat planlama streak'ini hesapla."""
        trips = self.manager.tum_seyahatler()
        if not trips:
            return {
                "days": 0,
                "months": 0,
                "message": "Henüz seyahat planlamadın",
                "icon": "🌱",
            }

        # En son planlanan seyahat tarihini bul
        sorted_trips = sorted(trips, key=lambda t: t.tarih_getir(), reverse=True)
        latest_trip = sorted_trips[0]
        
        latest_date = datetime.strptime(latest_trip.tarih_getir(), "%Y-%m-%d")
        days_since = (datetime.now() - latest_date).days

        # Ay sayısını hesapla (30 gün = 1 ay)
        months = len(trips) // 4  # Kabaca 4 seyahat/ay = 1 ay

        # Streak mesajı
        if days_since <= 30:
            message = f"🔥 {months} ay üst üste seyahat planlıyorsun!"
            icon = "🔥"
        elif days_since <= 90:
            message = f"⭐ {months} ay seyahat deneyimi"
            icon = "⭐"
        else:
            message = f"🌟 {months} ayın seyahat geçmişi"
            icon = "🌟"

        return {
            "days": days_since,
            "months": months,
            "message": message,
            "icon": icon,
            "trip_count": len(trips),
        }

    def get_statistics(self) -> Dict[str, Any]:
        """Genel istatistikler."""
        trips = self.manager.tum_seyahatler()
        completed = [s for s in trips if s.durum_getir() == "Gecmis"]
        upcoming = [s for s in trips if s.durum_getir() == "Yaklasan"]

        total_budget = sum(s.toplam_butce() for s in trips)
        avg_budget = int(total_budget // len(trips)) if trips else 0

        unique_cities = len(set(s.gidis_yeri_getir() for s in trips))

        return {
            "total_trips": len(trips),
            "completed_trips": len(completed),
            "upcoming_trips": len(upcoming),
            "total_budget": int(total_budget),
            "avg_budget": avg_budget,
            "unique_cities": unique_cities,
            "total_activities": sum(len(s.plan_getir().aktiviteler_getir()) for s in trips),
        }

    def get_next_milestones(self) -> List[Dict[str, Any]]:
        """Sonraki açılacak rozetler için tavsiye."""
        locked_badges = [b for b in self._badges if not b.is_unlocked(self.manager)]
        
        milestones = []
        trips = self.manager.tum_seyahatler()
        unique_cities = len(set(s.gidis_yeri_getir() for s in trips))
        total_activities = sum(len(s.plan_getir().aktiviteler_getir()) for s in trips)
        total_budget = sum(s.toplam_butce() for s in trips)
        
        for badge in locked_badges[:3]:  # Sonraki 3 rozeti göster
            # Her rozetler için progress ve target hesapla
            if "Şehir" in badge.name:
                progress = unique_cities
                target = 5
            elif "Aktivite" in badge.name:
                progress = total_activities
                target = 5
            elif "Bütçe" in badge.name:
                progress = int(total_budget / 100000)
                target = 5
            else:
                progress = len([t for t in trips if t.durum_getir() == "Gecmis"])
                target = 10
            
            milestones.append({
                "name": badge.name,
                "icon": badge.icon,
                "description": badge.description,
                "rarity": badge.rarity,
                "progress": min(progress, target),
                "target": target,
            })
        
        return milestones

    def get_recommendations(self) -> List[str]:
        """Kullanıcıya tavsiyeler - sonraki rozetler için neler yapması lazım."""
        trips = self.manager.tum_seyahatler()
        recommendations = []
        
        # Şehir sayısı tavsiyesi
        unique_cities = len(set(s.gidis_yeri_getir() for s in trips))
        if unique_cities < 5:
            recommendations.append(f"🌍 {5 - unique_cities} şehre daha seyahat planla (5 Şehir Gezgini rozeti için)")
        
        # Aktivite tavsiyesi
        total_activities = sum(len(s.plan_getir().aktiviteler_getir()) for s in trips)
        if total_activities < 5:
            recommendations.append(f"🎭 {5 - total_activities} aktivite daha planla (Aktivite Severim rozeti için)")
        
        # Seyahat sayısı tavsiyesi
        if len(trips) < 10:
            recommendations.append(f"✈️ {10 - len(trips)} seyahat daha planla (Planlama Ustası rozeti için)")
        
        # Bütçe tavsiyesi
        luxury_trips = [s for s in trips if s.toplam_butce() >= 2000]
        if len(luxury_trips) == 0:
            recommendations.append("💎 2000₺ ve üzeri lüks bir seyahat planla (Lüks Yolcu rozeti için)")
        
        # Uzun yolculuk tavsiyesi
        long_trips = [s for s in trips if s.konaklama_getir().gece_sayisi_getir() >= 7]
        if len(long_trips) == 0:
            recommendations.append("🗺️ 7+ gece ile uzun bir seyahat planla (Uzun Yolcu rozeti için)")
        
        return recommendations[:4]  # Max 4 tavsiye

    def get_favorite_city(self) -> Dict[str, Any]:
        """En çok seyahat yapılan şehir."""
        trips = self.manager.tum_seyahatler()
        if not trips:
            return {"city": "Henüz veri yok", "count": 0}
        
        from collections import Counter
        cities = [s.gidis_yeri_getir() for s in trips]
        city_counts = Counter(cities)
        favorite = city_counts.most_common(1)[0]
        
        return {"city": favorite[0], "count": favorite[1]}

    def get_most_expensive_trip(self) -> Dict[str, Any]:
        """En pahalı seyahat."""
        trips = self.manager.tum_seyahatler()
        if not trips:
            return {"city": "Henüz veri yok", "budget": 0}
        
        most_expensive = max(trips, key=lambda s: s.toplam_butce())
        return {
            "city": most_expensive.gidis_yeri_getir(),
            "budget": int(most_expensive.toplam_butce()),
            "hotel": most_expensive.konaklama_getir().otel_adi_getir(),
        }

    def get_longest_trip(self) -> Dict[str, Any]:
        """En uzun seyahat (gece sayısı)."""
        trips = self.manager.tum_seyahatler()
        if not trips:
            return {"city": "Henüz veri yok", "nights": 0}
        
        longest = max(trips, key=lambda s: s.konaklama_getir().gece_sayisi_getir())
        return {
            "city": longest.gidis_yeri_getir(),
            "nights": longest.konaklama_getir().gece_sayisi_getir(),
        }

    def get_budget_stats(self) -> Dict[str, Any]:
        """Bütçe istatistikleri."""
        trips = self.manager.tum_seyahatler()
        if not trips:
            return {"total": 0, "average": 0, "min": 0, "max": 0}
        
        budgets = [s.toplam_butce() for s in trips]
        return {
            "total": int(sum(budgets)),
            "average": int(sum(budgets) / len(budgets)),
            "min": int(min(budgets)),
            "max": int(max(budgets)),
        }
