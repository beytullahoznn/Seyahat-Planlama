from tkinter import ttk


def apply_theme(root) -> None:
    style = ttk.Style(root)
    style.theme_use("clam")

    # Lüks tasarım renkler - Geliştirilmiş palette
    colors = {
        "bg": "#0F1419",  # Koyu arka plan - lüks hissini verir
        "card": "#1A1F2E",  # Kart arka planı
        "card_hover": "#252E3E",  # Kart hover rengi
        "primary": "#D4AF37",  # Altın rengi - lüks simgesi
        "primary_dark": "#B8860B",  # Koyu altın
        "primary_light": "#FFD700",  # Açık altın
        "accent": "#40B0A6",  # Turkuaz aksent
        "accent_dark": "#2E8B7D",
        "text": "#FFFFFF",  # Beyaz yazı
        "text_secondary": "#B0B0B0",  # Gri yazı
        "muted": "#7F8C8D",  # Pastel gri
        "line": "#2A3F5F",  # Koyu çizgi
        "soft": "#2A3F5F",  # Yumuşak arka plan
        "danger": "#E74C3C",
        "success": "#2ECC71",
    }

    root.configure(bg=colors["bg"])
    style.configure("Page.TFrame", background=colors["bg"])
    style.configure("Card.TFrame", background=colors["card"], relief="flat")
    style.configure(
        "Title.TLabel",
        background=colors["bg"],
        foreground=colors["text"],
        font=("Segoe UI", 32, "bold"),
    )
    style.configure(
        "Subtitle.TLabel",
        background=colors["bg"],
        foreground=colors["text_secondary"],
        font=("Segoe UI", 11),
    )
    style.configure(
        "CardTitle.TLabel",
        background=colors["card"],
        foreground=colors["text"],
        font=("Segoe UI", 16, "bold"),
    )
    style.configure(
        "CardBody.TLabel",
        background=colors["card"],
        foreground=colors["text"],
        font=("Segoe UI", 10),
    )
    style.configure(
        "Muted.TLabel",
        background=colors["card"],
        foreground=colors["text_secondary"],
        font=("Segoe UI", 10),
    )
    # Premium button styling - Geliştirilmiş
    style.configure(
        "Primary.TButton",
        background=colors["primary"],
        foreground=colors["bg"],
        borderwidth=0,
        padding=(18, 14),
        font=("Segoe UI", 11, "bold"),
        relief="flat",
    )
    style.map(
        "Primary.TButton",
        background=[("active", colors["primary_light"]), ("pressed", colors["primary_dark"])],
        foreground=[("active", colors["bg"]), ("pressed", colors["bg"])],
    )
    style.configure(
        "Secondary.TButton",
        background=colors["accent"],
        foreground="white",
        borderwidth=0,
        padding=(18, 14),
        font=("Segoe UI", 11, "bold"),
        relief="flat",
    )
    style.map(
        "Secondary.TButton",
        background=[("active", colors["primary"]), ("pressed", colors["accent_dark"])],
        foreground=[("active", colors["bg"]), ("pressed", "white")],
    )
    style.configure(
        "Ghost.TButton",
        background=colors["card"],
        foreground=colors["text"],
        padding=(14, 10),
        font=("Segoe UI", 10),
        relief="flat",
        borderwidth=0,
    )
    style.map("Ghost.TButton", background=[("active", colors["card_hover"])], foreground=[("active", colors["primary"])])
    style.configure(
        "Stat.TLabel",
        background=colors["card"],
        foreground=colors["primary"],
        font=("Segoe UI", 28, "bold"),
    )
    style.configure(
        "TEntry",
        padding=10,
        fieldbackground=colors["bg"],
        foreground=colors["text"],
        borderwidth=1,
        relief="solid",
        font=("Segoe UI", 10),
    )
    style.configure(
        "TCombobox",
        padding=8,
        fieldbackground=colors["bg"],
        foreground=colors["text"],
        borderwidth=1,
        font=("Segoe UI", 10),
    )
    style.configure(
        "Treeview",
        background=colors["card"],
        fieldbackground=colors["card"],
        foreground=colors["text"],
        rowheight=35,
        bordercolor=colors["line"],
        font=("Segoe UI", 10),
        relief="flat",
    )
    style.configure(
        "Treeview.Heading",
        background=colors["primary"],
        foreground=colors["bg"],
        font=("Segoe UI", 11, "bold"),
        relief="flat",
    )
    style.map(
        "Treeview",
        background=[("selected", colors["primary"])],
        foreground=[("selected", colors["bg"])],
    )
