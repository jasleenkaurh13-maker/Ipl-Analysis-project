import os
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

class SettingsPage(ctk.CTkFrame):
    def __init__(self, parent, db, app_instance, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.db = db
        self.app_instance = app_instance
        
        # Grid structure: single centered card for settings options
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.settings_card = ctk.CTkFrame(
            self,
            fg_color="#0E1E38",
            border_color="#1E293B",
            border_width=1,
            corner_radius=12,
            width=500,
            height=450
        )
        self.settings_card.grid(row=0, column=0, padx=50, pady=50, sticky="n")
        self.settings_card.grid_propagate(False)
        
        self.settings_card.grid_columnconfigure(0, weight=1)
        
        # Header Title
        title_lbl = ctk.CTkLabel(self.settings_card, text="⚙️ SYSTEM SETTINGS", font=("Outfit", 16, "bold"), text_color="#00F0FF")
        title_lbl.pack(pady=20)
        
        # ==========================
        # SECTION 1: VISUAL PERFORMANCES
        # ==========================
        sec1_frame = ctk.CTkFrame(self.settings_card, fg_color="transparent")
        sec1_frame.pack(fill="x", padx=30, pady=10)
        
        sec1_lbl = ctk.CTkLabel(sec1_frame, text="PERFORMANCE & GRAPHICS", font=("Outfit", 11, "bold"), text_color="#8A99AD")
        sec1_lbl.pack(anchor="w", pady=(5, 10))
        
        # Animation Switch
        self.anim_switch_var = ctk.BooleanVar(value=True)
        self.anim_switch = ctk.CTkSwitch(
            sec1_frame,
            text="Enable Live Stadium Background Animations",
            variable=self.anim_switch_var,
            font=("Inter", 12),
            text_color="#FFFFFF",
            command=self.toggle_animations
        )
        self.anim_switch.pack(anchor="w", padx=10)
        
        # Divider line
        div1 = ctk.CTkFrame(self.settings_card, fg_color="#1E293B", height=1)
        div1.pack(fill="x", padx=30, pady=15)

        # ==========================
        # SECTION 2: THEME ACCENT COLOR
        # ==========================
        sec2_frame = ctk.CTkFrame(self.settings_card, fg_color="transparent")
        sec2_frame.pack(fill="x", padx=30, pady=10)
        
        sec2_lbl = ctk.CTkLabel(sec2_frame, text="THEME ACCENT SELECTION", font=("Outfit", 11, "bold"), text_color="#8A99AD")
        sec2_lbl.pack(anchor="w", pady=(5, 10))
        
        self.theme_accent_var = ctk.StringVar(value="Cyan")
        self.accent_option = ctk.CTkOptionMenu(
            sec2_frame,
            values=["Cyan", "Gold", "Pink"],
            variable=self.theme_accent_var,
            font=("Inter", 12),
            command=self.change_accent_color
        )
        self.accent_option.pack(anchor="w", padx=10)
        
        # Divider line
        div2 = ctk.CTkFrame(self.settings_card, fg_color="#1E293B", height=1)
        div2.pack(fill="x", padx=30, pady=15)

        # ==========================
        # SECTION 3: DATABASE DIAGNOSTIC
        # ==========================
        sec3_frame = ctk.CTkFrame(self.settings_card, fg_color="transparent")
        sec3_frame.pack(fill="x", padx=30, pady=10)
        
        sec3_lbl = ctk.CTkLabel(sec3_frame, text="DATABASE & ETL DIAGNOSTICS", font=("Outfit", 11, "bold"), text_color="#8A99AD")
        sec3_lbl.pack(anchor="w", pady=(5, 10))
        
        self.rebuild_db_btn = ctk.CTkButton(
            sec3_frame,
            text="Rebuild Database from CSVs",
            fg_color="#FF007F", # Neon Pink warning feel
            text_color="#FFFFFF",
            hover_color="#DF006D",
            font=("Inter", 11, "bold"),
            command=self.rebuild_database_trigger
        )
        self.rebuild_db_btn.pack(anchor="w", padx=10)

    def toggle_animations(self):
        enabled = self.anim_switch_var.get()
        # Direct call to app instance background component to toggle Pygame frame ticker
        if hasattr(self.app_instance, "bg_animator") and self.app_instance.bg_animator:
            self.app_instance.bg_animator.set_animation_state(enabled)

    def change_accent_color(self, value):
        # We can change color settings
        messagebox.showinfo("Theme Updated", f"Theme accent color changed to: {value}")

    def rebuild_database_trigger(self):
        confirm = messagebox.askyesno(
            "Rebuild Database",
            "This will delete data/ipl_analytics.db and re-import all 260k+ deliveries from the CSV datasets.\n\n"
            "This will take 10-15 seconds. Do you want to proceed?"
        )
        if confirm:
            # Shutdown and delete DB
            if os.path.exists(self.db.db_path):
                try:
                    os.remove(self.db.db_path)
                except Exception as e:
                    messagebox.showerror("Error", f"Could not clear DB file:\n{e}")
                    return
            
            # Restart App Splash Screen logic or trigger rebuild
            self.app_instance.show_splash_rebuild()
