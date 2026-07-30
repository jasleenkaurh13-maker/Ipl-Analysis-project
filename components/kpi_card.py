import customtkinter as ctk

class KPICard(ctk.CTkFrame):
    def __init__(self, parent, title, value, icon="📊", glow_color="#00F0FF", **kwargs):
        # Set default styling for a glassmorphism/neon dashboard feel
        super().__init__(
            parent,
            fg_color="#0E1E38",         # Deep dark blue
            border_color=glow_color,    # Neon border glow
            border_width=2,
            corner_radius=12,
            **kwargs
        )
        
        # Grid layout for padding and alignments
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure((0, 1, 2), weight=1)
        
        # Icon / Emoji indicator
        self.icon_lbl = ctk.CTkLabel(
            self,
            text=icon,
            font=("Arial", 28),
            text_color=glow_color
        )
        self.icon_lbl.grid(row=0, column=0, pady=(10, 2), sticky="nsew")
        
        # Title Label (e.g., "TOTAL MATCHES")
        self.title_lbl = ctk.CTkLabel(
            self,
            text=title.upper(),
            font=("Inter", 11, "bold"),
            text_color="#8A99AD"
        )
        self.title_lbl.grid(row=1, column=0, pady=2, sticky="nsew")
        
        # Value Label (e.g., "1,095")
        self.value_lbl = ctk.CTkLabel(
            self,
            text=str(value),
            font=("Outfit", 20, "bold"),
            text_color="#FFFFFF"
        )
        self.value_lbl.grid(row=2, column=0, pady=(2, 10), sticky="nsew")
        
    def update_value(self, new_value):
        """Updates the numeric display of the card dynamically."""
        self.value_lbl.configure(text=str(new_value))
