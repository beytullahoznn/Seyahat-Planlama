from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

from PIL import Image, ImageDraw, ImageTk

from base_screen import BaseScreen


class TripDetailScreen(BaseScreen):
    def build(self) -> None:
        trip_id = self.kwargs["seyahat_id"]
        self.seyahat = self.app.seyahat_manager.seyahat_getir(trip_id)
        if not self.seyahat:
            messagebox.showerror("Bulunamadi", "Seyahat bulunamadi.")
            self.after(0, self.app.show_trip_list)
            return

        self.create_header(
            f"🌍 {self.seyahat.gidis_yeri_getir()}",
            f"📅 {self.seyahat.tarih_getir()} • {self.seyahat.durum_getir()} • ⏳ {self.seyahat.kalan_gun()} gün",
        )
        self.create_navbar()

        content = ttk.Frame(self, style="Page.TFrame")
        content.pack(fill="both", expand=True)
        content.columnconfigure(1, weight=1)

        # Image card with hotel photo
        image_card = self.create_card(content, padding=0)
        image_card.grid(row=0, column=0, sticky="n", padx=(0, 16))
        self.image_label = ttk.Label(image_card, style="CardBody.TLabel")
        self.image_label.pack()
        self._photo = self._load_image()
        self.image_label.configure(image=self._photo)

        # Info card
        info = self.create_card(content, padding=24)
        info.grid(row=0, column=1, sticky="nsew")
        info.columnconfigure(0, weight=1)

        self._add_section(info, 0, "📋 Temel Bilgiler", [
            f"📅 Tarih: {self.seyahat.tarih_getir()}",
            f"📍 Durum: {self.seyahat.durum_getir()}",
            f"✈️ Ulaşım: {self.seyahat.ulasim_tipi_getir() or 'Belirtilmedi'} (₺{self.seyahat.ulasim_maliyeti_getir():,.0f})",
            f"💰 Toplam Bütçe: ₺{self.seyahat.toplam_butce():,.0f}",
        ])

        self._add_section(info, 2, "🏨 Konaklama Detayları", [
            f"Otel: {self.seyahat.konaklama_getir().otel_adi_getir()}",
            f"Gece Sayısı: {self.seyahat.konaklama_getir().gece_sayisi_getir()} gece",
            f"Konaklama Ücreti: ₺{self.seyahat.konaklama_getir().fiyat_getir():,.0f}",
        ])

        aktiviteler = self.seyahat.plan_getir().aktiviteler_getir()
        self._add_section(info, 4, "🗺️ Seyahat Planı", [
            f"Rota: {self.seyahat.plan_getir().rota_getir()}",
            f"Aktiviteler: {', '.join(aktiviteler) if aktiviteler else 'Belirtilmedi'}",
            f"Notlar: {self.seyahat.plan_getir().notlar_getir() or 'Yok'}",
        ])

        self._add_section(info, 6, "🔔 Hatırlatmalar", [
            f"Hatırlatma Günleri: {', '.join(str(item) for item in self.seyahat.hatirlatma_gunleri_getir())} gün",
            f"Durum: {'✓ Aktif' if self.seyahat.hatirlatma_uygun_mu() else '⏸ Beklemede'}",
        ])

        # Premium footer
        footer = ttk.Frame(self, style="Page.TFrame")
        footer.pack(fill="x", pady=(20, 0))
        ttk.Button(footer, text="← Geri Dön", style="Ghost.TButton", command=self.app.show_trip_list).pack(side="left", padx=(0, 8))
        ttk.Button(footer, text="✏️ Düzenle", style="Secondary.TButton", command=lambda: self.app.show_trip_form(self.seyahat.seyahat_id_getir())).pack(side="left", padx=(0, 8))
        ttk.Button(footer, text="🗑️ Sil", style="Ghost.TButton", command=self.sil).pack(side="right")

    def _add_section(self, parent, row: int, title: str, lines: list[str]) -> None:
        ttk.Label(parent, text=title, style="CardTitle.TLabel").grid(row=row, column=0, sticky="w", pady=(0, 10))
        ttk.Label(
            parent,
            text="\n".join(lines),
            style="CardBody.TLabel",
            justify=tk.LEFT,
            wraplength=520,
        ).grid(row=row + 1, column=0, sticky="w", pady=(0, 20))

    def _load_image(self) -> ImageTk.PhotoImage:
        size = (380, 280)
        image_path = self.seyahat.gorsel_yolu_getir()
        
        # Try to load actual image from assets
        if image_path:
            full_path = Path(image_path)
            if not full_path.is_absolute():
                full_path = Path(__file__).resolve().parent / image_path
            
            if full_path.exists():
                try:
                    image = Image.open(full_path)
                    image = image.resize(size, Image.Resampling.LANCZOS)
                    return ImageTk.PhotoImage(image)
                except Exception as e:
                    print(f"Resim yükleme hatası: {e}")
        
        # Fallback: generate beautiful placeholder
        image = Image.new("RGB", size, color="#1A1F2E")
        draw = ImageDraw.Draw(image)
        
        # Add decorative border
        draw.rounded_rectangle((10, 10, 370, 270), radius=20, fill="#2A3F5F", outline="#D4AF37", width=3)
        
        destination = self.seyahat.gidis_yeri_getir()
        hotel = self.seyahat.konaklama_getir().otel_adi_getir()
        
        # Add text
        draw.text((20, 80), f"✈️ {destination}", fill="#D4AF37", font=None)
        draw.text((20, 130), f"🏨 {hotel}", fill="#40B0A6", font=None)
        draw.text((20, 180), f"💎 Lüks Seyahat Deneyimi", fill="#D4AF37", font=None)
        
        return ImageTk.PhotoImage(image)

    def sil(self) -> None:
        if not messagebox.askyesno("Seyahat Kaydını Sil", "Bu seyahat kaydını kalıcı olarak silmek istediğinizden emin misiniz?"):
            return
        self.app.seyahat_manager.seyahat_sil(self.seyahat.seyahat_id_getir())
        self.app.refresh_services()
        messagebox.showinfo("Başarılı", "Seyahat kaydı silindi.")
        self.app.show_trip_list()
