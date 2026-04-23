from abc import ABC, abstractmethod
import tkinter as tk
from tkinter import ttk


class BaseScreen(ttk.Frame, ABC):
    """Tum ekranlarin ortak davranislari."""

    def __init__(self, parent, app, **kwargs) -> None:
        super().__init__(parent, padding=24, style="Page.TFrame")
        self.app = app
        self.kwargs = kwargs
        self.navbar_buttons = {}
        self.underline = None
        self.badge_label = None
        self.build()

    @abstractmethod
    def build(self) -> None:
        """Polymorphism: her ekran kendi yerlesimini ayni metod ile kurar."""

    def create_header(self, title: str, subtitle: str = "") -> None:
        ttk.Label(self, text=title, style="Title.TLabel").pack(anchor="w")
        if subtitle:
            ttk.Label(self, text=subtitle, style="Subtitle.TLabel").pack(anchor="w", pady=(4, 18))

    def create_card(self, parent=None, padding: int = 18) -> ttk.Frame:
        target = parent or self
        return ttk.Frame(target, padding=padding, style="Card.TFrame")

    def create_navbar(self) -> ttk.Frame:
        # Ana navbar container
        bar_container = ttk.Frame(self, style="Page.TFrame")
        bar_container.pack(fill="x", pady=(0, 20))
        
        # Sol taraf navigasyon butonları
        nav_frame = tk.Frame(bar_container, bg="#0F1419")
        nav_frame.pack(side="left", fill="x", expand=True)
        
        # Buton tanımları (icon + label + screen_name + method)
        nav_buttons = [
            ("🏠", "Dashboard", "dashboard", self.app.show_dashboard),
            ("📋", "Tüm Seyahatlar", "trip_list", self.app.show_trip_list),
            ("🏆", "Başarılar", "achievements", self.app.show_achievements),
            ("🔔", "Hatırlatmalar", "reminders", self.app.show_reminders),
            ("🤖", "AI Asistan", "ai_assistant", self.app.show_ai_assistant),
        ]
        
        # Butonları oluştur
        for icon, label, screen_name, command in nav_buttons:
            btn = self._create_nav_button(nav_frame, icon, label, screen_name, command)
            self.navbar_buttons[screen_name] = btn
        
        # Underline göstergesi
        self.underline = tk.Frame(nav_frame, bg="#D4AF37", height=3)
        self.underline.pack(fill="x", pady=(0, 0))
        
        # Orta-sağ taraf - Yeni Seyahat butonu
        center_frame = tk.Frame(bar_container, bg="#0F1419")
        center_frame.pack(side="left", padx=(20, 0))
        
        new_trip_btn = tk.Label(
            center_frame,
            text="✨ Yeni Seyahat",
            bg="#D4AF37",
            fg="#0F1419",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=8,
            cursor="hand2",
        )
        new_trip_btn.pack()
        
        def new_trip_enter(event):
            new_trip_btn.config(bg="#B8860B")
        
        def new_trip_leave(event):
            new_trip_btn.config(bg="#D4AF37")
        
        def new_trip_click(event):
            self.app.show_trip_form()
            self.after(50, self._update_active_indicator)
        
        new_trip_btn.bind("<Enter>", new_trip_enter)
        new_trip_btn.bind("<Leave>", new_trip_leave)
        new_trip_btn.bind("<Button-1>", new_trip_click)
        
        # Sağ taraf - Profil ve bildirim
        right_frame = tk.Frame(bar_container, bg="#0F1419")
        right_frame.pack(side="right", fill="y", padx=(20, 0))
        
        # Bildirim badge
        self._create_notification_badge(right_frame)
        
        # Profil avatar
        self._create_profile_avatar(right_frame)
        
        # Aktif tab göstergesini ayarla
        self.after(100, self._update_active_indicator)
        
        return bar_container

    def _create_nav_button(self, parent, icon: str, label: str, screen_name: str, command) -> tk.Frame:
        """Premium stil navigasyon butonu oluştur"""
        btn_frame = tk.Frame(parent, bg="#0F1419", cursor="hand2")
        btn_frame.pack(side="left", padx=(0, 24), pady=8)
        
        # Buton container
        btn_content = tk.Label(
            btn_frame,
            text=f"{icon}  {label}",
            bg="#0F1419",
            fg="#B0B0B0",
            font=("Segoe UI", 10),
            cursor="hand2",
        )
        btn_content.pack(padx=8, pady=4)
        
        # Hover efektleri
        def on_enter(event):
            btn_content.config(fg="#D4AF37")
            btn_frame.config(bg="#1A1F2E")
        
        def on_leave(event):
            btn_content.config(fg="#B0B0B0")
            btn_frame.config(bg="#0F1419")
        
        def on_click(event):
            command()
            self.after(50, self._update_active_indicator)
        
        btn_content.bind("<Enter>", on_enter)
        btn_content.bind("<Leave>", on_leave)
        btn_content.bind("<Button-1>", on_click)
        btn_frame.bind("<Enter>", on_enter)
        btn_frame.bind("<Leave>", on_leave)
        btn_frame.bind("<Button-1>", on_click)
        
        btn_frame.screen_name = screen_name
        btn_frame.content_label = btn_content
        
        return btn_frame

    def _update_active_indicator(self) -> None:
        """Aktif sekmesini belirt ve underline'ı kaydır"""
        # Aktif ekranı belirle
        current_screen = self.app.current_screen.__class__.__name__
        screen_map = {
            "DashboardScreen": "dashboard",
            "TripListScreen": "trip_list",
            "AchievementsScreen": "achievements",
            "ReminderScreen": "reminders",
            "AIAssistantScreen": "ai_assistant",
        }
        
        active_screen = screen_map.get(current_screen)
        
        # Tüm butonları sıfırla
        for screen_name, btn in self.navbar_buttons.items():
            label = btn.content_label
            if screen_name == active_screen:
                label.config(fg="#D4AF37", font=("Segoe UI", 10, "bold"))
                btn.config(bg="#1A1F2E")
                
                # Underline'ı konumlandır
                if self.underline:
                    self.underline.place(in_=btn, x=0, y=btn.winfo_height() - 2, width=btn.winfo_width())
            else:
                label.config(fg="#B0B0B0", font=("Segoe UI", 10))
                btn.config(bg="#0F1419")

    def _create_notification_badge(self, parent) -> None:
        """Bildirim badge'i oluştur"""
        badge_frame = tk.Frame(parent, bg="#0F1419")
        badge_frame.pack(side="left", padx=(0, 16))
        
        # Bildirim ikonu
        bell_label = tk.Label(
            badge_frame,
            text="🔔",
            bg="#0F1419",
            fg="#B0B0B0",
            font=("Segoe UI", 12),
        )
        bell_label.pack(side="left")
        
        # Badge sayısı
        count = len(self.app.reminder_service.bugunku_hatirlatmalar())
        if count > 0:
            self.badge_label = tk.Label(
                badge_frame,
                text=str(count),
                bg="#E74C3C",
                fg="#FFFFFF",
                font=("Segoe UI", 8, "bold"),
                width=2,
                height=1,
                relief="flat",
                borderwidth=0,
            )
            self.badge_label.pack(side="left", padx=(2, 0))

    def _create_profile_avatar(self, parent) -> None:
        """Profil avatar'ı oluştur"""
        # Avatar container
        avatar_frame = tk.Frame(parent, bg="#D4AF37", relief="flat", borderwidth=0)
        avatar_frame.pack(side="left", padx=(8, 0))
        
        # Avatar içeriği
        avatar_label = tk.Label(
            avatar_frame,
            text="👤",
            bg="#D4AF37",
            fg="#0F1419",
            font=("Segoe UI", 11, "bold"),
            width=3,
            height=1,
            relief="flat",
            borderwidth=0,
        )
        avatar_label.pack(padx=2, pady=2)
        
        # Hover efekti
        def on_enter(event):
            avatar_frame.config(bg="#B8860B")
            avatar_label.config(bg="#B8860B")
        
        def on_leave(event):
            avatar_frame.config(bg="#D4AF37")
            avatar_label.config(bg="#D4AF37")
        
        avatar_frame.bind("<Enter>", on_enter)
        avatar_frame.bind("<Leave>", on_leave)
        avatar_label.bind("<Enter>", on_enter)
        avatar_label.bind("<Leave>", on_leave)
