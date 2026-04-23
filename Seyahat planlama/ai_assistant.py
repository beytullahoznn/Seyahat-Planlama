from datetime import datetime, timedelta
from pathlib import Path
import json
import re


class AITravelAssistant:
    """Yapay zeka destekli seyahat asistanı"""
    
    def __init__(self, seyahat_manager, analytics_service):
        self.manager = seyahat_manager
        self.analytics = analytics_service
        self.conversation_history = []
    
    def process_query(self, query: str) -> str:
        """Kullanıcı sorgusunu işle ve yanıt döndür"""
        self.conversation_history.append({"user": query})
        
        # Intent detection
        query_lower = query.lower()
        
        # Seyahat planlama sorgusu
        if any(word in query_lower for word in ["plan", "planı", "planlama", "oluştur", "kur"]):
            response = self._handle_trip_planning(query)
        
        # Otel önerisi
        elif any(word in query_lower for word in ["otel", "konaklama", "kalacak", "yer", "öneri", "tavsiye"]):
            response = self._handle_hotel_recommendation(query)
        
        # Bütçe danışması
        elif any(word in query_lower for word in ["bütçe", "fiyat", "maliyet", "pahalı", "ucuz", "para"]):
            response = self._handle_budget_advice(query)
        
        # Destinasyon bilgisi
        elif any(word in query_lower for word in ["nereye", "destinasyon", "yer", "ülke", "şehir"]):
            response = self._handle_destination_info(query)
        
        # Yaklaşan seyahatler
        elif any(word in query_lower for word in ["yaklaşan", "gelecek", "upcoming", "sonraki"]):
            response = self._handle_upcoming_trips()
        
        # Genel sohbet
        else:
            response = self._handle_general_chat(query)
        
        self.conversation_history.append({"assistant": response})
        return response
    
    def _handle_trip_planning(self, query: str) -> str:
        """Seyahat planlaması"""
        # Destinasyon çıkar
        destinations = self._extract_destination(query)
        
        # Gün sayısı çıkar
        days = self._extract_days(query)
        
        if not destinations:
            return "🗺️ Hangi şehir için plan yapmalıyım? Örn: 'İstanbul', 'Dubai', 'Paris'"
        
        destination = destinations[0]
        duration = days if days else 3  # Default 3 gün
        
        # Varsa seçili seyahatlerden benzer destinasyonları kontrol et
        similar_trips = self._find_similar_trips(destination)
        
        if similar_trips:
            trip = similar_trips[0]
            plan = self._generate_itinerary(trip, duration)
            return plan
        else:
            return f"🌍 {destination} için {duration} günlük plan:\n\n" \
                   f"📍 Gün 1: Şehri keşfet, tarihi mekanları ziyaret et\n" \
                   f"📍 Gün 2: Kültürel aktiviteler, yerel mutfak\n" \
                   f"📍 Gün 3: Alışveriş, hediyelik eşya, ayrılış\n\n" \
                   f"💡 Tavsiye: Daha detaylı plan için yukarıdaki seyahatlardan birini seçebilirsin."
    
    def _handle_hotel_recommendation(self, query: str) -> str:
        """Otel önerisi"""
        destinations = self._extract_destination(query)
        budget_info = self._extract_budget_info(query)
        
        if not destinations:
            return "🏨 Hangi şehirde otel arıyorsun? Örn: 'Dubai'de otel', 'Paris otel önerisi'"
        
        destination = destinations[0]
        
        # Varsa destinasyondaki seyahatları bul
        similar_trips = self._find_similar_trips(destination)
        
        if similar_trips:
            accommodations = []
            prices = []
            
            for trip in similar_trips:
                hotel = trip.konaklama_getir()
                price = hotel.otel_ucreti_getir()
                accommodations.append(hotel.otel_adi_getir())
                prices.append(price)
            
            avg_price = sum(prices) / len(prices) if prices else 0
            
            response = f"🏨 {destination}'de Lüks Konaklama Önerileri:\n\n"
            for i, hotel in enumerate(accommodations[:3], 1):
                rating = "⭐⭐⭐⭐⭐"  # 5 yıldız
                response += f"✨ {i}. {hotel}\n   {rating} • ₺{prices[i-1]:,.0f}/gece\n\n"
            
            response += f"💡 Ortalama Fiyat: ₺{avg_price:,.0f}/gece\n"
            response += f"🎁 İpucu: Bu oteller direktmen uygulamada eklenmiştir!"
            return response
        else:
            return f"🏨 {destination}'deki otel bilgisi veritabanımızda yok. " \
                   f"Yeni bir seyahat eklemeniz önerilir."
    
    def _handle_budget_advice(self, query: str) -> str:
        """Bütçe danışması"""
        budget = self._extract_budget_from_query(query)
        
        if not budget:
            stats = self.analytics.istatistikler()
            avg_budget = stats['toplam_butce'] / max(stats['toplam_seyahat'], 1)
            
            return f"💰 Bütçe Analizi:\n\n" \
                   f"📊 Toplam Seyahat: {stats['toplam_seyahat']}\n" \
                   f"💸 Toplam Bütçe: ₺{stats['toplam_butce']:,.0f}\n" \
                   f"📈 Ortalama Seyahat Maliyeti: ₺{avg_budget:,.0f}\n\n" \
                   f"💡 Bir bütçe belirle: '100000 lira ile seyahat' veya 'ucuz seyahat',"
        
        # Bütçeye uygun seyahatler bul
        all_trips = self.manager.tum_seyahatler()
        affordable = [t for t in all_trips if t.toplam_butce() <= budget]
        
        if affordable:
            response = f"💰 ₺{budget:,.0f} Bütçeye Uygun Seyahatlar:\n\n"
            for trip in affordable[:5]:
                response += f"🌍 {trip.gidis_yeri_getir()} - ₺{trip.toplam_butce():,.0f}\n"
            return response
        else:
            cheapest = min(all_trips, key=lambda t: t.toplam_butce())
            return f"⚠️ ₺{budget:,.0f} bütçeye uygun seyahat bulunamadı.\n\n" \
                   f"En ucuz seçenek: {cheapest.gidis_yeri_getir()} - ₺{cheapest.toplam_butce():,.0f}"
    
    def _handle_destination_info(self, query: str) -> str:
        """Destinasyon bilgisi"""
        destinations = self._extract_destination(query)
        
        if not destinations:
            return "🗺️ Hangi destinasyon hakkında bilgi istiyorsun?"
        
        destination = destinations[0]
        similar_trips = self._find_similar_trips(destination)
        
        if similar_trips:
            trip = similar_trips[0]
            response = f"📍 {destination} Seyahat Bilgisi:\n\n"
            response += f"🏨 Lüks Konaklama: {trip.konaklama_getir().otel_adi_getir()}\n"
            response += f"💰 Bütçe: ₺{trip.toplam_butce():,.0f}\n"
            response += f"📅 Tarih: {trip.tarih_getir()}\n"
            response += f"⏳ Süre: {trip.kalan_gun()} gün kaldı\n"
            return response
        else:
            return f"🌍 {destination} hakkında bilgi bulunamadı. " \
                   f"Veritabanında kayıtlı destinasyonları görmek için 'Tüm Seyahatlar' sayfasını ziyaret et."
    
    def _handle_upcoming_trips(self) -> str:
        """Yaklaşan seyahatler"""
        upcoming = self.manager.duruma_gore_filtrele("Yaklaşan")
        
        if not upcoming:
            return "✈️ Yaklaşan seyahatiniz yok. Yeni bir seyahat planlayabilirsiniz!"
        
        response = "✈️ Yaklaşan Seyahatleriniz:\n\n"
        
        for i, trip in enumerate(upcoming[:5], 1):
            response += f"{i}. {trip.gidis_yeri_getir()}\n"
            response += f"   📅 {trip.tarih_getir()} • ⏳ {trip.kalan_gun()} gün kaldı\n"
            response += f"   🏨 {trip.konaklama_getir().otel_adi_getir()}\n"
            response += f"   💰 ₺{trip.toplam_butce():,.0f}\n\n"
        
        return response
    
    def _handle_general_chat(self, query: str) -> str:
        """Genel sohbet"""
        if "merhaba" in query.lower() or "selam" in query.lower():
            return "👋 Merhaba! Ben Voyago AI Asistanıyım. Seyahat planlaması, otel önerisi, bütçe danışması konularında yardımcı olabilirim. Nasıl yardımcı olabilirim?"
        
        if "neler yapabilirsin" in query.lower() or "yardım" in query.lower():
            return "✨ Yapabileceklerim:\n\n" \
                   "📌 Seyahat Planlama: '3 günlük Paris planı yap'\n" \
                   "🏨 Otel Önerisi: 'Dubai'de lüks otel öner'\n" \
                   "💰 Bütçe Danışması: 'Bütçeme göre rota oluştur'\n" \
                   "🗺️ Destinasyon Bilgisi: 'İstanbul hakkında bilgi'\n\n" \
                   "Doğal dil kullan, yanıtlarım doğru olacak! 🚀"
        
        if "teşekkür" in query.lower() or "eyvallah" in query.lower():
            return "😊 Rica ederim! Daha fazla yardıma ihtiyacın olursa bana yazabilirsin."
        
        return "🤔 Seyahat hakkında soru sormak için: 'otel öner', 'plan yap', 'bütçe' gibi anahtar kelimeler kullan. Yardım almak için 'neler yapabilirsin' yazabilirsin."
    
    def _extract_destination(self, query: str) -> list:
        """Sorgudan destinasyon çıkar"""
        # Veritabanındaki destinasyonları kontrol et
        all_trips = self.manager.tum_seyahatler()
        destinations = []
        
        query_lower = query.lower()
        
        for trip in all_trips:
            dest = trip.gidis_yeri_getir().lower()
            if dest in query_lower:
                destinations.append(trip.gidis_yeri_getir())
        
        return destinations if destinations else self._fuzzy_match_destination(query_lower, all_trips)
    
    def _fuzzy_match_destination(self, query: str, trips: list) -> list:
        """Fuzzy match ile destinasyon bul"""
        common_destinations = {
            "istanbul": "İstanbul",
            "dubai": "Dubai",
            "paris": "Paris",
            "tokyo": "Tokyo",
            "maldiv": "Maldives",
            "bali": "Bali",
            "santorini": "Santorini",
            "Barcelona": "Barcelona",
        }
        
        for key, val in common_destinations.items():
            if key in query:
                return [val]
        
        return []
    
    def _extract_days(self, query: str) -> int | None:
        """Gün sayısı çıkar"""
        match = re.search(r'(\d+)\s*(gün|günlük|day)', query.lower())
        return int(match.group(1)) if match else None
    
    def _extract_budget_info(self, query: str) -> tuple | None:
        """Bütçe bilgisi çıkar"""
        if "lüks" in query.lower():
            return ("luxury", None)
        if "ucuz" in query.lower():
            return ("budget", None)
        
        match = re.search(r'(\d+\.?\d*)\s*(bin|lira|₺|tl)', query.lower())
        if match:
            amount = float(match.group(1))
            if "bin" in query.lower():
                amount *= 1000
            return ("specific", int(amount))
        
        return None
    
    def _extract_budget_from_query(self, query: str) -> int | None:
        """Sorgudan bütçe çıkar"""
        match = re.search(r'(\d+)\s*(bin|\.?\d+)?\s*(lira|₺|tl)', query.lower())
        if match:
            amount = int(match.group(1))
            if "bin" in query.lower() or match.group(2):
                amount = amount * 1000 if "bin" in query.lower() else amount
            return amount
        return None
    
    def _find_similar_trips(self, destination: str) -> list:
        """Benzer destinasyonları bul"""
        all_trips = self.manager.tum_seyahatler()
        return [t for t in all_trips if destination.lower() in t.gidis_yeri_getir().lower()]
    
    def _generate_itinerary(self, trip, duration: int) -> str:
        """İtinerary oluştur"""
        response = f"🗺️ {trip.gidis_yeri_getir()} - {duration} Günlük Plan:\n\n"
        
        activities = [
            "Şehrin ana mekanlarını keşfet",
            "Kültürel ve tarihi yerleri ziyaret et",
            "Yerel restoranlardan tatmalar",
            "Doğal güzellikleri görüntüle",
            "Alışveriş ve hediyelik eşya",
        ]
        
        for day in range(1, min(duration + 1, 6)):
            activity = activities[day - 1] if day <= len(activities) else activities[-1]
            response += f"📍 Gün {day}: {activity}\n"
        
        response += f"\n🏨 Konaklama: {trip.konaklama_getir().otel_adi_getir()}\n"
        response += f"💰 Tahmini Bütçe: ₺{trip.toplam_butce():,.0f}"
        
        return response
