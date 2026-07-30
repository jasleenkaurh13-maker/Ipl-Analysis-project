import datetime
import customtkinter as ctk

class Header(ctk.CTkFrame):
    def __init__(self, parent, seasons, on_season_change, **kwargs):
        super().__init__(
            parent,
            fg_color="#0E1E38",  # Match header background to side cards
            height=60,
            corner_radius=8,
            **kwargs
        )
        self.on_season_change = on_season_change
        self.clock_after_id = None
        
        # Configure layout columns
        self.grid_columnconfigure(0, weight=1)  # Search & Info
        self.grid_columnconfigure(1, weight=0)  # Clock
        self.grid_columnconfigure(2, weight=0)  # Season Combobox
        self.grid_columnconfigure(3, weight=0)  # Notification Bell
        self.grid_rowconfigure(0, weight=1)
        
        # Left Side: App / Page Title
        self.title_lbl = ctk.CTkLabel(
            self,
            text="🏆 HOME DASHBOARD",
            font=("Outfit", 15, "bold"),
            text_color="#FFFFFF"
        )
        self.title_lbl.grid(row=0, column=0, padx=15, sticky="w")
        
        # Center-Right: Live Date & Time Clock
        self.clock_lbl = ctk.CTkLabel(
            self,
            text="",
            font=("Consolas", 12),
            text_color="#8A99AD"
        )
        self.clock_lbl.grid(row=0, column=1, padx=15, sticky="e")
        self.update_clock()
        
        # Right Side: Season Selector Label & Combobox
        self.season_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.season_frame.grid(row=0, column=2, padx=10, sticky="e")
        
        season_lbl = ctk.CTkLabel(
            self.season_frame,
            text="Season:",
            font=("Inter", 12, "bold"),
            text_color="#8A99AD"
        )
        season_lbl.pack(side="left", padx=5)
        
        self.season_var = ctk.StringVar(value="All")
        self.season_box = ctk.CTkComboBox(
            self.season_frame,
            values=["All"] + sorted(seasons, reverse=True),
            variable=self.season_var,
            width=100,
            height=28,
            font=("Inter", 12),
            command=self.handle_season_change
        )
        self.season_box.pack(side="left", padx=5)
        
        # Rightmost: Search & Notification Icons
        self.right_icons_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.right_icons_frame.grid(row=0, column=3, padx=(5, 15), sticky="e")
        
        self.bell_lbl = ctk.CTkLabel(
            self.right_icons_frame,
            text="🔔",
            font=("Arial", 16),
            text_color="#FFD700",
            cursor="hand2"
        )
        self.bell_lbl.pack(side="left", padx=10)
        
    def handle_season_change(self, value):
        if self.on_season_change:
            self.on_season_change(value)
            
    def update_title(self, text):
        """Sets the page title text shown in the header."""
        self.title_lbl.configure(text=text.upper())
        
    def update_clock(self):
        """Updates the live clock indicator at 1-second intervals."""
        now = datetime.datetime.now().strftime("%a, %b %d, %Y  %I:%M:%S %p")
        self.clock_lbl.configure(text=now)
        self.clock_after_id = self.after(1000, self.update_clock)

    def destroy(self):
        """Clean up background timers before widget is deleted."""
        if hasattr(self, "clock_after_id") and self.clock_after_id:
            try:
                self.after_cancel(self.clock_after_id)
            except Exception:
                pass
        super().destroy()
