import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

from base_screen import BaseScreen
from ai_assistant import AITravelAssistant


class AIAssistantScreen(BaseScreen):
    def build(self) -> None:
        self.create_header(
            "🤖 Voyago AI Travel Assistant",
            "Seyahat planlama, otel önerisi, bütçe danışması ve daha fazlası için AI'ımıza sorun",
        )
        self.create_navbar()
        
        # Initialize AI
        self.ai = AITravelAssistant(self.app.seyahat_manager, self.app.analytics_service)
        
        # Main container
        main_container = tk.Frame(self, bg="#0F1419")
        main_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        main_container.grid_columnconfigure(0, weight=3)
        main_container.grid_columnconfigure(1, weight=1)
        
        # Left: Chat area
        chat_container = tk.Frame(main_container, bg="#0F1419")
        chat_container.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        
        # Chat header
        chat_header = tk.Frame(chat_container, bg="#1A1F2E", height=50)
        chat_header.pack(fill="x", pady=(0, 12))
        chat_header.pack_propagate(False)
        
        header_label = tk.Label(
            chat_header,
            text="💬 Voyago Assistant",
            bg="#1A1F2E",
            fg="#D4AF37",
            font=("Segoe UI", 14, "bold"),
            padx=16,
            pady=12
        )
        header_label.pack(side="left")
        
        # Messages area with scroll
        self.chat_canvas = tk.Canvas(chat_container, bg="#0F1419", highlightthickness=0)
        self.chat_canvas.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(chat_container, orient="vertical", command=self.chat_canvas.yview)
        scrollbar.pack(side="right", fill="y")
        
        self.chat_canvas.configure(yscrollcommand=scrollbar.set)
        
        # Messages frame
        self.messages_frame = tk.Frame(self.chat_canvas, bg="#0F1419")
        self.chat_canvas.create_window((0, 0), window=self.messages_frame, anchor="nw")
        
        def _on_frame_configure(event=None):
            self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))
            self.chat_canvas.yview_moveto(1.0)
        
        self.messages_frame.bind("<Configure>", _on_frame_configure)
        
        def _on_mousewheel(event):
            self.chat_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        self.chat_canvas.bind("<MouseWheel>", _on_mousewheel)
        self.messages_frame.bind("<MouseWheel>", _on_mousewheel)
        
        # Welcome message
        self._add_assistant_message(
            "👋 Merhaba! Ben Voyago AI Asistanıyım.\n\n"
            "📌 Seyahat Planlama: '3 günlük Paris planı yap'\n"
            "🏨 Otel Önerisi: 'Dubai'de lüks otel öner'\n"
            "💰 Bütçe Danışması: '150000 lira bütçesine göre seyahat öner'\n"
            "🗺️ Destinasyon Bilgisi: 'İstanbul hakkında bilgi'\n\n"
            "Doğal dil kullan, sana yardımcı olmak için buradayım! 🚀"
        )
        
        # Input area
        input_frame = tk.Frame(self, bg="#0F1419")
        input_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Text input with premium styling
        input_label = tk.Label(
            input_frame,
            text="📝 Sorunuzu Yazın:",
            bg="#0F1419",
            fg="#D4AF37",
            font=("Segoe UI", 10, "bold"),
            justify="left"
        )
        input_label.pack(anchor="w", pady=(0, 6))
        
        input_container = tk.Frame(input_frame, bg="#0F1419")
        input_container.pack(fill="both", expand=False)
        
        # Text input
        self.input_text = tk.Text(
            input_container,
            height=3,
            bg="#1A1F2E",
            fg="#FFFFFF",
            font=("Segoe UI", 11),
            relief="flat",
            bd=0,
            insertbackground="#D4AF37",
            padx=12,
            pady=10,
            wrap=tk.WORD
        )
        self.input_text.pack(side="left", fill="both", expand=True, padx=(0, 12))
        self.input_text.bind("<Control-Return>", lambda e: self.send_message())
        
        # Send button with premium styling
        send_btn = tk.Button(
            input_container,
            text="➤ Gönder\n(Ctrl+⏎)",
            bg="#D4AF37",
            fg="#0F1419",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            bd=0,
            padx=16,
            pady=10,
            cursor="hand2",
            command=self.send_message,
            activebackground="#FFF700",
            activeforeground="#0F1419"
        )
        send_btn.pack(side="left", fill="y")
        
        # Right: Quick actions & suggestions
        right_panel = tk.Frame(main_container, bg="#0F1419")
        right_panel.grid(row=0, column=1, sticky="nsew")
        
        # Suggestions header
        suggestions_header = tk.Label(
            right_panel,
            text="💡 Hızlı Aksiyonlar",
            bg="#0F1419",
            fg="#D4AF37",
            font=("Segoe UI", 12, "bold"),
            justify="center"
        )
        suggestions_header.pack(fill="x", pady=(0, 12))
        
        # Quick action buttons
        quick_actions = [
            ("🌍 Seyahat Planı", "3 günlük Paris planı yap"),
            ("🏨 Otel Öner", "İstanbul'da lüks otel öner"),
            ("💰 Bütçe Danış", "100000 lira bütçeye göre seyahat"),
            ("🗺️ Destinasyon", "Dubai hakkında bilgi"),
            ("📊 Bütçe İstatistiği", "Bütçe analizi yap"),
            ("✈️ Yaklaşan Seyahatler", "Yaklaşan seyahatlerim neler"),
        ]
        
        for btn_text, query in quick_actions:
            btn = tk.Button(
                right_panel,
                text=btn_text,
                bg="#1A1F2E",
                fg="#D4AF37",
                font=("Segoe UI", 10, "bold"),
                relief="flat",
                bd=0,
                padx=12,
                pady=10,
                cursor="hand2",
                command=lambda q=query: self._quick_action(q),
                activebackground="#2A3F5F",
                activeforeground="#FFF700"
            )
            btn.pack(fill="x", pady=(0, 8))
        
        # Divider
        divider = tk.Frame(right_panel, bg="#2A3F5F", height=2)
        divider.pack(fill="x", pady=12)
        
        # Travel creation section
        create_header = tk.Label(
            right_panel,
            text="✨ Seyahat Oluştur",
            bg="#0F1419",
            fg="#40B0A6",
            font=("Segoe UI", 12, "bold"),
            justify="center"
        )
        create_header.pack(fill="x", pady=(0, 12))
        
        create_btn = tk.Button(
            right_panel,
            text="+ Yeni Seyahat Ekle",
            bg="#40B0A6",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            bd=0,
            padx=12,
            pady=12,
            cursor="hand2",
            command=self.app.show_trip_form,
            activebackground="#2E8B7D",
            activeforeground="white"
        )
        create_btn.pack(fill="x", pady=(0, 8))
        
        # View all trips
        view_btn = tk.Button(
            right_panel,
            text="📋 Tüm Seyahatları Gör",
            bg="#E74C3C",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            bd=0,
            padx=12,
            pady=12,
            cursor="hand2",
            command=self.app.show_trip_list,
            activebackground="#C0392B",
            activeforeground="white"
        )
        view_btn.pack(fill="x")
    
    def _quick_action(self, query: str) -> None:
        """Hızlı aksiyon butonu"""
        self.input_text.delete("1.0", tk.END)
        self.input_text.insert("1.0", query)
        self.send_message()
    
    def send_message(self) -> None:
        """Mesaj gönder"""
        message = self.input_text.get("1.0", tk.END).strip()
        if not message:
            return
        
        # Kullanıcı mesajını göster
        self._add_user_message(message)
        
        # Input'u temizle
        self.input_text.delete("1.0", tk.END)
        
        # AI yanıtını al
        response = self.ai.process_query(message)
        self._add_assistant_message(response)
    
    def _add_user_message(self, message: str) -> None:
        """Kullanıcı mesajı ekle"""
        msg_frame = tk.Frame(self.messages_frame, bg="#0F1419")
        msg_frame.pack(fill="x", pady=(12, 0), padx=0)
        
        # Right-aligned user message
        user_bubble = tk.Frame(msg_frame, bg="#D4AF37", relief="flat", bd=0)
        user_bubble.pack(anchor="e", padx=12)
        
        user_label = tk.Label(
            user_bubble,
            text=message,
            bg="#D4AF37",
            fg="#0F1419",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500,
            padx=14,
            pady=10
        )
        user_label.pack()
    
    def _add_assistant_message(self, message: str) -> None:
        """AI mesajı ekle"""
        msg_frame = tk.Frame(self.messages_frame, bg="#0F1419")
        msg_frame.pack(fill="x", pady=(12, 0), padx=0)
        
        # Left-aligned AI message with accent
        ai_bubble = tk.Frame(msg_frame, bg="#2A3F5F", relief="flat", bd=0)
        ai_bubble.pack(anchor="w", padx=12)
        
        # Top accent bar
        accent = tk.Frame(ai_bubble, bg="#40B0A6", height=3)
        accent.pack(fill="x")
        
        ai_label = tk.Label(
            ai_bubble,
            text=message,
            bg="#2A3F5F",
            fg="#FFFFFF",
            font=("Segoe UI", 10),
            justify="left",
            wraplength=500,
            padx=14,
            pady=10
        )
        ai_label.pack()

