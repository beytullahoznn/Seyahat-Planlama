from tkinter import ttk
import tkinter as tk
from pathlib import Path
from datetime import date, timedelta
from PIL import Image, ImageDraw, ImageTk

from base_screen import BaseScreen


class ReminderScreen(BaseScreen):
    def build(self) -> None:
        self.create_header(
            "🔔 Hatırlatma Merkezi",
            "Yaklaşan seyahatlerinizi takip edin ve hazırlıklarınızı zamanında tamamlayın.",
        )
        self.create_navbar()

        # Main container
        main_content = ttk.Frame(self, style="Page.TFrame")
        main_content.pack(fill="both", expand=True, pady=20, padx=20)
        
        # Get all reminders
        all_reminders = self.app.reminder_service.tum_hatirlatmalar(max_days=30)
        today_reminders = self.app.reminder_service.bugunku_hatirlatmalar()
        upcoming_reminders = self.app.reminder_service.yaklasan_hatirlatmalar(limit=100, max_days=30)
        
        # Top stats bar with enhanced design
        self._create_enhanced_stats_bar(main_content, all_reminders, today_reminders, upcoming_reminders)
        
        # Two-column layout
        layout = ttk.Frame(main_content, style="Page.TFrame")
        layout.pack(fill="both", expand=True, pady=(30, 0))
        layout.columnconfigure(0, weight=1)
        layout.columnconfigure(1, weight=1)
        
        # Left column - Interactive calendar
        left_column = ttk.Frame(layout, style="Page.TFrame")
        left_column.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        
        # State for selected date
        self.selected_date = date.today()
        self.all_reminders = all_reminders
        
        self._create_interactive_calendar(left_column)
        
        # Right column - Reminders for selected date
        right_column = ttk.Frame(layout, style="Page.TFrame")
        right_column.grid(row=0, column=1, sticky="nsew")
        
        self.reminders_container = right_column
        self._update_reminders_display()

    def _create_enhanced_stats_bar(self, parent, all_reminders, today_reminders, upcoming_reminders):
        """Geliştirilmiş istatistik çubuğu"""
        stats_frame = tk.Frame(parent, bg="#0F1419")
        stats_frame.pack(fill="x", pady=(0, 30))
        
        # Stat 1: Total
        self._create_fancy_stat_pill(stats_frame, "📌", "Toplam", len(all_reminders), "#D4AF37", "Tüm dönem")
        
        # Stat 2: Today - Critical
        self._create_fancy_stat_pill(stats_frame, "🎯", "Bugün", len(today_reminders), "#E74C3C", "Acil") 
        
        # Stat 3: Upcoming
        upcoming_count = len([r for r in upcoming_reminders if r['kalan_gun'] > 0])
        self._create_fancy_stat_pill(stats_frame, "⏰", "Yaklaşan", upcoming_count, "#40B0A6", "Bu ay")

    def _create_fancy_stat_pill(self, parent, emoji, label, value, color, subtitle):
        """Şık istatistik pisueti"""
        pill = tk.Frame(parent, bg=color, relief="flat", bd=0)
        pill.pack(side="left", padx=10, pady=0)
        
        # Label text
        title_label = tk.Label(pill, text=f"{emoji} {label}", fg="white", bg=color, font=("Segoe UI", 10, "bold"))
        title_label.pack(anchor="center", padx=12, pady=(10, 2))
        
        # Value number - Büyük ve çarpıcı
        value_label = tk.Label(pill, text=str(value), fg="white", bg=color, font=("Segoe UI", 28, "bold"))
        value_label.pack(anchor="center", padx=12, pady=(0, 2))
        
        # Subtitle
        sub_label = tk.Label(pill, text=subtitle, fg="white", bg=color, font=("Segoe UI", 9))
        sub_label.pack(anchor="center", padx=12, pady=(0, 10))

    def _create_interactive_calendar(self, parent):
        """Gerçekçi interaktif takvim - Basitleştirilmiş"""
        card = self.create_card(parent, padding=0)
        card.pack(fill="both", expand=True)
        
        # Header
        header_bg = tk.Frame(card, bg="#2A3F5F", height=60)
        header_bg.pack(fill="x")
        header_bg.pack_propagate(False)
        
        header_frame = ttk.Frame(header_bg, style="Card.TFrame", padding=(20, 15, 20, 15))
        header_frame.pack(fill="both", expand=True)
        ttk.Label(header_frame, text="📅 Takvim", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(header_frame, text="Tarih seçin, etkinlikleri görün", style="Muted.TLabel").pack(anchor="w", pady=(4, 0))
        
        # Content
        body = tk.Frame(card, bg="#1A1F2E")
        body.pack(fill="both", expand=True, padx=20, pady=20)
        
        today = date.today()
        
        # Month/Year header
        header_row = tk.Frame(body, bg="#1A1F2E")
        header_row.pack(fill="x", pady=(0, 20))
        
        month_label = tk.Label(
            header_row,
            text=today.strftime("%B %Y").upper(),
            fg="#D4AF37",
            bg="#1A1F2E",
            font=("Segoe UI", 16, "bold")
        )
        month_label.pack(anchor="center")
        
        # Day names
        days_row = tk.Frame(body, bg="#1A1F2E")
        days_row.pack(fill="x", pady=(0, 10))
        
        days_of_week = ["Paz", "Pzt", "Sal", "Çar", "Per", "Cum", "Cts"]
        for day_name in days_of_week:
            day_label = tk.Label(
                days_row,
                text=day_name,
                fg="#7F8C8D",
                bg="#1A1F2E",
                font=("Segoe UI", 9, "bold"),
                width=8
            )
            day_label.pack(side="left", expand=True, padx=1)
        
        # Get calendar data
        first_day = date(today.year, today.month, 1)
        first_weekday = first_day.weekday()  # 0=Monday
        first_weekday = (first_weekday + 1) % 7  # Convert to 0=Sunday
        
        # Last day of month
        if today.month == 12:
            last_day = date(today.year + 1, 1, 1) - timedelta(days=1)
        else:
            last_day = date(today.year, today.month + 1, 1) - timedelta(days=1)
        
        num_days = last_day.day
        
        # Create calendar grid
        week_frames = []
        current_week = None
        day_counter = 1 - first_weekday
        
        for row in range(6):
            week_frame = tk.Frame(body, bg="#1A1F2E")
            week_frame.pack(fill="x", pady=2)
            
            for col in range(7):
                if day_counter < 1 or day_counter > num_days:
                    # Empty cell
                    empty = tk.Label(week_frame, text="", bg="#1A1F2E", width=8, pady=10)
                    empty.pack(side="left", expand=True, padx=1)
                else:
                    current_date = date(today.year, today.month, day_counter)
                    
                    # Count reminders
                    reminders_count = len([r for r in self.all_reminders 
                                          if self._get_date_from_trip(r['seyahat']) == current_date])
                    
                    is_today = current_date == today
                    is_selected = current_date == self.selected_date
                    
                    # Colors
                    if is_selected:
                        bg = "#D4AF37"
                        fg = "#0F1419"
                    elif is_today:
                        bg = "#40B0A6"
                        fg = "#FFFFFF"
                    elif reminders_count > 0:
                        bg = "#2A3F5F"
                        fg = "#D4AF37"
                    else:
                        bg = "#1A1F2E"
                        fg = "#7F8C8D"
                    
                    # Day button
                    day_text = str(day_counter)
                    if reminders_count > 0:
                        day_text += f"\n({reminders_count})"
                    
                    btn = tk.Button(
                        week_frame,
                        text=day_text,
                        bg=bg,
                        fg=fg,
                        font=("Segoe UI", 10, "bold" if is_today or is_selected else "normal"),
                        width=8,
                        relief="flat",
                        bd=0,
                        pady=8,
                        cursor="hand2",
                        activebackground="#252E3E",
                        activeforeground="#D4AF37",
                        command=lambda d=current_date: self._select_date(d)
                    )
                    btn.pack(side="left", expand=True, padx=1)
                
                day_counter += 1
            
            if day_counter > num_days:
                break
        
        # Selected date info
        info_frame = tk.Frame(body, bg="#2A3F5F", relief="flat", bd=0)
        info_frame.pack(fill="x", pady=(20, 0))
        
        self.date_info_label = tk.Label(
            info_frame,
            text=self._format_selected_date_info(),
            fg="#D4AF37",
            bg="#2A3F5F",
            font=("Segoe UI", 11, "bold"),
            padx=12,
            pady=10
        )
        self.date_info_label.pack(fill="x")
    
    def _select_date(self, selected_date):
        """Tarih seçildiğinde çalıştırıl"""
        self.selected_date = selected_date
        # Takvimi yenile - eski widgets'i sil
        try:
            for widget in list(self.reminders_container.winfo_children()):
                widget.destroy()
            self._update_reminders_display()
            # İnfo labelı güncelle
            if hasattr(self, 'date_info_label'):
                try:
                    self.date_info_label.config(text=self._format_selected_date_info())
                except:
                    pass
        except:
            pass
    
    def _format_selected_date_info(self):
        """Seçili tarih bilgisini format et"""
        today = date.today()
        if self.selected_date == today:
            return f"🟢 BUGÜN - {self.selected_date.strftime('%d %B %Y, %A')}"
        elif self.selected_date < today:
            days_ago = (today - self.selected_date).days
            return f"📌 {days_ago} gün önce - {self.selected_date.strftime('%d %B %Y, %A')}"
        else:
            days_left = (self.selected_date - today).days
            return f"⏳ {days_left} gün sonra - {self.selected_date.strftime('%d %B %Y, %A')}"
    
    def _update_reminders_display(self):
        """Seçili tarih için etkinlikleri göster"""
        # Get reminders for selected date
        selected_reminders = [r for r in self.all_reminders 
                             if self._get_date_from_trip(r['seyahat']) == self.selected_date]
        
        today = date.today()
        
        # Determine header color
        if self.selected_date == today:
            header_color = "#E74C3C"
            header_text = "🎯 Bugünün Etkinlikleri"
        elif self.selected_date < today:
            header_color = "#6C757D"
            header_text = "📌 Geçmiş Etkinlikler"
        else:
            header_color = "#40B0A6"
            header_text = "⏰ Yaklaşan Etkinlikler"
        
        # Header
        header_card = self.create_card(self.reminders_container, padding=0)
        header_card.pack(fill="both", expand=False, pady=(0, 20))
        
        header_bg = tk.Frame(header_card, bg=header_color, height=60)
        header_bg.pack(fill="x")
        header_bg.pack_propagate(False)
        
        header_frame = ttk.Frame(header_bg, style="Card.TFrame", padding=(20, 15, 20, 15))
        header_frame.pack(fill="both", expand=True)
        ttk.Label(header_frame, text=header_text, style="CardTitle.TLabel").pack(anchor="w")
        
        date_str = self.selected_date.strftime("%d.%m.%Y (%A)")
        ttk.Label(header_frame, text=f"{date_str} • {len(selected_reminders)} etkinlik", style="Muted.TLabel").pack(anchor="w", pady=(4, 0))
        
        # Content
        content_card = self.create_card(self.reminders_container, padding=0)
        content_card.pack(fill="both", expand=True)
        
        body = ttk.Frame(content_card, style="Card.TFrame", padding=20)
        body.pack(fill="both", expand=True)
        
        if not selected_reminders:
            empty_label = tk.Label(
                body,
                text="✨ Bu tarih için etkinlik yok",
                fg="#7F8C8D",
                bg="#1A1F2E",
                font=("Segoe UI", 12),
                pady=40
            )
            empty_label.pack(fill="both", expand=True)
        else:
            # Scroll container
            scroll_frame = self._create_scrollable_frame(body)
            
            for item in selected_reminders:
                self._create_enhanced_reminder_item(scroll_frame, item, is_urgent=(self.selected_date == today))

    def _get_date_from_trip(self, seyahat):
        """Trip'ten date çıkar"""
        try:
            from datetime import datetime
            # Eğer dict ise
            if isinstance(seyahat, dict):
                if 'tarih' in seyahat:
                    return datetime.strptime(seyahat['tarih'], "%d.%m.%Y").date()
            # Eğer object ise
            else:
                return datetime.strptime(seyahat.tarih_getir(), "%d.%m.%Y").date()
        except Exception as e:
            return None

    def _create_scrollable_frame(self, parent):
        """Scroll frame oluştur"""
        canvas = tk.Canvas(parent, bg="#1A1F2E", highlightthickness=0)
        canvas.pack(side="left", fill="both", expand=True)
        
        scrollable_frame = tk.Frame(canvas, bg="#1A1F2E")
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        
        def _on_frame_configure(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        scrollable_frame.bind("<Configure>", _on_frame_configure)
        
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<MouseWheel>", _on_mousewheel)
        scrollable_frame.bind("<MouseWheel>", _on_mousewheel)
        
        return scrollable_frame

    def _create_enhanced_reminder_item(self, parent, item: dict, is_urgent=False) -> None:
        """Geliştirilmiş hatırlatma kartı"""
        seyahat = item["seyahat"]
        kalan_gun = item["kalan_gun"]
        
        # Priority color
        if kalan_gun == 0:
            color = "#E74C3C"
            priority = "🔴 BUGÜN"
        elif kalan_gun <= 3:
            color = "#F39C12"
            priority = "🟠 ACİL"
        elif kalan_gun <= 7:
            color = "#D4AF37"
            priority = "🟡 YAKINDA"
        else:
            color = "#40B0A6"
            priority = "🔵 YAKLAŞAN"
        
        # Card container
        card = tk.Frame(parent, bg="#1A1F2E", relief="flat", bd=0, highlightthickness=0)
        card.pack(fill="x", pady=(0, 12))
        
        # Left border accent
        border = tk.Frame(card, bg=color, width=6)
        border.pack(side="left", fill="y")
        
        # Content frame
        content = tk.Frame(card, bg="#1A1F2E")
        content.pack(side="left", fill="both", expand=True, padx=16, pady=14)
        
        # Top row: Priority badge + Destination
        top_row = tk.Frame(content, bg="#1A1F2E")
        top_row.pack(fill="x", pady=(0, 8))
        
        priority_badge = tk.Frame(top_row, bg=color, relief="flat", bd=0)
        priority_badge.pack(side="left", padx=(0, 10))
        badge_label = tk.Label(priority_badge, text=priority, fg="white", bg=color, font=("Segoe UI", 8, "bold"))
        badge_label.pack(padx=6, pady=3)
        
        dest_label = tk.Label(top_row, text=f"🌍 {seyahat.gidis_yeri_getir()}", fg="#FFFFFF", bg="#1A1F2E", font=("Segoe UI", 13, "bold"))
        dest_label.pack(side="left", fill="x")
        
        # Middle row: Details
        mid_row = tk.Label(
            content,
            text=f"📅 {seyahat.tarih_getir()} • 🏨 {seyahat.konaklama_getir().otel_adi_getir()}",
            fg="#B0B0B0",
            bg="#1A1F2E",
            font=("Segoe UI", 9),
            justify="left"
        )
        mid_row.pack(anchor="w", pady=(0, 8))
        
        # Bottom row: Budget + Countdown
        bottom_row = tk.Label(
            content,
            text=f"💰 ₺{seyahat.toplam_butce():,.0f} • ⏳ {item['etiket']}",
            fg="#D4AF37",
            bg="#1A1F2E",
            font=("Segoe UI", 10, "bold")
        )
        bottom_row.pack(anchor="w", pady=(0, 10))
        
        # Button
        btn = tk.Button(
            content,
            text="→ Detayları Gör",
            bg=color,
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            bd=0,
            padx=14,
            pady=6,
            cursor="hand2",
            command=lambda trip_id=seyahat.seyahat_id_getir(): self.app.show_trip_detail(trip_id),
            activebackground="#1A1F2E",
            activeforeground=color
        )
        btn.pack(anchor="w", fill="x")
        
        # Hover effects
        def on_enter(event):
            card.configure(bg="#252E3E")
            content.configure(bg="#252E3E")
            top_row.configure(bg="#252E3E")
            dest_label.configure(bg="#252E3E")
            mid_row.configure(bg="#252E3E")
            bottom_row.configure(bg="#252E3E")
            border.configure(bg=color if kalan_gun <= 3 else "#FFD700")
        
        def on_leave(event):
            card.configure(bg="#1A1F2E")
            content.configure(bg="#1A1F2E")
            top_row.configure(bg="#1A1F2E")
            dest_label.configure(bg="#1A1F2E")
            mid_row.configure(bg="#1A1F2E")
            bottom_row.configure(bg="#1A1F2E")
            border.configure(bg=color)
        
        for widget in [card, content, top_row, dest_label, mid_row, bottom_row, btn]:
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
