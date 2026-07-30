import customtkinter as ctk

class Sidebar(ctk.CTkFrame):
    def __init__(self, parent, on_page_select, width=230, **kwargs):
        # Extract width from kwargs if present to prevent multiple values error
        width = kwargs.pop("width", width)
        super().__init__(
            parent,
            fg_color="#060F24",  # Slightly darker than main BG for contrast
            corner_radius=0,     # Flat edge for left side
            width=width,
            **kwargs
        )
        self.on_page_select = on_page_select
        self.buttons = {}
        self.active_page = None
        
        # Grid layout for sidebar
        self.grid_rowconfigure(0, minsize=80)  # Top title area
        self.grid_rowconfigure(11, weight=1)    # Spacer
        self.grid_columnconfigure(0, weight=1)
        
        # Header / Brand Label
        self.brand_lbl = ctk.CTkLabel(
            self,
            text="🏏 IPL ANALYTICS PRO",
            font=("Outfit", 16, "bold"),
            text_color="#00F0FF"  # Cyan branding
        )
        self.brand_lbl.grid(row=0, column=0, padx=10, pady=20, sticky="nsew")
        
        # Menu definitions: (Label, Page Identifier, Icon)
        menu_items = [
            ("Home Dashboard", "home", "🏠"),
            ("Batting Analytics", "batting", "🏏"),
            ("Bowling Analytics", "bowling", "🎯"),
            ("Fielding Analytics", "fielding", "🧤"),
            ("Team Management", "teams", "👥"),
            ("Season Analytics", "season", "📊"),
            ("Venue Analytics", "venues", "🏟"),
            ("Player Comparison", "compare", "⭐"),
            ("Reports", "reports", "📑"),
            ("Settings", "settings", "⚙")
        ]
        
        for idx, (label, page_id, icon) in enumerate(menu_items):
            btn = ctk.CTkButton(
                self,
                text=f"{icon}  {label}",
                anchor="w",
                font=("Inter", 13),
                fg_color="transparent",
                text_color="#8A99AD",
                hover_color="#122543",
                corner_radius=6,
                height=42,
                command=lambda p=page_id: self.select_page(p)
            )
            btn.grid(row=idx + 1, column=0, padx=12, pady=4, sticky="ew")
            self.buttons[page_id] = btn
            
        # No default button selection on startup to allow welcome landing page

    def select_page(self, page_id):
        """Highlights the active sidebar item and invokes the callback to switch pages."""
        if page_id == self.active_page:
            return
            
        # Reset previous active button styling
        if self.active_page in self.buttons:
            self.buttons[self.active_page].configure(
                fg_color="transparent",
                text_color="#8A99AD"
            )
            
        # Set new active button styling
        self.active_page = page_id
        if page_id in self.buttons:
            self.buttons[page_id].configure(
                fg_color="#122543",
                text_color="#00F0FF"
            )
            
        # Invoke page switch callback in the main app
        if self.on_page_select:
            self.on_page_select(page_id)
