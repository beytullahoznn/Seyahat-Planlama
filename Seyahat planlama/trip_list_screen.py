import tkinter as tk
from tkinter import messagebox, ttk
from pathlib import Path
from PIL import Image, ImageTk

from base_screen import BaseScreen


class TripListScreen(BaseScreen):
    def build(self) -> None:
        self.create_header(
            "📋 Tüm Seyahatlar",
            "Lüks seyahat koleksiyonunuzu keşfedin, filtreleyin ve yönetin",
        )
        self.create_navbar()

        # İstatistik özeti kartları
        self._create_stats_summary()

        # Premium toolbar with search and filters
        toolbar = tk.Frame(self, bg="#0F1419")
        toolbar.pack(fill="x", pady=(0, 20), padx=20)
        toolbar.grid_columnconfigure(1, weight=1)
        
        # Search section
        search_frame = tk.Frame(toolbar, bg="#0F1419")
        search_frame.grid(row=0, column=0, sticky="w", padx=(0, 20))
        
        ttk.Label(search_frame, text="🔍 Arama:", style="Muted.TLabel").pack(side="left", padx=(0, 8))
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=25)
        self.search_entry.pack(side="left", padx=(0, 0))
        self.search_entry.bind("<KeyRelease>", lambda e: self.filtrele())
        
        # Filter section
        filter_frame = tk.Frame(toolbar, bg="#0F1419")
        filter_frame.grid(row=0, column=2, sticky="e")
        
        ttk.Label(filter_frame, text="📌 Durum:", style="Muted.TLabel").pack(side="left", padx=(0, 8))
        self.status_var = tk.StringVar(value="Tümü")
        status_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.status_var,
            values=["Tümü", "Yaklaşan", "Planlandı", "Tamamlandı"],
            state="readonly",
            width=15,
        )
        status_combo.pack(side="left", padx=(0, 12))
        status_combo.bind("<<ComboboxSelected>>", lambda e: self.filtrele())
        
        # Sıralama dropdown
        ttk.Label(filter_frame, text="🔀 Sıralama:", style="Muted.TLabel").pack(side="left", padx=(0, 8))
        self.sort_var = tk.StringVar(value="Tarih")
        sort_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.sort_var,
            values=["Tarih", "Bütçe (Yüksek)", "Bütçe (Düşük)", "Şehir", "Son Eklenen"],
            state="readonly",
            width=15,
        )
        sort_combo.pack(side="left", padx=(0, 12))
        sort_combo.bind("<<ComboboxSelected>>", lambda e: self.filtrele())
        
        ttk.Button(filter_frame, text="↺ Sıfırla", style="Ghost.TButton", command=self.temizle).pack(side="left", padx=(0, 8))
        ttk.Button(filter_frame, text="+ Yeni Ekle", style="Primary.TButton", command=lambda: self.app.show_trip_form()).pack(side="left")

        # Scrollable container for trip cards
        scroll_container = tk.Frame(self, bg="#0F1419")
        scroll_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Canvas with scrollbar
        self.canvas = tk.Canvas(scroll_container, bg="#0F1419", highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=self.canvas.yview)
        # Scrollbar'ı pack yapma - görünmez kalır ama işlevi devam eder
        
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        # Frame for cards
        self.cards_frame = tk.Frame(self.canvas, bg="#0F1419")
        self.canvas.create_window((0, 0), window=self.cards_frame, anchor="nw")
        
        def _on_frame_configure(event=None):
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
        self.cards_frame.bind("<Configure>", _on_frame_configure)
        
        # Mouse wheel scroll
        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        self.canvas.bind("<MouseWheel>", _on_mousewheel)
        self.cards_frame.bind("<MouseWheel>", _on_mousewheel)
        
        self.trip_cards = []
        self.photo_images = []
        self.tabloyu_doldur(self.app.seyahat_manager.tum_seyahatler())

    def _create_stats_summary(self) -> None:
        """İstatistik özeti kartları."""
        stats_container = tk.Frame(self, bg="#0F1419")
        stats_container.pack(fill="x", padx=20, pady=(0, 20))
        
        trips = self.app.seyahat_manager.tum_seyahatler()
        upcoming = [s for s in trips if s.durum_getir() == "Yaklasan"]
        planned = [s for s in trips if s.durum_getir() == "Planlandı"]
        completed = [s for s in trips if s.durum_getir() == "Gecmis"]
        
        stats = [
            ("📊 Toplam", len(trips), "#D4AF37"),
            ("🔥 Yaklaşan", len(upcoming), "#FF6B6B"),
            ("📋 Planlandı", len(planned), "#40B0A6"),
            ("✅ Tamamlandı", len(completed), "#2ECC71"),
        ]
        
        for label, value, color in stats:
            card = tk.Frame(stats_container, bg="#1A1F2E", relief="flat")
            card.pack(side="left", fill="both", expand=True, padx=(0, 12))
            
            tk.Label(
                card,
                text=label,
                bg="#1A1F2E",
                fg="#B0B0B0",
                font=("Segoe UI", 10),
            ).pack(anchor="w", padx=12, pady=(8, 4))
            
            tk.Label(
                card,
                text=str(value),
                bg="#1A1F2E",
                fg=color,
                font=("Segoe UI", 20, "bold"),
            ).pack(anchor="w", padx=12, pady=(0, 8))

    def tabloyu_doldur(self, seyahatler: list) -> None:
        """Seyahatları kart layout'u ile göster."""
        # Sıralama yap
        seyahatler = self._sort_trips(seyahatler)
        
        # Önceki kartları temizle
        for card in self.trip_cards:
            card.destroy()
        self.trip_cards.clear()
        self.photo_images.clear()
        
        if not seyahatler:
            empty = tk.Label(
                self.cards_frame,
                text="📭 Seyahat bulunamadı",
                fg="#B0B0B0",
                bg="#0F1419",
                font=("Segoe UI", 14),
                pady=40
            )
            empty.pack()
            return
        
        for seyahat in seyahatler:
            self._create_trip_list_card(self.cards_frame, seyahat)

    def _sort_trips(self, trips: list) -> list:
        """Seyahatları seçilen kritera göre sırala."""
        sort_option = self.sort_var.get()
        
        if sort_option == "Tarih":
            return sorted(trips, key=lambda s: s.tarih_getir())
        elif sort_option == "Bütçe (Yüksek)":
            return sorted(trips, key=lambda s: s.toplam_butce(), reverse=True)
        elif sort_option == "Bütçe (Düşük)":
            return sorted(trips, key=lambda s: s.toplam_butce())
        elif sort_option == "Şehir":
            return sorted(trips, key=lambda s: s.gidis_yeri_getir())
        elif sort_option == "Son Eklenen":
            return sorted(trips, key=lambda s: s.seyahat_id_getir(), reverse=True)
        
        return trips

    def _load_trip_image(self, trip_name: str) -> tk.PhotoImage | None:
        """Seyahat görselini yükle."""
        try:
            assets_path = Path(__file__).resolve().parent / "assets"
            image_path = assets_path / f"{trip_name}.png"
            
            if image_path.exists():
                img = Image.open(image_path)
                img = img.resize((140, 100), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.photo_images.append(photo)
                return photo
        except Exception:
            pass
        
        return None
        
        for seyahat in seyahatler:
            self._create_trip_list_card(self.cards_frame, seyahat)

    def _create_trip_list_card(self, parent, seyahat):
        """Liste sayfası için geliştirilmiş seyahat kartı - otel görseli ile."""
        card_frame = tk.Frame(parent, bg="#1A1F2E", relief="flat", bd=0)
        card_frame.pack(fill="x", pady=(0, 12), padx=0)
        self.trip_cards.append(card_frame)
        
        # Top accent
        accent = tk.Frame(card_frame, bg="#D4AF37", height=4)
        accent.pack(fill="x")
        
        # Content
        content = tk.Frame(card_frame, bg="#1A1F2E")
        content.pack(fill="x", padx=16, pady=12)
        
        # Sol taraf - Otel görsel
        left_frame = tk.Frame(content, bg="#1A1F2E")
        left_frame.pack(side="left", padx=(0, 16))
        
        photo = self._load_trip_image(seyahat.konaklama_getir().otel_adi_getir())
        if photo:
            img_label = tk.Label(left_frame, image=photo, bg="#1A1F2E", bd=0)
            img_label.image = photo
            img_label.pack()
        else:
            # Fallback placeholder
            placeholder = tk.Frame(left_frame, bg="#2A3F5F", width=140, height=100)
            placeholder.pack()
            tk.Label(
                placeholder,
                text="🏨",
                bg="#2A3F5F",
                fg="#D4AF37",
                font=("Segoe UI", 32),
            ).pack(expand=True)
        
        # Orta taraf - Bilgiler
        middle_frame = tk.Frame(content, bg="#1A1F2E")
        middle_frame.pack(side="left", fill="both", expand=True, padx=0)
        
        # Status badge
        status = self._get_trip_status(seyahat)
        badge_color, badge_emoji, badge_text = status
        
        badge_frame = tk.Frame(middle_frame, bg=badge_color)
        badge_frame.pack(anchor="w", pady=(0, 6))
        
        badge_label = tk.Label(
            badge_frame,
            text=f"{badge_emoji} {badge_text}",
            fg="white",
            bg=badge_color,
            font=("Segoe UI", 9, "bold"),
            padx=8,
            pady=3
        )
        badge_label.pack()
        
        # Başlık
        title_frame = tk.Frame(middle_frame, bg="#1A1F2E")
        title_frame.pack(fill="x", pady=(0, 8))
        
        tk.Label(
            title_frame,
            text=seyahat.gidis_yeri_getir(),
            fg="#FFFFFF",
            bg="#1A1F2E",
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w")
        
        # Detaylar grid
        details_frame = tk.Frame(middle_frame, bg="#1A1F2E")
        details_frame.pack(fill="x", pady=(0, 8))
        
        # İlk satır
        row1 = tk.Frame(details_frame, bg="#1A1F2E")
        row1.pack(fill="x", pady=(0, 6))
        
        tk.Label(
            row1,
            text=f"📅 {seyahat.tarih_getir()}",
            fg="#B0B0B0",
            bg="#1A1F2E",
            font=("Segoe UI", 10)
        ).pack(side="left", padx=(0, 20))
        
        tk.Label(
            row1,
            text=f"🏨 {seyahat.konaklama_getir().otel_adi_getir()}",
            fg="#B0B0B0",
            bg="#1A1F2E",
            font=("Segoe UI", 10)
        ).pack(side="left", padx=(0, 20))
        
        tk.Label(
            row1,
            text=f"🌙 {seyahat.konaklama_getir().gece_sayisi_getir()} gece",
            fg="#B0B0B0",
            bg="#1A1F2E",
            font=("Segoe UI", 10)
        ).pack(side="left")
        
        # İkinci satır
        row2 = tk.Frame(details_frame, bg="#1A1F2E")
        row2.pack(fill="x")
        
        activities_count = len(seyahat.plan_getir().aktiviteler_getir())
        tk.Label(
            row2,
            text=f"🎭 {activities_count} aktivite" if activities_count > 0 else "🎭 Aktivite yok",
            fg="#B0B0B0",
            bg="#1A1F2E",
            font=("Segoe UI", 10)
        ).pack(side="left", padx=(0, 20))
        
        tk.Label(
            row2,
            text=f"✈️ {seyahat.ulasim_tipi_getir()}" if seyahat.ulasim_tipi_getir() else "✈️ Ulaşım belirtilmedi",
            fg="#B0B0B0",
            bg="#1A1F2E",
            font=("Segoe UI", 10)
        ).pack(side="left")
        
        # Sağ taraf - Bütçe ve aksiyonlar
        right_frame = tk.Frame(content, bg="#1A1F2E")
        right_frame.pack(side="right", padx=(16, 0))
        right_frame.grid_columnconfigure(0, weight=0)
        
        # Bütçe
        tk.Label(
            right_frame,
            text=f"₺{seyahat.toplam_butce():,.0f}",
            fg="#D4AF37",
            bg="#1A1F2E",
            font=("Segoe UI", 16, "bold")
        ).grid(row=0, column=0, sticky="ne", pady=(0, 8))
        
        # Butonlar
        action_frame = tk.Frame(right_frame, bg="#1A1F2E")
        action_frame.grid(row=1, column=0, sticky="e")
        
        view_btn = tk.Button(
            action_frame,
            text="Ayrıntılar",
            bg="#D4AF37",
            fg="#0F1419",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            command=lambda: self.app.show_trip_detail(seyahat.seyahat_id_getir())
        )
        view_btn.pack(side="left", padx=(0, 6))
        
        edit_btn = tk.Button(
            action_frame,
            text="Düzenle",
            bg="#40B0A6",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            command=lambda: self.app.show_trip_form(seyahat.seyahat_id_getir())
        )
        edit_btn.pack(side="left", padx=(0, 6))
        
        delete_btn = tk.Button(
            action_frame,
            text="Sil",
            bg="#E74C3C",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            command=lambda: self._delete_trip(seyahat.seyahat_id_getir())
        )
        delete_btn.pack(side="left")
        
        # Hover effects
        def on_enter(event):
            card_frame.configure(bg="#2A3F5F")
            content.configure(bg="#2A3F5F")
            left_frame.configure(bg="#2A3F5F")
            middle_frame.configure(bg="#2A3F5F")
            title_frame.configure(bg="#2A3F5F")
            details_frame.configure(bg="#2A3F5F")
            row1.configure(bg="#2A3F5F")
            row2.configure(bg="#2A3F5F")
            right_frame.configure(bg="#2A3F5F")
            action_frame.configure(bg="#2A3F5F")
            
        def on_leave(event):
            card_frame.configure(bg="#1A1F2E")
            content.configure(bg="#1A1F2E")
            left_frame.configure(bg="#1A1F2E")
            middle_frame.configure(bg="#1A1F2E")
            title_frame.configure(bg="#1A1F2E")
            details_frame.configure(bg="#1A1F2E")
            row1.configure(bg="#1A1F2E")
            row2.configure(bg="#1A1F2E")
            right_frame.configure(bg="#1A1F2E")
            action_frame.configure(bg="#1A1F2E")
        
        for widget in [card_frame, content, left_frame, middle_frame, title_frame, details_frame, row1, row2, right_frame, action_frame]:
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)

    def _get_trip_status(self, seyahat):
        """Seyahat durumunu belirle."""
        durum = seyahat.durum_getir()
        
        if durum == "Gecmis":
            return "#6C757D", "✔️", "Tamamlandı"
        elif durum == "Yaklasan":
            return "#D4AF37", "🟡", "Yaklaşıyor"
        else:
            return "#40B0A6", "🔵", "Planlandı"

    def filtrele(self) -> None:
        durum = self.status_var.get()
        arama = self.search_var.get()

        seyahatler = self.app.seyahat_manager.duruma_gore_filtrele(durum)
        if arama.strip():
            ids = {item.seyahat_id_getir() for item in self.app.seyahat_manager.ara(arama)}
            seyahatler = [item for item in seyahatler if item.seyahat_id_getir() in ids]

        self.tabloyu_doldur(seyahatler)

    def temizle(self) -> None:
        self.search_var.set("")
        self.status_var.set("Tümü")
        self.sort_var.set("Tarih")
        self.tabloyu_doldur(self.app.seyahat_manager.tum_seyahatler())

    def _delete_trip(self, trip_id: int) -> None:
        """Seyahat silme."""
        if messagebox.askyesno("Silme Onayı", "Bu seyahatı silmek istediğinize emin misiniz?"):
            self.app.seyahat_manager.seyahat_sil(trip_id)
            self.app.refresh_services()
            self.tabloyu_doldur(self.app.seyahat_manager.tum_seyahatler())
            messagebox.showinfo("Başarılı", "Seyahat silindi.")
