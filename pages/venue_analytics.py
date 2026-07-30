import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from charts.theme import apply_chart_theme, THEME_COLORS

class VenueAnalyticsPage(ctk.CTkScrollableFrame):
    def __init__(self, parent, db, **kwargs):
        super().__init__(parent, fg_color="transparent", label_text="", **kwargs)
        self.db = db
        self.chart_canvases = []
        
        # Configure layout: top split, bottom chart
        self.top_container = ctk.CTkFrame(self, fg_color="transparent")
        self.top_container.pack(fill="x", padx=10, pady=10)
        
        self.top_container.grid_columnconfigure(0, weight=4) # Venue Stats Cards
        self.top_container.grid_columnconfigure(1, weight=6) # Top Venues List
        
        # 1. Left Side: Venue Selector & Statistics
        self.left_panel = ctk.CTkFrame(self.top_container, fg_color="transparent")
        self.left_panel.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        
        # Selector
        self.selector_card = ctk.CTkFrame(self.left_panel, fg_color="#0E1E38", corner_radius=12)
        self.selector_card.pack(fill="x", pady=(0, 10))
        
        lbl = ctk.CTkLabel(self.selector_card, text="SELECT STADIUM / VENUE", font=("Outfit", 12, "bold"), text_color="#00F0FF")
        lbl.pack(pady=(12, 2))
        
        self.venue_var = ctk.StringVar(value="All")
        self.venue_dropdown = ctk.CTkComboBox(
            self.selector_card,
            values=[],
            variable=self.venue_var,
            width=240,
            font=("Inter", 12),
            command=self.refresh_venue
        )
        self.venue_dropdown.pack(pady=(2, 15))
        
        # Stats Details
        self.stats_card = ctk.CTkFrame(
            self.left_panel,
            fg_color="#0E1E38",
            border_color="#1E293B",
            border_width=1,
            corner_radius=12
        )
        self.stats_card.pack(fill="x")
        
        # Create stats rows in left card
        self.lbl_high = self.create_stat_row(self.stats_card, "Highest Innings Score:", "0")
        self.lbl_low = self.create_stat_row(self.stats_card, "Lowest Innings Score:", "0")
        self.lbl_avg = self.create_stat_row(self.stats_card, "Avg 1st Innings Runs:", "0.0")
        self.lbl_bat_pct = self.create_stat_row(self.stats_card, "Batting First Win %:", "0.0%")
        self.lbl_chase_pct = self.create_stat_row(self.stats_card, "Chasing Win %:", "0.0%")

        # 2. Right Side: Top Venues Leaderboard (Matches hosted)
        self.table_card = ctk.CTkFrame(
            self.top_container,
            fg_color="#0E1E38",
            border_color="#1E293B",
            border_width=1,
            corner_radius=12
        )
        self.table_card.grid(row=0, column=1, sticky="nsew")
        
        table_title = ctk.CTkLabel(self.table_card, text="TOP HOSTING IPL VENUES", font=("Outfit", 13, "bold"), text_color="#E2E8F0")
        table_title.pack(anchor="w", padx=15, pady=8)
        
        # Treeview styling
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Venue.Treeview",
            background="#0E1E38",
            foreground="#E2E8F0",
            rowheight=26,
            fieldbackground="#0E1E38",
            font=("Inter", 10)
        )
        style.map(
            "Venue.Treeview",
            background=[('selected', '#122543')],
            foreground=[('selected', '#00F0FF')]
        )
        style.configure(
            "Venue.Treeview.Heading",
            background="#060F24",
            foreground="#FFFFFF",
            font=("Inter", 10, "bold")
        )
        
        self.tree = ttk.Treeview(self.table_card, columns=("Rank", "Venue Stadium", "Matches Hosted"), show="headings", style="Venue.Treeview")
        self.tree.heading("Rank", text="Rank")
        self.tree.heading("Venue Stadium", text="Venue Stadium")
        self.tree.heading("Matches Hosted", text="Matches Hosted")
        
        self.tree.column("Rank", width=50, anchor="center")
        self.tree.column("Venue Stadium", width=220, anchor="w")
        self.tree.column("Matches Hosted", width=100, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Bottom Side: Chart split
        self.chart_card = ctk.CTkFrame(
            self,
            fg_color="#0E1E38",
            border_color="#1E293B",
            border_width=1,
            corner_radius=12
        )
        self.chart_card.pack(fill="x", padx=10, pady=10)
        
        # Initialize
        self.populate_venues()

    def create_stat_row(self, parent, label, val):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=15, pady=6)
        
        lbl_lbl = ctk.CTkLabel(row, text=label, font=("Inter", 12), text_color="#8A99AD")
        lbl_lbl.pack(side="left")
        
        val_lbl = ctk.CTkLabel(row, text=val, font=("Outfit", 13, "bold"), text_color="#FFFFFF")
        val_lbl.pack(side="right")
        return val_lbl

    def populate_venues(self):
        venues = self.db.get_venue_list()
        self.venue_dropdown.configure(values=["All"] + venues)
        self.venue_var.set("All")
        self.refresh_venue("All")

    def refresh_venue(self, venue_name):
        # 1. Fetch Venue Stats
        stats = self.db.get_venue_stats(venue_name)
        
        # 2. Update stats labels
        self.lbl_high.configure(text=str(stats["highest_score"]))
        self.lbl_low.configure(text=str(stats["lowest_score"]))
        self.lbl_avg.configure(text=f"{stats['avg_first_innings']:.1f} Runs")
        self.lbl_bat_pct.configure(text=f"{stats['bat_first_pct']:.1f}%")
        self.lbl_chase_pct.configure(text=f"{stats['chasing_pct']:.1f}%")
        
        # 3. Populate leaderboard
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        for idx, (venue, count) in enumerate(stats["top_venues"]):
            self.tree.insert("", "end", values=(idx + 1, venue, count))
            
        # 4. Redraw Pie Chart
        for canvas in self.chart_canvases:
            canvas.get_tk_widget().destroy()
        self.chart_canvases.clear()
        
        plt.close("all")
        self.draw_venue_chart(stats, venue_name)

    def draw_venue_chart(self, stats, venue_name):
        fig, ax = plt.subplots(figsize=(10, 3.5))
        
        labels = ["BATTING FIRST WINS", "CHASING WINS"]
        values = [stats["bat_first_pct"], stats["chasing_pct"]]
        colors = [THEME_COLORS["cyan"], THEME_COLORS["pink"]]
        
        wedges, texts, autotexts = ax.pie(
            values,
            labels=labels,
            autopct="%1.1f%%",
            startangle=90,
            colors=colors,
            textprops=dict(color=THEME_COLORS["text"], weight="bold")
        )
        
        for autotext in autotexts:
            autotext.set_color("#0A1931")
            autotext.set_weight("bold")
            
        ax.set_title(f"Match Results Analysis: {venue_name.upper()}")
        apply_chart_theme(fig, ax)
        ax.grid(False)
        
        canvas = FigureCanvasTkAgg(fig, master=self.chart_card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        self.chart_canvases.append(canvas)
