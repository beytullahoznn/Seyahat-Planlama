from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from base_screen import BaseScreen
from konaklama import Konaklama
from plan import Plan
from seyahat import Seyahat


class TripFormScreen(BaseScreen):
    def build(self) -> None:
        self.seyahat = None
        self.edit_mode = self.kwargs.get("seyahat_id") is not None

        if self.edit_mode:
            self.seyahat = self.app.seyahat_manager.seyahat_getir(self.kwargs["seyahat_id"])
            if not self.seyahat:
                messagebox.showerror("Bulunamadi", "Düzenlenecek seyahat bulunamadı.")
                self.after(0, self.app.show_trip_list)
                return

        self.create_header(
            "✈️ Yeni Seyahat Planı" if not self.edit_mode else "✏️ Seyahat Düzenle",
            "Destinasyon, tarih, konaklama, rota ve aktiviteleri detaylı şekilde planlayın.",
        )
        self.create_navbar()

        card = self.create_card(padding=24)
        card.pack(fill="both", expand=True)
        card.columnconfigure(0, weight=1)
        card.columnconfigure(1, weight=1)

        self.destination_var = tk.StringVar(value=self.seyahat.gidis_yeri_getir() if self.seyahat else "")
        self.date_var = tk.StringVar(value=self.seyahat.tarih_getir() if self.seyahat else "")
        self.hotel_var = tk.StringVar(value=self.seyahat.konaklama_getir().otel_adi_getir() if self.seyahat else "")
        self.hotel_price_var = tk.StringVar(value=str(self.seyahat.konaklama_getir().fiyat_getir()) if self.seyahat else "")
        self.nights_var = tk.StringVar(value=str(self.seyahat.konaklama_getir().gece_sayisi_getir()) if self.seyahat else "1")
        self.transport_var = tk.StringVar(value=self.seyahat.ulasim_tipi_getir() if self.seyahat else "Ucak")
        self.transport_cost_var = tk.StringVar(value=str(self.seyahat.ulasim_maliyeti_getir()) if self.seyahat else "")
        self.route_var = tk.StringVar(value=self.seyahat.plan_getir().rota_getir() if self.seyahat else "")
        self.image_var = tk.StringVar(value=self.seyahat.gorsel_yolu_getir() if self.seyahat else "")
        self.reminder_var = tk.StringVar(
            value=",".join(str(item) for item in self.seyahat.hatirlatma_gunleri_getir()) if self.seyahat else "7,3,1"
        )

        # Destination & Date section
        ttk.Label(card, text="🌍 Destinasyon Bilgileri", style="CardTitle.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))
        self._row_entry(card, 1, "Gidis Yeri", self.destination_var, 0)
        self._row_entry(card, 1, "Tarih (YYYY-MM-DD)", self.date_var, 1)

        # Accommodation section
        ttk.Label(card, text="🏨 Konaklama Detayları", style="CardTitle.TLabel").grid(row=3, column=0, columnspan=2, sticky="w", pady=(16, 12))
        self._row_entry(card, 4, "Otel Adı", self.hotel_var, 0)
        self._row_entry(card, 4, "Otel Ücreti (₺)", self.hotel_price_var, 1)
        self._row_entry(card, 6, "Gece Sayısı", self.nights_var, 0)

        # Transport section
        ttk.Label(card, text="✈️ Ulaşım Bilgileri", style="CardTitle.TLabel").grid(row=7, column=0, columnspan=2, sticky="w", pady=(16, 12))
        
        ttk.Label(card, text="Ulaşım Tipi", style="CardBody.TLabel").grid(row=8, column=0, sticky="w")
        ttk.Combobox(
            card,
            textvariable=self.transport_var,
            values=["Ucak", "Otobüs", "Tren", "Arac", "Gemi"],
            state="readonly",
        ).grid(row=9, column=0, sticky="ew", pady=(6, 16))
        
        self._row_entry(card, 8, "Ulaşım Maliyeti (₺)", self.transport_cost_var, 1)

        # Route section
        ttk.Label(card, text="🗺️ Rota ve Aktiviteler", style="CardTitle.TLabel").grid(row=10, column=0, columnspan=2, sticky="w", pady=(16, 12))
        self._row_entry(card, 11, "Rota Açıklaması", self.route_var, 0)
        
        ttk.Label(card, text="Hatırlatma Günleri (virgülle ayrılı)", style="CardBody.TLabel").grid(row=11, column=1, sticky="w")
        ttk.Entry(card, textvariable=self.reminder_var).grid(row=12, column=1, sticky="ew", pady=(6, 16))

        ttk.Label(card, text="📷 Görsel Dosyası", style="CardBody.TLabel").grid(row=13, column=0, columnspan=2, sticky="w", pady=(16, 6))
        image_row = ttk.Frame(card, style="Card.TFrame")
        image_row.grid(row=14, column=0, columnspan=2, sticky="ew", pady=(0, 16))
        image_row.columnconfigure(0, weight=1)
        ttk.Entry(image_row, textvariable=self.image_var).grid(row=0, column=0, sticky="ew")
        ttk.Button(image_row, text="📁 Seç", style="Secondary.TButton", command=self.select_image).grid(row=0, column=1, padx=(8, 0))

        ttk.Label(card, text="🎯 Aktiviteler (her satır bir aktivite)", style="CardBody.TLabel").grid(row=15, column=0, columnspan=2, sticky="w")
        self.activities_text = tk.Text(card, height=5, relief="solid", bd=1, bg="#1A1F2E", fg="#FFFFFF", font=("Segoe UI", 10))
        self.activities_text.grid(row=16, column=0, columnspan=2, sticky="ew", pady=(6, 16))

        ttk.Label(card, text="📝 Notlar ve İpuçları", style="CardBody.TLabel").grid(row=17, column=0, columnspan=2, sticky="w")
        self.notes_text = tk.Text(card, height=5, relief="solid", bd=1, bg="#1A1F2E", fg="#FFFFFF", font=("Segoe UI", 10))
        self.notes_text.grid(row=18, column=0, columnspan=2, sticky="nsew", pady=(6, 16))
        card.rowconfigure(18, weight=1)

        # Action buttons
        actions = ttk.Frame(card, style="Card.TFrame")
        actions.grid(row=19, column=0, columnspan=2, sticky="ew")
        ttk.Button(actions, text="💾 Kaydet", style="Primary.TButton", command=self.save).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="← İptal", style="Ghost.TButton", command=self.cancel).pack(side="left")

        if self.seyahat:
            self.activities_text.insert("1.0", "\n".join(self.seyahat.plan_getir().aktiviteler_getir()))
            self.notes_text.insert("1.0", self.seyahat.plan_getir().notlar_getir())

    def _row_entry(self, parent, row: int, label: str, variable: tk.StringVar, column: int) -> None:
        padx = (0, 12) if column == 0 else (0, 0)
        ttk.Label(parent, text=label, style="CardBody.TLabel").grid(row=row, column=column, sticky="w", padx=padx)
        ttk.Entry(parent, textvariable=variable).grid(row=row + 1, column=column, sticky="ew", padx=padx, pady=(6, 16))

    def select_image(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Seyahat Görseli Seç",
            filetypes=[("Resimler", "*.png *.jpg *.jpeg *.webp"), ("Tüm Dosyalar", "*.*")],
        )
        if file_path:
            self.image_var.set(file_path)

    def _parse_date(self, value: str) -> None:
        datetime.strptime(value, "%Y-%m-%d")

    def _parse_float(self, value: str, field_name: str) -> float:
        try:
            parsed = float(value)
        except ValueError as error:
            raise ValueError(f"{field_name} sayısal olmalı.") from error
        if parsed < 0:
            raise ValueError(f"{field_name} negatif olamaz.")
        return parsed

    def _parse_int(self, value: str, field_name: str) -> int:
        if not value.isdigit():
            raise ValueError(f"{field_name} tam sayı olmalı.")
        parsed = int(value)
        if parsed <= 0:
            raise ValueError(f"{field_name} 0'dan büyük olmalı.")
        return parsed

    def _parse_reminders(self, raw: str) -> list[int]:
        try:
            values = [int(item.strip()) for item in raw.split(",") if item.strip()]
        except ValueError as error:
            raise ValueError("Hatırlatma günleri virgül ile ayrılmış sayılar olmalı.") from error
        if not values:
            raise ValueError("En az bir hatırlatma günü girilmeli.")
        if any(item < 0 for item in values):
            raise ValueError("Hatırlatma günleri negatif olamaz.")
        return sorted(set(values), reverse=True)

    def save(self) -> None:
        destination = self.destination_var.get().strip()
        trip_date = self.date_var.get().strip()
        hotel = self.hotel_var.get().strip()
        route = self.route_var.get().strip()
        image_path = self.image_var.get().strip()

        if not destination or not trip_date or not hotel or not route:
            messagebox.showerror("Eksik Bilgi", "Gidis yeri, tarih, otel ve rota alanları zorunludur.")
            return

        if image_path and not Path(image_path).exists():
            messagebox.showerror("Hatalı Dosya", "Seçilen görsel dosyası bulunamadı.")
            return

        try:
            self._parse_date(trip_date)
            hotel_price = self._parse_float(self.hotel_price_var.get().strip(), "Otel ücreti")
            nights = self._parse_int(self.nights_var.get().strip(), "Gece sayısı")
            transport_cost = self._parse_float(self.transport_cost_var.get().strip() or "0", "Ulaşım maliyeti")
            reminders = self._parse_reminders(self.reminder_var.get().strip())
        except ValueError as error:
            messagebox.showerror("Doğrulama Hatası", str(error))
            return

        activities = [line.strip() for line in self.activities_text.get("1.0", "end").splitlines() if line.strip()]
        notes = self.notes_text.get("1.0", "end").strip()

        konaklama = Konaklama(hotel, hotel_price, nights)
        plan = Plan(route, activities, notes)

        payload = {
            "gidis_yeri": destination,
            "tarih": trip_date,
            "konaklama": konaklama,
            "plan": plan,
            "ulasim_tipi": self.transport_var.get().strip(),
            "ulasim_maliyeti": transport_cost,
            "hatirlatma_gunleri": reminders,
            "gorsel_yolu": image_path,
        }

        if self.edit_mode and self.seyahat:
            self.app.seyahat_manager.seyahat_guncelle(self.seyahat.seyahat_id_getir(), **payload)
            self.app.refresh_services()
            messagebox.showinfo("Başarılı", "Seyahat güncellendi.")
            self.app.show_trip_detail(self.seyahat.seyahat_id_getir())
            return

        yeni_seyahat = Seyahat(
            seyahat_id=self.app.seyahat_manager.yeni_id_uret(),
            **payload,
        )
        self.app.seyahat_manager.seyahat_ekle(yeni_seyahat)
        self.app.refresh_services()
        messagebox.showinfo("Başarılı", "Yeni seyahat planlandı.")
        self.app.show_trip_list()

    def cancel(self) -> None:
        if self.edit_mode and self.seyahat:
            self.app.show_trip_detail(self.seyahat.seyahat_id_getir())
            return
        self.app.show_trip_list()
