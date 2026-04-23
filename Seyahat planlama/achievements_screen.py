import tkinter as tk
from tkinter import ttk
from base_screen import BaseScreen
from achievements_service import AchievementsService


class AchievementsScreen(BaseScreen):
    """Başarılar ve gamifikasyon sistemi ekranı."""

    def __init__(self, parent, app, **kwargs) -> None:
        self.achievements_service = AchievementsService(app.seyahat_manager)
        super().__init__(parent, app, **kwargs)

    def build(self) -> None:
        self.create_navbar()
        self.create_header("🏆 Başarılar", "Seyahat deneyimini takip et ve rozetleri aç")

        # Ana container - İki kolon layout
        main_container = tk.Frame(self, bg="#0F1419")
        main_container.pack(fill="both", expand=True, pady=(0, 20))

        # SOL KOLON - Ana içerik (scroll ile)
        left_container = tk.Frame(main_container, bg="#0F1419")
        left_container.pack(side="left", fill="both", expand=True, padx=(20, 10))

        # Canvas ve scrollbar - Sol taraf
        canvas = tk.Canvas(left_container, bg="#0F1419", highlightthickness=0)
        scrollable_frame = tk.Frame(canvas, bg="#0F1419")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=lambda f, l: None)  # Scrollbar gizlenmiş ama işlev aktif

        # Mouse wheel scroll
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        canvas.pack(side="left", fill="both", expand=True)

        # 1. Seviye ve XP Bölümü
        self._create_level_section(scrollable_frame)

        # 2. Rozetler Bölümü
        self._create_badges_section(scrollable_frame)

        # 3. Streak Bölümü
        self._create_streak_section(scrollable_frame)

        # 4. Milestones Bölümü - Sonraki Rozetler
        self._create_milestones_section(scrollable_frame)

        # 5. Recommendations Bölümü - Tavsiyeler
        self._create_recommendations_section(scrollable_frame)

        # 6. Advanced Stats Bölümü
        self._create_advanced_stats_section(scrollable_frame)

        # 7. İstatistikler Bölümü
        self._create_statistics_section(scrollable_frame)

        # SAĞ KOLON - Sidebar (Özet Panelleri)
        right_container = tk.Frame(main_container, bg="#0F1419", width=320)
        right_container.pack(side="right", fill="both", padx=(10, 20), pady=0)
        right_container.pack_propagate(False)

        # Sağ taraf scroll
        right_canvas = tk.Canvas(right_container, bg="#0F1419", highlightthickness=0)
        right_scrollable = tk.Frame(right_canvas, bg="#0F1419")

        right_scrollable.bind(
            "<Configure>",
            lambda e: right_canvas.configure(scrollregion=right_canvas.bbox("all"))
        )

        right_canvas.create_window((0, 0), window=right_scrollable, anchor="nw")
        right_canvas.configure(yscrollcommand=lambda f, l: None)  # Scrollbar gizlenmiş ama işlev aktif

        right_canvas.pack(side="left", fill="both", expand=True)

        # Sağ taraf içerikleri
        self._create_sidebar_summary(right_scrollable)
        self._create_sidebar_badges_overview(right_scrollable)
        self._create_sidebar_quick_stats(right_scrollable)

    def _create_level_section(self, parent) -> None:
        """Seviye ve XP gösterme bölümü."""
        section = tk.Frame(parent, bg="#0F1419")
        section.pack(fill="x", padx=0, pady=(0, 28))

        # Başlık
        title = tk.Label(
            section,
            text="📊 Seviye ve İlerleme",
            bg="#0F1419",
            fg="#D4AF37",
            font=("Segoe UI", 16, "bold"),
        )
        title.pack(anchor="w", pady=(0, 16))

        # Seviye kartı
        level_card = tk.Frame(section, bg="#1A1F2E", relief="flat", borderwidth=0)
        level_card.pack(fill="x", pady=(0, 12))

        # İçerik
        content_frame = tk.Frame(level_card, bg="#1A1F2E")
        content_frame.pack(fill="x", padx=24, pady=24)

        progress_info = self.achievements_service.get_xp_progress()
        current_level = progress_info["current_level"]
        level_name = self.achievements_service.get_level_name(current_level)

        # Sol taraf - Seviye gösterimi
        left_frame = tk.Frame(content_frame, bg="#1A1F2E")
        left_frame.pack(side="left", padx=(0, 32))

        level_display = tk.Label(
            left_frame,
            text=f"Seviye {current_level}",
            bg="#1A1F2E",
            fg="#D4AF37",
            font=("Segoe UI", 32, "bold"),
        )
        level_display.pack(anchor="w")

        level_name_label = tk.Label(
            left_frame,
            text=level_name,
            bg="#1A1F2E",
            fg="#40B0A6",
            font=("Segoe UI", 14, "bold"),
        )
        level_name_label.pack(anchor="w", pady=(4, 0))

        # Sağ taraf - XP progress
        right_frame = tk.Frame(content_frame, bg="#1A1F2E")
        right_frame.pack(side="left", fill="both", expand=True)

        xp_label = tk.Label(
            right_frame,
            text=f"XP: {progress_info['xp_in_level']}/{progress_info['xp_needed']}",
            bg="#1A1F2E",
            fg="#B0B0B0",
            font=("Segoe UI", 10),
        )
        xp_label.pack(anchor="w", pady=(0, 8))

        # Progress bar
        progress_percent = progress_info["progress_percentage"]
        progress_bg = tk.Frame(right_frame, bg="#2A3F5F", height=12, relief="flat")
        progress_bg.pack(fill="x", pady=(0, 8))

        progress_bar = tk.Frame(
            progress_bg,
            bg="#D4AF37",
            height=12,
            relief="flat"
        )
        progress_bar.pack(fill="both", side="left", expand=False)

        # Progress çerçevesi ayarla
        progress_bg.update()
        bar_width = int(progress_bg.winfo_width() * (progress_percent / 100))
        if bar_width > 0:
            progress_bar.config(width=bar_width)

        progress_text = tk.Label(
            right_frame,
            text=f"{progress_percent}% - Seviye {progress_info['next_level']}'ye kadar",
            bg="#1A1F2E",
            fg="#B0B0B0",
            font=("Segoe UI", 9),
        )
        progress_text.pack(anchor="w")

    def _create_badges_section(self, parent) -> None:
        """Rozetler grid bölümü."""
        section = tk.Frame(parent, bg="#0F1419")
        section.pack(fill="both", expand=True, padx=0, pady=(0, 28))

        # Başlık
        title_frame = tk.Frame(section, bg="#0F1419")
        title_frame.pack(fill="x", pady=(0, 16))

        title = tk.Label(
            title_frame,
            text="🎖️ Rozetler",
            bg="#0F1419",
            fg="#D4AF37",
            font=("Segoe UI", 16, "bold"),
        )
        title.pack(side="left")

        badge_count = self.achievements_service.get_badge_count()
        count_text = tk.Label(
            title_frame,
            text=f"{badge_count['unlocked']}/{badge_count['total']}",
            bg="#0F1419",
            fg="#40B0A6",
            font=("Segoe UI", 12, "bold"),
        )
        count_text.pack(side="left", padx=(12, 0))

        # Rozetler grid
        badges_grid = tk.Frame(section, bg="#0F1419")
        badges_grid.pack(fill="both", expand=True)

        all_badges = self.achievements_service.get_all_badges()
        unlocked_ids = {b.id for b in self.achievements_service.get_unlocked_badges()}

        # 3 sütun layout
        for idx, badge in enumerate(all_badges):
            row = idx // 3
            col = idx % 3

            self._create_badge_card(badges_grid, badge, badge.id in unlocked_ids, row, col)

    def _create_badge_card(self, parent, badge, is_unlocked: bool, row: int, col: int) -> None:
        """Tek bir rozet kartı oluştur."""
        # Container frame
        container = tk.Frame(parent, bg="#0F1419")
        container.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

        # Rozet kartı
        card = tk.Frame(container, bg="#1A1F2E", relief="flat", borderwidth=1)
        card.pack(fill="both", expand=True)

        # Opacity efekti için kilitli rozetler daha koyu
        if not is_unlocked:
            card.config(bg="#0F1419")

        # Hover efekti
        original_bg = card.cget("bg")

        def on_enter(event):
            if is_unlocked:
                card.config(bg="#2A3F5F", relief="raised", borderwidth=2)
            else:
                card.config(bg="#1A1F2E", relief="raised", borderwidth=2)

        def on_leave(event):
            card.config(bg=original_bg, relief="flat", borderwidth=1)

        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)

        # İçerik
        content = tk.Frame(card, bg=card.cget("bg"))
        content.pack(fill="both", expand=True, padx=16, pady=16)

        # Rarity rengi
        rarity_colors = {
            "common": "#B0B0B0",
            "rare": "#40B0A6",
            "epic": "#9B59B6",
            "legendary": "#D4AF37",
        }
        rarity_color = rarity_colors.get(badge.rarity, "#B0B0B0")

        # İkon
        icon_label = tk.Label(
            content,
            text=badge.icon,
            bg=card.cget("bg"),
            font=("Segoe UI", 32),
            fg=rarity_color if is_unlocked else "#4A5A6A",
        )
        icon_label.pack(pady=(0, 8))

        # Rozet adı
        name_label = tk.Label(
            content,
            text=badge.name,
            bg=card.cget("bg"),
            fg="#D4AF37" if is_unlocked else "#7F8C8D",
            font=("Segoe UI", 11, "bold"),
            wraplength=120,
            justify="center",
        )
        name_label.pack(pady=(0, 6))

        # Açıklama
        desc_label = tk.Label(
            content,
            text=badge.description,
            bg=card.cget("bg"),
            fg="#B0B0B0" if is_unlocked else "#5A6A7A",
            font=("Segoe UI", 8),
            wraplength=120,
            justify="center",
        )
        desc_label.pack(pady=(0, 8))

        # Durum ikonu
        if is_unlocked:
            status_label = tk.Label(
                content,
                text="✅",
                bg=card.cget("bg"),
                font=("Segoe UI", 14),
            )
        else:
            status_label = tk.Label(
                content,
                text="🔒",
                bg=card.cget("bg"),
                font=("Segoe UI", 14),
            )

        status_label.pack()

        # Rarity badge
        rarity_badge = tk.Label(
            content,
            text=badge.rarity.upper(),
            bg=rarity_color,
            fg="#0F1419",
            font=("Segoe UI", 7, "bold"),
            padx=6,
            pady=2,
        )
        rarity_badge.pack(pady=(6, 0))

    def _create_streak_section(self, parent) -> None:
        """Streak bölümü."""
        section = tk.Frame(parent, bg="#0F1419")
        section.pack(fill="x", padx=0, pady=(0, 28))

        # Başlık
        title = tk.Label(
            section,
            text="🔥 Streak",
            bg="#0F1419",
            fg="#D4AF37",
            font=("Segoe UI", 16, "bold"),
        )
        title.pack(anchor="w", pady=(0, 16))

        # Streak kartı
        streak_card = tk.Frame(section, bg="#1A1F2E", relief="flat", borderwidth=0)
        streak_card.pack(fill="x")

        content = tk.Frame(streak_card, bg="#1A1F2E")
        content.pack(fill="x", padx=24, pady=24)

        streak_info = self.achievements_service.calculate_streak()

        # Ana mesaj
        message_label = tk.Label(
            content,
            text=f"{streak_info['icon']} {streak_info['message']}",
            bg="#1A1F2E",
            fg="#D4AF37",
            font=("Segoe UI", 14, "bold"),
        )
        message_label.pack(anchor="w", pady=(0, 12))

        # Detay
        details = tk.Frame(content, bg="#1A1F2E")
        details.pack(fill="x")

        detail_items = [
            (f"📅 Toplam Seyahat", f"{streak_info['trip_count']}"),
            (f"📆 Son {streak_info['days']} gün", f"{streak_info['months']} ay ortalama"),
        ]

        for label_text, value_text in detail_items:
            item_frame = tk.Frame(details, bg="#1A1F2E")
            item_frame.pack(fill="x", pady=4)

            label = tk.Label(
                item_frame,
                text=label_text,
                bg="#1A1F2E",
                fg="#B0B0B0",
                font=("Segoe UI", 10),
            )
            label.pack(side="left")

            value = tk.Label(
                item_frame,
                text=value_text,
                bg="#1A1F2E",
                fg="#40B0A6",
                font=("Segoe UI", 10, "bold"),
            )
            value.pack(side="right")

    def _create_milestones_section(self, parent) -> None:
        """Sonraki açılacak rozetler - Milestones."""
        section = tk.Frame(parent, bg="#0F1419")
        section.pack(fill="x", padx=0, pady=(0, 28))

        # Başlık
        title = tk.Label(
            section,
            text="🎯 Sonraki Hedefler",
            bg="#0F1419",
            fg="#D4AF37",
            font=("Segoe UI", 16, "bold"),
        )
        title.pack(anchor="w", pady=(0, 16))

        # Milestone kartları
        milestones = self.achievements_service.get_next_milestones()

        for milestone in milestones:
            card = tk.Frame(section, bg="#1A1F2E", relief="flat", borderwidth=0)
            card.pack(fill="x", pady=8)

            content = tk.Frame(card, bg="#1A1F2E")
            content.pack(fill="both", expand=True, padx=20, pady=16)

            # Hover efekti
            def on_enter(event, c=card):
                c.config(bg="#2A3F5F")

            def on_leave(event, c=card):
                c.config(bg="#1A1F2E")

            card.bind("<Enter>", on_enter)
            card.bind("<Leave>", on_leave)

            # Sol taraf - İkon ve bilgi
            left = tk.Frame(content, bg=card.cget("bg"))
            left.pack(side="left", fill="both", expand=True)

            # Badge adı
            name_label = tk.Label(
                left,
                text=f"{milestone['icon']} {milestone['name']}",
                bg=card.cget("bg"),
                fg="#D4AF37",
                font=("Segoe UI", 12, "bold"),
            )
            name_label.pack(anchor="w", pady=(0, 6))

            # Açıklama
            desc_label = tk.Label(
                left,
                text=milestone['description'],
                bg=card.cget("bg"),
                fg="#B0B0B0",
                font=("Segoe UI", 9),
                wraplength=350,
            )
            desc_label.pack(anchor="w", pady=(0, 8))

            # İlerleme
            progress_frame = tk.Frame(left, bg=card.cget("bg"))
            progress_frame.pack(fill="x", pady=(0, 4))

            progress_label = tk.Label(
                progress_frame,
                text=f"İlerleme: {milestone['progress']}/{milestone['target']}",
                bg=card.cget("bg"),
                fg="#40B0A6",
                font=("Segoe UI", 9),
            )
            progress_label.pack(anchor="w")

            # Progress bar
            bar_width = 200
            filled = int((milestone['progress'] / milestone['target']) * bar_width) if milestone['target'] > 0 else 0
            progress_bar = tk.Frame(progress_frame, bg="#0F1419", height=4, width=bar_width)
            progress_bar.pack(fill="x", pady=(2, 0))

            filled_bar = tk.Frame(progress_bar, bg="#40B0A6", height=4, width=filled)
            filled_bar.pack(side="left", fill="y")

            # Sağ taraf - Rarity
            right = tk.Frame(content, bg=card.cget("bg"))
            right.pack(side="right", padx=(16, 0))

            rarity_colors = {
                "common": "#808080",
                "rare": "#4169E1",
                "epic": "#9B59B6",
                "legendary": "#D4AF37",
            }
            rarity_color = rarity_colors.get(milestone['rarity'], "#808080")

            rarity_label = tk.Label(
                right,
                text=milestone['rarity'].upper(),
                bg=rarity_color,
                fg="white" if milestone['rarity'] != "legendary" else "black",
                font=("Segoe UI", 8, "bold"),
                padx=8,
                pady=4,
                relief="flat",
            )
            rarity_label.pack()

    def _create_recommendations_section(self, parent) -> None:
        """Başarı kilidini açmak için tavsiyeler."""
        section = tk.Frame(parent, bg="#0F1419")
        section.pack(fill="x", padx=0, pady=(0, 28))

        # Başlık
        title = tk.Label(
            section,
            text="💡 Tavsiyeler",
            bg="#0F1419",
            fg="#D4AF37",
            font=("Segoe UI", 16, "bold"),
        )
        title.pack(anchor="w", pady=(0, 16))

        recommendations = self.achievements_service.get_recommendations()

        if recommendations:
            for idx, rec in enumerate(recommendations):
                card = tk.Frame(section, bg="#1A1F2E", relief="flat", borderwidth=0)
                card.pack(fill="x", pady=8)

                content = tk.Frame(card, bg="#1A1F2E")
                content.pack(fill="both", expand=True, padx=20, pady=14)

                # Hover efekti
                def on_enter(event, c=card):
                    c.config(bg="#2A3F5F")

                def on_leave(event, c=card):
                    c.config(bg="#1A1F2E")

                card.bind("<Enter>", on_enter)
                card.bind("<Leave>", on_leave)

                # Tavsiye metni
                rec_label = tk.Label(
                    content,
                    text=rec,
                    bg=card.cget("bg"),
                    fg="#40B0A6",
                    font=("Segoe UI", 10),
                    wraplength=500,
                    justify="left",
                )
                rec_label.pack(anchor="w")
        else:
            empty_label = tk.Label(
                section,
                text="🎉 Tüm rozetleri açmışsın!",
                bg="#0F1419",
                fg="#40B0A6",
                font=("Segoe UI", 11),
            )
            empty_label.pack(pady=20)

    def _create_advanced_stats_section(self, parent) -> None:
        """İleri istatistikler - Favori şehir, en pahalı seyahat, en uzun seyahat."""
        section = tk.Frame(parent, bg="#0F1419")
        section.pack(fill="x", padx=0, pady=(0, 28))

        # Başlık
        title = tk.Label(
            section,
            text="⭐ Özel İstatistikler",
            bg="#0F1419",
            fg="#D4AF37",
            font=("Segoe UI", 16, "bold"),
        )
        title.pack(anchor="w", pady=(0, 16))

        # Favori şehir
        favorite = self.achievements_service.get_favorite_city()
        if favorite:
            card1 = self._create_advanced_stat_card(
                section,
                "🌍 Favori Şehir",
                f"{favorite['city']}",
                f"{favorite['count']} seyahat",
                "#40B0A6",
            )

        # En pahalı seyahat
        expensive = self.achievements_service.get_most_expensive_trip()
        if expensive:
            card2 = self._create_advanced_stat_card(
                section,
                "💎 En Pahalı Seyahat",
                f"{expensive['city']} - {expensive['hotel']}",
                f"₺{expensive['budget']:,}",
                "#D4AF37",
            )

        # En uzun seyahat
        longest = self.achievements_service.get_longest_trip()
        if longest:
            card3 = self._create_advanced_stat_card(
                section,
                "🎪 En Uzun Seyahat",
                f"{longest['city']}",
                f"{longest['nights']} gece",
                "#9B59B6",
            )

    def _create_advanced_stat_card(self, parent, title: str, value: str, subtitle: str, color: str) -> None:
        """İleri istatistik kartı."""
        card = tk.Frame(parent, bg="#1A1F2E", relief="flat", borderwidth=0)
        card.pack(fill="x", pady=8)

        content = tk.Frame(card, bg="#1A1F2E")
        content.pack(fill="both", expand=True, padx=20, pady=16)

        # Hover efekti
        def on_enter(event):
            card.config(bg="#2A3F5F")
            content.config(bg="#2A3F5F")
            title_label.config(bg="#2A3F5F")
            value_label.config(bg="#2A3F5F")
            sub_label.config(bg="#2A3F5F")

        def on_leave(event):
            card.config(bg="#1A1F2E")
            content.config(bg="#1A1F2E")
            title_label.config(bg="#1A1F2E")
            value_label.config(bg="#1A1F2E")
            sub_label.config(bg="#1A1F2E")

        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
        content.bind("<Enter>", on_enter)
        content.bind("<Leave>", on_leave)

        # Başlık
        title_label = tk.Label(
            content,
            text=title,
            bg=card.cget("bg"),
            fg=color,
            font=("Segoe UI", 10, "bold"),
        )
        title_label.pack(anchor="w", pady=(0, 8))

        # Değer (Ana)
        value_label = tk.Label(
            content,
            text=value,
            bg=card.cget("bg"),
            fg="#D4AF37",
            font=("Segoe UI", 14, "bold"),
        )
        value_label.pack(anchor="w", pady=(0, 4))

        # Alt başlık
        sub_label = tk.Label(
            content,
            text=subtitle,
            bg=card.cget("bg"),
            fg="#B0B0B0",
            font=("Segoe UI", 9),
        )
        sub_label.pack(anchor="w")

    def _create_statistics_section(self, parent) -> None:
        """İstatistikler bölümü."""
        section = tk.Frame(parent, bg="#0F1419")
        section.pack(fill="x", padx=0, pady=(0, 20))

        # Başlık
        title = tk.Label(
            section,
            text="📈 İstatistikler",
            bg="#0F1419",
            fg="#D4AF37",
            font=("Segoe UI", 16, "bold"),
        )
        title.pack(anchor="w", pady=(0, 16))

        # İstatistik kartları grid
        stats_grid = tk.Frame(section, bg="#0F1419")
        stats_grid.pack(fill="x")

        stats = self.achievements_service.get_statistics()

        stat_items = [
            ("📊 Toplam Seyahat", str(stats["total_trips"]), "#D4AF37"),
            ("✅ Tamamlanan", str(stats["completed_trips"]), "#2ECC71"),
            ("📋 Planlanan", str(stats["upcoming_trips"]), "#40B0A6"),
            ("💰 Toplam Bütçe", f"₺{stats['total_budget']:,}", "#D4AF37"),
            ("📍 Ziyaret Edilen Şehir", str(stats["unique_cities"]), "#40B0A6"),
            ("🎭 Aktivite", str(stats["total_activities"]), "#9B59B6"),
        ]

        for idx, (label_text, value_text, color) in enumerate(stat_items):
            self._create_stat_card(stats_grid, label_text, value_text, color, idx)

    def _create_stat_card(self, parent, label_text: str, value_text: str, color: str, idx: int) -> None:
        """Tek bir istatistik kartı oluştur."""
        row = idx // 3
        col = idx % 3

        card = tk.Frame(parent, bg="#1A1F2E", relief="flat", borderwidth=0)
        card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

        content = tk.Frame(card, bg="#1A1F2E")
        content.pack(fill="both", expand=True, padx=16, pady=16)

        # Hover efekti
        def on_enter(event):
            card.config(bg="#2A3F5F")
            content.config(bg="#2A3F5F")

        def on_leave(event):
            card.config(bg="#1A1F2E")
            content.config(bg="#1A1F2E")

        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
        content.bind("<Enter>", on_enter)
        content.bind("<Leave>", on_leave)

        # Label
        label = tk.Label(
            content,
            text=label_text,
            bg=card.cget("bg"),
            fg="#B0B0B0",
            font=("Segoe UI", 9),
        )
        label.pack(anchor="w", pady=(0, 6))

        # Value
        value = tk.Label(
            content,
            text=value_text,
            bg=card.cget("bg"),
            fg=color,
            font=("Segoe UI", 18, "bold"),
        )
        value.pack(anchor="w")

    # ==================== SAĞ TARAF SIDEBAR METODLARI ====================

    def _create_sidebar_summary(self, parent) -> None:
        """Sağ taraf - Özet panel."""
        section = tk.Frame(parent, bg="#0F1419")
        section.pack(fill="x", padx=0, pady=(0, 20))

        # Ana özet kartı
        card = tk.Frame(section, bg="#1A1F2E", relief="flat", borderwidth=0)
        card.pack(fill="x")

        content = tk.Frame(card, bg="#1A1F2E")
        content.pack(fill="both", expand=True, padx=16, pady=16)

        progress_info = self.achievements_service.get_xp_progress()
        current_level = progress_info["current_level"]
        level_name = self.achievements_service.get_level_name(current_level)
        xp_in_level = progress_info["xp_in_level"]
        xp_needed = progress_info["xp_needed"]

        # Seviye başlığı
        level_label = tk.Label(
            content,
            text=f"🎖️ {level_name}",
            bg="#1A1F2E",
            fg="#D4AF37",
            font=("Segoe UI", 13, "bold"),
        )
        level_label.pack(anchor="w", pady=(0, 8))

        # Seviye numarası
        level_num = tk.Label(
            content,
            text=f"Seviye {current_level}/5",
            bg="#1A1F2E",
            fg="#40B0A6",
            font=("Segoe UI", 11, "bold"),
        )
        level_num.pack(anchor="w", pady=(0, 12))

        # XP bar
        bar_frame = tk.Frame(content, bg="#0F1419", height=6)
        bar_frame.pack(fill="x", pady=(0, 8))

        filled_width = int((xp_in_level / xp_needed) * 100) if xp_needed > 0 else 0
        filled_bar = tk.Frame(bar_frame, bg="#D4AF37", height=6)
        filled_bar.place(relwidth=filled_width/100, relheight=1)

        # XP text
        xp_text = tk.Label(
            content,
            text=f"{xp_in_level} / {xp_needed} XP",
            bg="#1A1F2E",
            fg="#B0B0B0",
            font=("Segoe UI", 9),
        )
        xp_text.pack(anchor="w")

    def _create_sidebar_badges_overview(self, parent) -> None:
        """Sağ taraf - Rozet Özeti."""
        section = tk.Frame(parent, bg="#0F1419")
        section.pack(fill="x", padx=0, pady=(0, 20))

        # Başlık
        title = tk.Label(
            section,
            text="🏅 Rozetler",
            bg="#0F1419",
            fg="#D4AF37",
            font=("Segoe UI", 12, "bold"),
        )
        title.pack(anchor="w", pady=(0, 12))

        # Özet kartı
        card = tk.Frame(section, bg="#1A1F2E", relief="flat", borderwidth=0)
        card.pack(fill="x")

        content = tk.Frame(card, bg="#1A1F2E")
        content.pack(fill="both", expand=True, padx=16, pady=16)

        badge_counts = self.achievements_service.get_badge_count()
        unlocked_count = badge_counts["unlocked"]
        total_count = badge_counts["total"]

        # Rozet sayısı
        count_label = tk.Label(
            content,
            text=f"{unlocked_count}/{total_count}",
            bg="#1A1F2E",
            fg="#D4AF37",
            font=("Segoe UI", 24, "bold"),
        )
        count_label.pack(anchor="center", pady=(0, 12))

        # Percentage
        percentage = int((unlocked_count / total_count) * 100) if total_count > 0 else 0
        percent_label = tk.Label(
            content,
            text=f"% {percentage}",
            bg="#1A1F2E",
            fg="#40B0A6",
            font=("Segoe UI", 10),
        )
        percent_label.pack(anchor="center")

        # Mini progress bar
        bar_frame = tk.Frame(content, bg="#0F1419", height=4)
        bar_frame.pack(fill="x", pady=(12, 0))

        filled_width = (unlocked_count / total_count) * 100 if total_count > 0 else 0
        filled_bar = tk.Frame(bar_frame, bg="#40B0A6", height=4)
        filled_bar.place(relwidth=filled_width/100, relheight=1)

    def _create_sidebar_quick_stats(self, parent) -> None:
        """Sağ taraf - Hızlı istatistikler."""
        section = tk.Frame(parent, bg="#0F1419")
        section.pack(fill="x", padx=0, pady=(0, 20))

        # Başlık
        title = tk.Label(
            section,
            text="⚡ Hızlı Bilgiler",
            bg="#0F1419",
            fg="#D4AF37",
            font=("Segoe UI", 12, "bold"),
        )
        title.pack(anchor="w", pady=(0, 12))

        stats = self.achievements_service.get_statistics()
        streak = self.achievements_service.calculate_streak()

        # İstatistik öğeleri
        quick_items = [
            ("📊 Toplam", f"{stats['total_trips']}", "#D4AF37"),
            ("✅ Tamamlandı", f"{stats['completed_trips']}", "#2ECC71"),
            ("📍 Şehir", f"{stats['unique_cities']}", "#40B0A6"),
            ("🎭 Aktivite", f"{stats['total_activities']}", "#9B59B6"),
            ("💰 Bütçe", f"₺{int(stats['total_budget']/1000)}K", "#D4AF37"),
            ("🔥 Streak", f"{streak['trip_count']}", "#FF6B6B"),
        ]

        for label, value, color in quick_items:
            item_frame = tk.Frame(section, bg="#1A1F2E", relief="flat", borderwidth=0)
            item_frame.pack(fill="x", pady=4)

            content = tk.Frame(item_frame, bg="#1A1F2E")
            content.pack(fill="both", expand=True, padx=12, pady=10)

            # Hover efekti
            def on_enter(event, card=item_frame):
                card.config(bg="#2A3F5F")

            def on_leave(event, card=item_frame):
                card.config(bg="#1A1F2E")

            item_frame.bind("<Enter>", on_enter)
            item_frame.bind("<Leave>", on_leave)
            content.bind("<Enter>", on_enter)
            content.bind("<Leave>", on_leave)

            # Label
            label_widget = tk.Label(
                content,
                text=label,
                bg=item_frame.cget("bg"),
                fg="#B0B0B0",
                font=("Segoe UI", 9),
            )
            label_widget.pack(side="left")

            # Value
            value_widget = tk.Label(
                content,
                text=value,
                bg=item_frame.cget("bg"),
                fg=color,
                font=("Segoe UI", 11, "bold"),
            )
            value_widget.pack(side="right")

