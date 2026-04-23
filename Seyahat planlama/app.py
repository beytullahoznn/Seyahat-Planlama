from __future__ import annotations

from pathlib import Path
import sys
import tkinter as tk
from tkinter import messagebox, ttk

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parent))

from analytics_service import AnalyticsService
from reminder_service import ReminderService
from seyahat_manager import SeyahatManager
from json_repository import SeyahatRepository
from dashboard_screen import DashboardScreen
from reminder_screen import ReminderScreen
from theme import apply_theme
from trip_detail_screen import TripDetailScreen
from trip_form_screen import TripFormScreen
from trip_list_screen import TripListScreen
from ai_assistant_screen import AIAssistantScreen
from achievements_screen import AchievementsScreen


class SeyahatPlannerApp(tk.Tk):
    """Uygulamanin tum ekranlari ve servisleri icin merkez kontrolcu."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Voyago | Seyahat Planlama Uygulamasi")
        self.geometry("1280x820")
        self.minsize(1100, 760)

        root_path = Path(__file__).resolve().parent
        data_path = root_path / "storage" / "trips.json"

        self.repository = SeyahatRepository(data_path)
        self.seyahat_manager = SeyahatManager(self.repository)
        self.reminder_service = ReminderService(self.seyahat_manager)
        self.analytics_service = AnalyticsService(self.seyahat_manager, self.reminder_service)
        self.current_screen = None
        self._startup_reminder_shown = False

        apply_theme(self)

        self.container = ttk.Frame(self, style="Page.TFrame")
        self.container.pack(fill="both", expand=True)

        self.show_dashboard()
        self.after(700, self.show_startup_reminders)

    def switch_screen(self, screen_class, **kwargs) -> None:
        if self.current_screen is not None:
            self.current_screen.destroy()
        self.current_screen = screen_class(self.container, self, **kwargs)
        self.current_screen.pack(fill="both", expand=True)

    def refresh_services(self) -> None:
        """Veri guncellemeleri sonrasi servis bagli hesaplarin guncel kalmasini saglar."""
        self.analytics_service = AnalyticsService(self.seyahat_manager, self.reminder_service)

    def show_dashboard(self) -> None:
        self.switch_screen(DashboardScreen)

    def show_trip_list(self) -> None:
        self.switch_screen(TripListScreen)

    def show_trip_detail(self, seyahat_id: int) -> None:
        self.switch_screen(TripDetailScreen, seyahat_id=seyahat_id)

    def show_trip_form(self, seyahat_id: int | None = None) -> None:
        self.switch_screen(TripFormScreen, seyahat_id=seyahat_id)

    def show_reminders(self) -> None:
        self.switch_screen(ReminderScreen)

    def show_achievements(self) -> None:
        self.switch_screen(AchievementsScreen)

    def show_ai_assistant(self) -> None:
        self.switch_screen(AIAssistantScreen)

    def show_startup_reminders(self) -> None:
        if self._startup_reminder_shown:
            return

        due_items = self.reminder_service.yaklasan_hatirlatmalar(limit=3, max_days=7)
        if not due_items:
            return

        lines = []
        for item in due_items:
            lines.append(f"{item['seyahat'].gidis_yeri_getir()} - {item['etiket']}")

        self._startup_reminder_shown = True
        messagebox.showinfo(
            "Yaklasan Seyahatler",
            "Sana hatirlatmam gereken seyahatler var:\n\n" + "\n".join(lines),
        )


if __name__ == "__main__":
    app = SeyahatPlannerApp()
    app.mainloop()
