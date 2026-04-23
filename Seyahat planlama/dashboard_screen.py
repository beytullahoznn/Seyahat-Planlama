from tkinter import ttk
import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk, ImageDraw
import math

from base_screen import BaseScreen


class DashboardScreen(BaseScreen):
    def build(self) -> None:
        self.create_header(
            "✈️ Voyago Premium Dashboard",
            "Lüks seyahat deneyiminizi yönetin, mükemmel planlar oluşturun ve her ayrıntıyı kontrol edin.",
        )
        self.create_navbar()

        stats = self.app.analytics_service.istatistikler()

        # Premium stats grid with enhanced styling
        stats_grid = ttk.Frame(self, style="Page.TFrame")
        stats_grid.pack(fill="x", pady=(0, 40), padx=20)
        for index in range(4):
            stats_grid.columnconfigure(index, weight=1)

        # Card 1: Total trips with progress bar - İyileştirilmiş
        self._create_stat_card_with_progress(stats_grid, 0, "🌍 Toplam Seyahat", stats["toplam_seyahat"], "#D4AF37")
        
        # Card 2: Upcoming trips - İyileştirilmiş
        self._create_stat_card(stats_grid, 1, "📅 Yaklaşan Plan", stats["yaklasan_seyahat"], "#40B0A6")
        
        # Card 3: Budget with donut chart - İyileştirilmiş
        self._create_stat_card_with_chart(stats_grid, 2, "💰 Toplam Bütçe", stats["toplam_butce"], "#E74C3C")
        
        # Card 4: Today's reminders with preview - İyileştirilmiş
        self._create_stat_card_with_reminders(stats_grid, 3, "🔔 Bugün Hatırlatma", stats["bugunku_hatirlatma"], "#2ECC71")

        # Main content with premium scrollable areas
        content = ttk.Frame(self, style="Page.TFrame")
        content.pack(fill="both", expand=True, pady=(20, 0), padx=20)
        content.columnconfigure(0, weight=2)
        content.columnconfigure(1, weight=1)

        # Left panel - Upcoming trips - Daha modern tasarım
        left_card = self.create_card(content, padding=0)
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        
        # Premium header with gradient effect
        left_header = tk.Frame(left_card, bg="#2A3F5F", height=70)
        left_header.pack(fill="x")
        left_header.pack_propagate(False)
        
        header_content = ttk.Frame(left_header, style="Card.TFrame", padding=(24, 20, 24, 20))
        header_content.pack(fill="both", expand=True)
        ttk.Label(header_content, text="📌 Yaklaşan Seyahatler", style="CardTitle.TLabel", foreground="#D4AF37").pack(anchor="w")
        ttk.Label(header_content, text="Sonraki planlanmış lüks deneyimleriniz", style="Muted.TLabel").pack(anchor="w", pady=(6, 0))

        # Scrollable container for left panel
        left_scroll_container = ttk.Frame(left_card, style="Card.TFrame")
        left_scroll_container.pack(fill="both", expand=True, padx=0, pady=0)
        
        left_scroll = self._create_scrollable_frame(left_scroll_container)
        
        next_trips = self.app.analytics_service.siradaki_seyahatler()
        if not next_trips:
            empty_label = ttk.Label(left_scroll, text="Yaklaşan bir seyahat bulunmuyor. Yeni bir seyahat planlayın!", style="CardBody.TLabel")
            empty_label.pack(anchor="w", pady=30, padx=20)
        else:
            for seyahat in next_trips:
                self._create_trip_card_with_image(left_scroll, seyahat)

        # Right panel - Premium trips - Daha modern tasarım
        right_card = self.create_card(content, padding=0)
        right_card.grid(row=0, column=1, sticky="nsew")
        
        # Premium header
        right_header = tk.Frame(right_card, bg="#2A3F5F", height=70)
        right_header.pack(fill="x")
        right_header.pack_propagate(False)
        
        header_content2 = ttk.Frame(right_header, style="Card.TFrame", padding=(24, 20, 24, 20))
        header_content2.pack(fill="both", expand=True)
        ttk.Label(header_content2, text="💎 Premium Seyahatlar", style="CardTitle.TLabel", foreground="#D4AF37").pack(anchor="w")
        ttk.Label(header_content2, text="En yüksek bütçeliler", style="Muted.TLabel").pack(anchor="w", pady=(6, 0))

        # Scrollable container for right panel
        right_scroll_container = ttk.Frame(right_card, style="Card.TFrame")
        right_scroll_container.pack(fill="both", expand=True, padx=0, pady=0)
        
        right_scroll = self._create_scrollable_frame(right_scroll_container)

        expensive = self.app.analytics_service.en_pahali_seyahatler()
        if not expensive:
            empty_label2 = ttk.Label(right_scroll, text="Bütçe analizi için veri yok.", style="CardBody.TLabel")
            empty_label2.pack(anchor="w", pady=30, padx=20)
        else:
            for seyahat in expensive:
                self._create_expensive_trip_card(right_scroll, seyahat)

        # Premium footer - Geliştirilmiş tasarım
        footer = ttk.Frame(self, style="Page.TFrame")
        footer.pack(fill="x", pady=(30, 25), padx=20)
        ttk.Button(footer, text="+ Yeni Seyahat Ekle", style="Primary.TButton", command=self.app.show_trip_form).pack(side="left", padx=(0, 12))
        ttk.Button(footer, text="📋 Tüm Seyahatlar", style="Secondary.TButton", command=self.app.show_trip_list).pack(side="left", padx=(0, 12))
        ttk.Button(footer, text="🔔 Hatırlatmalar", style="Ghost.TButton", command=self.app.show_reminders).pack(side="left")

    def _create_scrollable_frame(self, parent):
        """Premium scroll özelliğine sahip bir container oluşturur"""
        # Canvas ile scroll
        canvas = tk.Canvas(parent, bg="#1A1F2E", highlightthickness=0)
        canvas.pack(side="left", fill="both", expand=True)
        
        # İçerik frame
        scrollable_frame = tk.Frame(canvas, bg="#1A1F2E")
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        
        # Scroll region güncellemesi
        def _on_frame_configure(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        scrollable_frame.bind("<Configure>", _on_frame_configure)
        
        # Mouse wheel scroll - düzeltilmiş versiyon
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<MouseWheel>", _on_mousewheel)
        scrollable_frame.bind("<MouseWheel>", _on_mousewheel)
        
        return scrollable_frame

    def _create_trip_card_with_image(self, parent, seyahat):
        """Netflix tarzı interaktif seyahat kartı - İyileştirilmiş"""
        # Ana card container
        card_frame = tk.Frame(parent, bg="#1A1F2E", relief="flat", bd=0, highlightthickness=0)
        card_frame.pack(fill="x", pady=(0, 16), padx=(16, 16))
        
        # Card wrapper (hover effect için)
        wrapper = tk.Frame(card_frame, bg="#1A1F2E", relief="flat", bd=0, highlightthickness=0)
        wrapper.pack(fill="x")
        
        # Top border accent - kalın ve görkemli
        accent_bar = tk.Frame(wrapper, bg="#D4AF37", height=5)
        accent_bar.pack(fill="x")
        
        # Main content frame
        content = tk.Frame(wrapper, bg="#1A1F2E", padx=0, pady=0)
        content.pack(fill="x")
        content.columnconfigure(0, weight=1)
        content.columnconfigure(1, weight=0)
        
        # IMAGE + OVERLAY (LEFT)
        image_container = tk.Frame(content, bg="#1A1F2E", height=130, width=150)
        image_container.grid(row=0, column=1, sticky="ne", padx=16, pady=16)
        image_container.pack_propagate(False)
        
        # Resim
        photo = self._load_trip_image(seyahat.gorsel_yolu_getir())
        img_label = tk.Label(image_container, image=photo, bg="#1A1F2E")
        img_label.pack(fill="both", expand=True)
        img_label.image = photo
        
        # INFO SECTION (LEFT)
        info_frame = tk.Frame(content, bg="#1A1F2E", padx=0, pady=0)
        info_frame.grid(row=0, column=0, sticky="ew", padx=16, pady=16)
        
        # Status badge - Geliştirilmiş
        status = self._get_trip_status(seyahat)
        badge_color, badge_emoji, badge_text = status
        
        badge_frame = tk.Frame(info_frame, bg=badge_color, relief="flat", bd=0)
        badge_frame.pack(anchor="w", pady=(0, 10))
        
        badge_label = tk.Label(
            badge_frame,
            text=f"{badge_emoji} {badge_text}",
            fg="white",
            bg=badge_color,
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=5
        )
        badge_label.pack()
        
        # Destination title
        title = tk.Label(
            info_frame,
            text=seyahat.gidis_yeri_getir(),
            fg="#FFFFFF",
            bg="#1A1F2E",
            font=("Segoe UI", 16, "bold"),
            justify="left",
            wraplength=280
        )
        title.pack(anchor="w", pady=(0, 10))
        
        # Info text
        info_text = f"📅 {seyahat.tarih_getir()} • ⏳ {seyahat.kalan_gun()} gün kaldı"
        info_label = tk.Label(
            info_frame,
            text=info_text,
            fg="#B0B0B0",
            bg="#1A1F2E",
            font=("Segoe UI", 10)
        )
        info_label.pack(anchor="w", pady=(0, 10))
        
        # Budget - Daha belirgin
        budget_label = tk.Label(
            info_frame,
            text=f"💰 ₺{seyahat.toplam_butce():,.0f}",
            fg="#D4AF37",
            bg="#1A1F2E",
            font=("Segoe UI", 15, "bold")
        )
        budget_label.pack(anchor="w", pady=(0, 14))
        
        # Detail button (Netflix style) - Daha çekici
        btn_frame = tk.Frame(info_frame, bg="#1A1F2E")
        btn_frame.pack(anchor="w", fill="x")
        
        detail_btn = tk.Button(
            btn_frame,
            text="→ Detayları Gör",
            bg="#D4AF37",
            fg="#0F1419",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            bd=0,
            padx=16,
            pady=8,
            cursor="hand2",
            command=lambda: self.app.show_trip_detail(seyahat.seyahat_id_getir()),
            activebackground="#FFF700",
            activeforeground="#0F1419"
        )
        detail_btn.pack(anchor="w", fill="x")
        
        # Hover effects - Daha yumuşak geçişler
        def on_enter(event):
            card_frame.configure(bg="#252E3E")
            wrapper.configure(bg="#252E3E")
            content.configure(bg="#252E3E")
            image_container.configure(bg="#252E3E")
            info_frame.configure(bg="#252E3E")
            btn_frame.configure(bg="#252E3E")
            title.configure(bg="#252E3E")
            info_label.configure(bg="#252E3E")
            budget_label.configure(bg="#252E3E")
            badge_frame.configure(bg="#252E3E")
            detail_btn.configure(bg="#FFF700", fg="#0F1419")
            accent_bar.configure(bg="#FFD700")
        
        def on_leave(event):
            card_frame.configure(bg="#1A1F2E")
            wrapper.configure(bg="#1A1F2E")
            content.configure(bg="#1A1F2E")
            image_container.configure(bg="#1A1F2E")
            info_frame.configure(bg="#1A1F2E")
            btn_frame.configure(bg="#1A1F2E")
            title.configure(bg="#1A1F2E")
            info_label.configure(bg="#1A1F2E")
            budget_label.configure(bg="#1A1F2E")
            badge_frame.configure(bg="#1A1F2E")
            detail_btn.configure(bg="#D4AF37", fg="#0F1419")
            accent_bar.configure(bg="#D4AF37")
        
        # Bind hover events
        for widget in [card_frame, wrapper, content, image_container, info_frame, title, info_label, budget_label, badge_frame, detail_btn]:
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)

    def _create_expensive_trip_card(self, parent, seyahat):
        """Netflix tarzı premium seyahat kartı - İyileştirilmiş"""
        # Ana card container
        card_frame = tk.Frame(parent, bg="#1A1F2E", relief="flat", bd=0, highlightthickness=0)
        card_frame.pack(fill="x", pady=(0, 16), padx=(16, 16))
        
        # Card wrapper
        wrapper = tk.Frame(card_frame, bg="#1A1F2E", relief="flat", bd=0, highlightthickness=0)
        wrapper.pack(fill="x")
        
        # Top border accent - Premium rengi
        accent_bar = tk.Frame(wrapper, bg="#D4AF37", height=5)
        accent_bar.pack(fill="x")
        
        # Main content frame
        content = tk.Frame(wrapper, bg="#1A1F2E", padx=0, pady=0)
        content.pack(fill="x")
        content.columnconfigure(0, weight=1)
        content.columnconfigure(1, weight=0)
        
        # IMAGE (RIGHT)
        image_container = tk.Frame(content, bg="#1A1F2E", height=110, width=150)
        image_container.grid(row=0, column=1, sticky="ne", padx=16, pady=16)
        image_container.pack_propagate(False)
        
        photo = self._load_trip_image(seyahat.gorsel_yolu_getir())
        img_label = tk.Label(image_container, image=photo, bg="#1A1F2E")
        img_label.pack(fill="both", expand=True)
        img_label.image = photo
        
        # INFO SECTION (LEFT)
        info_frame = tk.Frame(content, bg="#1A1F2E", padx=0, pady=0)
        info_frame.grid(row=0, column=0, sticky="ew", padx=16, pady=16)
        
        # Status badge - Geliştirilmiş
        status = self._get_trip_status(seyahat)
        badge_color, badge_emoji, badge_text = status
        
        badge_frame = tk.Frame(info_frame, bg=badge_color, relief="flat", bd=0)
        badge_frame.pack(anchor="w", pady=(0, 8))
        
        badge_label = tk.Label(
            badge_frame,
            text=f"{badge_emoji} {badge_text}",
            fg="white",
            bg=badge_color,
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=5
        )
        badge_label.pack()
        
        # Destination title
        title = tk.Label(
            info_frame,
            text=seyahat.gidis_yeri_getir(),
            fg="#FFFFFF",
            bg="#1A1F2E",
            font=("Segoe UI", 15, "bold")
        )
        title.pack(anchor="w", pady=(0, 6))
        
        # Hotel name - Daha belirgin
        hotel_name = seyahat.konaklama_getir().otel_adi_getir()
        hotel_label = tk.Label(
            info_frame,
            text=f"🏨 {hotel_name}",
            fg="#B0B0B0",
            bg="#1A1F2E",
            font=("Segoe UI", 10)
        )
        hotel_label.pack(anchor="w", pady=(0, 10))
        
        # Budget (Premium style) - Daha görkemli
        budget_label = tk.Label(
            info_frame,
            text=f"💎 ₺{seyahat.toplam_butce():,.0f}",
            fg="#D4AF37",
            bg="#1A1F2E",
            font=("Segoe UI", 15, "bold")
        )
        budget_label.pack(anchor="w", pady=(0, 12))
        
        # Premium badge (if budget > 150000) - Görkemli tasarım
        if seyahat.toplam_butce() > 150000:
            premium_frame = tk.Frame(info_frame, bg="#D4AF37", relief="flat", bd=0)
            premium_frame.pack(anchor="w", pady=(0, 10))
            
            premium_label = tk.Label(
                premium_frame,
                text="✨ Premium Travel Package",
                fg="#0F1419",
                bg="#D4AF37",
                font=("Segoe UI", 9, "bold"),
                padx=10,
                pady=4
            )
            premium_label.pack()
        
        # Detail button - Geliştirilmiş
        detail_btn = tk.Button(
            info_frame,
            text="→ Detayları Gör",
            bg="#D4AF37",
            fg="#0F1419",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            command=lambda: self.app.show_trip_detail(seyahat.seyahat_id_getir()),
            activebackground="#FFF700",
            activeforeground="#0F1419"
        )
        detail_btn.pack(anchor="w", fill="x")
        
        # Hover effects - Yumuşak geçişler
        def on_enter(event):
            card_frame.configure(bg="#252E3E")
            wrapper.configure(bg="#252E3E")
            content.configure(bg="#252E3E")
            image_container.configure(bg="#252E3E")
            info_frame.configure(bg="#252E3E")
            title.configure(bg="#252E3E")
            hotel_label.configure(bg="#252E3E")
            budget_label.configure(bg="#252E3E")
            badge_frame.configure(bg="#252E3E")
            detail_btn.configure(bg="#FFF700", fg="#0F1419")
            accent_bar.configure(bg="#FFD700")
        
        def on_leave(event):
            card_frame.configure(bg="#1A1F2E")
            wrapper.configure(bg="#1A1F2E")
            content.configure(bg="#1A1F2E")
            image_container.configure(bg="#1A1F2E")
            info_frame.configure(bg="#1A1F2E")
            title.configure(bg="#1A1F2E")
            hotel_label.configure(bg="#1A1F2E")
            budget_label.configure(bg="#1A1F2E")
            badge_frame.configure(bg="#1A1F2E")
            detail_btn.configure(bg="#D4AF37", fg="#0F1419")
            accent_bar.configure(bg="#D4AF37")
        
        for widget in [card_frame, wrapper, content, image_container, info_frame, title, hotel_label, budget_label, badge_frame, detail_btn]:
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
        # Detail button
        detail_btn = tk.Button(
            info_frame,
            text="→ Detayları Gör",
            bg="#D4AF37",
            fg="#0F1419",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            command=lambda: self.app.show_trip_detail(seyahat.seyahat_id_getir())
        )
        detail_btn.pack(anchor="w", fill="x")
        
        # Premium badge (if budget > 150000)
        if seyahat.toplam_butce() > 150000:
            premium_frame = tk.Frame(info_frame, bg="#D4AF37", relief="flat", bd=0)
            premium_frame.pack(anchor="w", pady=(0, 6))
            
            premium_label = tk.Label(
                premium_frame,
                text="💎 Premium Travel",
                fg="#0F1419",
                bg="#D4AF37",
                font=("Segoe UI", 8, "bold"),
                padx=8,
                pady=3
            )
            premium_label.pack()
        
        # Destination title
        title = tk.Label(
            info_frame,
            text=seyahat.gidis_yeri_getir(),
            fg="#FFFFFF",
            bg="#1A1F2E",
            font=("Segoe UI", 14, "bold")
        )
        title.pack(anchor="w", pady=(0, 4))
        
        # Hotel name
        hotel_name = seyahat.konaklama_getir().otel_adi_getir()
        hotel_label = tk.Label(
            info_frame,
            text=f"🏨 {hotel_name}",
            fg="#B0B0B0",
            bg="#1A1F2E",
            font=("Segoe UI", 10)
        )
        hotel_label.pack(anchor="w", pady=(0, 8))
        
        # Budget (Premium style)
        budget_label = tk.Label(
            info_frame,
            text=f"💎 ₺{seyahat.toplam_butce():,.0f}",
            fg="#D4AF37",
            bg="#1A1F2E",
            font=("Segoe UI", 13, "bold")
        )
        budget_label.pack(anchor="w", pady=(0, 12))
        
        # Detail button
        detail_btn = tk.Button(
            info_frame,
            text="→ Detayları Gör",
            bg="#D4AF37",
            fg="#0F1419",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            command=lambda: self.app.show_trip_detail(seyahat.seyahat_id_getir())
        )
        detail_btn.pack(anchor="w", fill="x")
        
        # Hover effects
        def on_enter(event):
            card_frame.configure(bg="#2A3F5F")
            wrapper.configure(bg="#2A3F5F")
            content.configure(bg="#2A3F5F")
            image_container.configure(bg="#2A3F5F")
            info_frame.configure(bg="#2A3F5F")
            title.configure(bg="#2A3F5F")
            hotel_label.configure(bg="#2A3F5F")
            budget_label.configure(bg="#2A3F5F")
            detail_btn.configure(bg="#FFF700", fg="#0F1419")
        
        def on_leave(event):
            card_frame.configure(bg="#1A1F2E")
            wrapper.configure(bg="#1A1F2E")
            content.configure(bg="#1A1F2E")
            image_container.configure(bg="#1A1F2E")
            info_frame.configure(bg="#1A1F2E")
            title.configure(bg="#1A1F2E")
            hotel_label.configure(bg="#1A1F2E")
            budget_label.configure(bg="#1A1F2E")
        
        for widget in [card_frame, wrapper, content, image_container, info_frame, title, hotel_label, budget_label, badge_frame]:
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)

    def _load_small_image(self, image_path):
        """Premium küçük boyutta resim yükler (140x100)"""
        size = (140, 100)
        
        if image_path:
            full_path = Path(image_path)
            if not full_path.is_absolute():
                full_path = Path(__file__).resolve().parent / image_path
            
            if full_path.exists():
                try:
                    image = Image.open(full_path)
                    image = image.resize(size, Image.Resampling.LANCZOS)
                    return ImageTk.PhotoImage(image)
                except Exception:
                    pass
        
        # Premium fallback placeholder
        image = Image.new("RGB", size, color="#2A3F5F")
        draw = ImageDraw.Draw(image)
        # Rounded rectangle border with luxury gold
        draw.rounded_rectangle((2, 2, 138, 98), radius=12, fill="#1A1F2E", outline="#D4AF37", width=3)
        # Add text
        draw.text((size[0]//2, size[1]//2), "🏨", fill="#D4AF37", anchor="mm")
        return ImageTk.PhotoImage(image)

    def _create_stat_card(self, parent, col, label, value, color):
        """Basit stat kartı - İyileştirilmiş"""
        card = self.create_card(parent, padding=0)
        card.grid(row=0, column=col, padx=8, sticky="nsew")
        
        # Top border - daha kalın ve göz alıcı
        accent = tk.Frame(card, bg=color, height=6)
        accent.pack(fill="x")
        
        content = ttk.Frame(card, style="Card.TFrame", padding=24)
        content.pack(fill="both", expand=True)
        
        ttk.Label(content, text=label, style="Muted.TLabel").pack(anchor="w", pady=(0, 12))
        
        # Value daha büyük ve görkemli
        value_label = ttk.Label(content, text=str(value), style="Stat.TLabel")
        value_label.pack(anchor="w", pady=(0, 8))
        
        # Mini progress indicator
        progress_frame = tk.Frame(content, bg="#2A3F5F", height=3)
        progress_frame.pack(fill="x", pady=(8, 0))
        progress_bar = tk.Frame(progress_frame, bg=color, height=3)
        progress_bar.pack(side="left", fill="y")
        progress_bar.winfo_width = lambda: int((min(value, 12) / 12) * 150)

    def _create_stat_card_with_progress(self, parent, col, label, value, color):
        """Progress bar ile stat kartı - İyileştirilmiş"""
        card = self.create_card(parent, padding=0)
        card.grid(row=0, column=col, padx=8, sticky="nsew")
        
        # Top border - daha kalın
        accent = tk.Frame(card, bg=color, height=6)
        accent.pack(fill="x")
        
        content = ttk.Frame(card, style="Card.TFrame", padding=24)
        content.pack(fill="both", expand=True)
        
        ttk.Label(content, text=label, style="Muted.TLabel").pack(anchor="w", pady=(0, 12))
        
        # Value daha büyük
        value_label = ttk.Label(content, text=str(value), style="Stat.TLabel")
        value_label.pack(anchor="w", pady=(0, 14))
        
        # Progress bar - maksimum 12 seyahat için
        max_trips = 12
        progress = min(100, (value / max_trips) * 100)
        
        # İyileştirilmiş progress bar
        progress_bg = tk.Frame(content, bg="#2A3F5F", height=8)
        progress_bg.pack(fill="x", pady=(0, 8))
        progress_bar = tk.Frame(progress_bg, bg=color, height=8)
        progress_bar.pack(side="left", fill="y")
        progress_bar.winfo_width = lambda: int((progress / 100) * 200)
        progress_bg.configure(width=int((progress / 100) * 180))
        
        # Yüzde göstergesi
        percent_label = ttk.Label(content, text=f"{int(progress)}% dolu", style="Muted.TLabel")
        percent_label.pack(anchor="w", pady=(0, 0))

    def _create_stat_card_with_chart(self, parent, col, label, value, color):
        """Donut chart ile bütçe kartı - İyileştirilmiş"""
        card = self.create_card(parent, padding=0)
        card.grid(row=0, column=col, padx=8, sticky="nsew")
        
        # Top border
        accent = tk.Frame(card, bg=color, height=6)
        accent.pack(fill="x")
        
        content = ttk.Frame(card, style="Card.TFrame", padding=24)
        content.pack(fill="both", expand=True)
        
        ttk.Label(content, text=label, style="Muted.TLabel").pack(anchor="w", pady=(0, 12))
        
        # Value daha büyük
        value_label = ttk.Label(content, text=f"₺{value:,.0f}", style="Stat.TLabel")
        value_label.pack(anchor="w", pady=(0, 12))
        
        # Mini donut chart - geliştirilmiş
        chart_img = self._load_mini_donut_chart(value, color)
        chart_label = ttk.Label(content, image=chart_img, style="CardBody.TLabel")
        chart_label.image = chart_img
        chart_label.pack(anchor="w", pady=(4, 0))

    def _create_stat_card_with_reminders(self, parent, col, label, value, color):
        """Bugünkü hatırlatmalar preview - İyileştirilmiş"""
        card = self.create_card(parent, padding=0)
        card.grid(row=0, column=col, padx=8, sticky="nsew")
        
        # Top border
        accent = tk.Frame(card, bg=color, height=6)
        accent.pack(fill="x")
        
        content = ttk.Frame(card, style="Card.TFrame", padding=24)
        content.pack(fill="both", expand=True)
        
        ttk.Label(content, text=label, style="Muted.TLabel").pack(anchor="w", pady=(0, 12))
        
        # Value daha büyük
        value_label = ttk.Label(content, text=str(value), style="Stat.TLabel")
        value_label.pack(anchor="w", pady=(0, 12))
        
        # Today's reminders preview - geliştirilmiş
        today_reminders = self.app.reminder_service.bugun_hatirlat()
        if today_reminders:
            preview_text = f"📌 {len(today_reminders)} etkinlik bugün"
            ttk.Label(content, text=preview_text, style="Muted.TLabel", foreground="#40B0A6").pack(anchor="w", pady=(4, 0))
        else:
            preview_text = "✓ Hiç bekleyen olay yok"
            ttk.Label(content, text=preview_text, style="Muted.TLabel", foreground="#2ECC71").pack(anchor="w", pady=(4, 0))

    def _load_mini_donut_chart(self, total_budget, color):
        """Mini donut chart resmi oluştur - İyileştirilmiş"""
        size = 100
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Hesapla: maksimum bütçe 500000
        percentage = min(100, (total_budget / 500000) * 100)
        
        # Outer circle - kalın ve görkemli
        draw.ellipse([8, 8, size-8, size-8], outline=color, width=10, fill="#1A1F2E")
        
        # Inner circle (donut hole)
        draw.ellipse([28, 28, size-28, size-28], fill="#1A1F2E", outline="#1A1F2E")
        
        # Add percentage text - daha büyük
        text = f"{int(percentage)}%"
        draw.text((size//2, size//2), text, fill=color, anchor="mm")
        
        return ImageTk.PhotoImage(img)

    def _get_trip_status(self, seyahat):
        """Seyahat durumunu belirle ve rengini döndür"""
        kalan_gun = seyahat.kalan_gun()
        
        if kalan_gun < 0:
            return "#6C757D", "✔️", "Tamamlandı"  # Gri
        elif kalan_gun == 0:
            return "#D4AF37", "🟡", "Yaklaşıyor"  # Sarı
        elif kalan_gun <= 14:
            return "#D4AF37", "🟡", "Yaklaşıyor"  # Sarı
        elif kalan_gun <= 30:
            return "#40B0A6", "🔵", "Planlandı"  # Turkuaz
        else:
            return "#40B0A6", "🔵", "Planlandı"  # Turkuaz

    def _load_trip_image(self, image_path):
        """Trip kartı için resim yükle (150x130) - İyileştirilmiş"""
        size = (150, 130)
        
        if image_path:
            full_path = Path(image_path)
            if not full_path.is_absolute():
                full_path = Path(__file__).resolve().parent / image_path
            
            if full_path.exists():
                try:
                    image = Image.open(full_path)
                    image = image.resize(size, Image.Resampling.LANCZOS)
                    return ImageTk.PhotoImage(image)
                except Exception:
                    pass
        
        # Premium fallback placeholder - daha güzel tasarım
        image = Image.new("RGB", size, color="#2A3F5F")
        draw = ImageDraw.Draw(image)
        # Rounded rectangle border with luxury gold
        draw.rounded_rectangle((3, 3, size[0]-3, size[1]-3), radius=12, fill="#1A1F2E", outline="#D4AF37", width=3)
        # Add text
        draw.text((size[0]//2, size[1]//2), "🏨", fill="#D4AF37", anchor="mm")
        return ImageTk.PhotoImage(image)
