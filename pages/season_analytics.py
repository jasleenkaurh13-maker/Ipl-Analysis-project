import tkinter as tk
import customtkinter as ctk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from charts.team_wins import show_team_wins
from charts.player_of_match import show_player_of_match
from charts.theme import apply_chart_theme

class SeasonAnalyticsPage(ctk.CTkScrollableFrame):
    def __init__(self, parent, db, **kwargs):
        super().__init__(parent, fg_color="transparent", label_text="", **kwargs)
        self.db = db
        self.chart_canvases = []
        self.active_season = "2024" # Default to latest season
        
        # Season Selector
        self.selector_frame = ctk.CTkFrame(self, fg_color="#0E1E38", corner_radius=12)
        self.selector_frame.pack(fill="x", padx=10, pady=(5, 10))
        
        lbl = ctk.CTkLabel(self.selector_frame, text="🏆 SELECT IPL SEASON TO ANALYZE:", font=("Outfit", 12, "bold"), text_color="#00F0FF")
        lbl.pack(side="left", padx=15, pady=10)
        
        self.season_var = ctk.StringVar(value="2024")
        self.season_dropdown = ctk.CTkComboBox(
            self.selector_frame,
            values=[],
            variable=self.season_var,
            width=150,
            font=("Inter", 12),
            command=self.refresh
        )
        self.season_dropdown.pack(side="left", padx=10, pady=10)
        
        # ==========================
        # CHAMPIONS PROFILE BANNER
        # ==========================
        self.banner = ctk.CTkFrame(
            self,
            fg_color="#0E1E38",
            border_color="#FFD700", # Gold border
            border_width=2,
            corner_radius=12
        )
        self.banner.pack(fill="x", padx=10, pady=5)
        
        self.banner.grid_columnconfigure((0, 1), weight=1)
        self.banner.grid_rowconfigure(0, weight=1)
        
        # Champion Display
        self.champ_frame = ctk.CTkFrame(self.banner, fg_color="transparent")
        self.champ_frame.grid(row=0, column=0, padx=20, pady=15, sticky="nsew")
        
        self.champ_title = ctk.CTkLabel(self.champ_frame, text="🏆 SEASON CHAMPIONS", font=("Outfit", 11, "bold"), text_color="#FFD700")
        self.champ_title.pack(anchor="w")
        self.champ_lbl = ctk.CTkLabel(self.champ_frame, text="Loading...", font=("Outfit", 22, "bold"), text_color="#FFFFFF")
        self.champ_lbl.pack(anchor="w", pady=2)
        
        # Runner Up Display
        self.runner_frame = ctk.CTkFrame(self.banner, fg_color="transparent")
        self.runner_frame.grid(row=0, column=1, padx=20, pady=15, sticky="nsew")
        
        self.runner_title = ctk.CTkLabel(self.runner_frame, text="🥈 RUNNER UP", font=("Outfit", 11, "bold"), text_color="#8A99AD")
        self.runner_title.pack(anchor="w")
        self.runner_lbl = ctk.CTkLabel(self.runner_frame, text="Loading...", font=("Outfit", 20, "bold"), text_color="#E2E8F0")
        self.runner_lbl.pack(anchor="w", pady=2)

        # ==========================
        # STATS GRID: Orange/Purple Cap & Totals
        # ==========================
        self.kpi_grid = ctk.CTkFrame(self, fg_color="transparent")
        self.kpi_grid.pack(fill="x", padx=10, pady=5)
        
        self.kpi_grid.grid_columnconfigure((0, 1, 2, 3), weight=1)
        self.kpi_grid.grid_rowconfigure((0, 1), weight=1)
        
        # Define KPI Widgets
        self.orange_lbl = self.create_kpi_card("🍊 Orange Cap Winner", 0, 0)
        self.purple_lbl = self.create_kpi_card("💜 Purple Cap Winner", 0, 1)
        self.runs_lbl = self.create_kpi_card("🏏 Season Total Runs", 0, 2)
        self.wickets_lbl = self.create_kpi_card("🎯 Season Total Wkts", 0, 3)
        self.sixes_lbl = self.create_kpi_card("🚀 Season Total 6s", 1, 0)
        self.fours_lbl = self.create_kpi_card("💥 Season Total 4s", 1, 1)
        
        # Empty cells grid alignments if needed or spanned widgets
        # Let's expand sixes and fours to span 2 columns each for balanced layout
        
        # Charts section
        self.charts_grid = ctk.CTkFrame(self, fg_color="transparent")
        self.charts_grid.pack(fill="both", expand=True, padx=10, pady=10)
        self.charts_grid.grid_columnconfigure((0, 1), weight=1)
        
        self.chart_frame_left = ctk.CTkFrame(self.charts_grid, fg_color="#0E1E38", border_color="#1E293B", border_width=1, corner_radius=12)
        self.chart_frame_left.grid(row=0, column=0, padx=(0, 8), pady=5, sticky="nsew")
        
        self.chart_frame_right = ctk.CTkFrame(self.charts_grid, fg_color="#0E1E38", border_color="#1E293B", border_width=1, corner_radius=12)
        self.chart_frame_right.grid(row=0, column=1, padx=(8, 0), pady=5, sticky="nsew")
        
        # Initialize
        self.populate_seasons()

    def create_kpi_card(self, title, row, col):
        card = ctk.CTkFrame(
            self.kpi_grid,
            fg_color="#0E1E38",
            border_color="#1E293B",
            border_width=1,
            corner_radius=12
        )
        card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        
        lbl_title = ctk.CTkLabel(card, text=title, font=("Inter", 11, "bold"), text_color="#8A99AD")
        lbl_title.pack(pady=(12, 2))
        
        lbl_val = ctk.CTkLabel(card, text="Loading...", font=("Outfit", 15, "bold"), text_color="#FFFFFF")
        lbl_val.pack(pady=(2, 12))
        return lbl_val

    def populate_seasons(self):
        seasons = self.db.get_season_list()
        self.season_dropdown.configure(values=seasons)
        if seasons:
            default_s = "2024" if "2024" in seasons else seasons[0]
            self.season_var.set(default_s)
            self.refresh(default_s)

    def refresh(self, season):
        self.active_season = season
        self.season_var.set(season)
        
        # 1. Fetch Season stats from DB
        stats = self.db.get_season_stats(season)
        
        # 2. Update display
        self.champ_lbl.configure(text=stats["champion"])
        self.runner_lbl.configure(text=stats["runner_up"])
        
        self.orange_lbl.configure(text=stats["orange_cap"])
        self.purple_lbl.configure(text=stats["purple_cap"])
        self.runs_lbl.configure(text=f"{stats['runs']:,}")
        self.wickets_lbl.configure(text=f"{stats['wickets']:,}")
        self.sixes_lbl.configure(text=f"{stats['sixes']:,}")
        self.fours_lbl.configure(text=f"{stats['fours']:,}")
        
        # Adjust layout grid cells for Row 1 to span nicely
        # (Since we have 4 columns, let sixes span 0-1 and fours span 2-3)
        self.sixes_lbl.master.grid(row=1, column=0, columnspan=2, sticky="nsew")
        self.fours_lbl.master.grid(row=1, column=2, columnspan=2, sticky="nsew")
        
        # 3. Draw Season charts
        for canvas in self.chart_canvases:
            canvas.get_tk_widget().destroy()
        self.chart_canvases.clear()
        
        plt.close("all")
        
        # Query matches df for specific season
        conn = self.db.get_connection()
        if season == "All":
            matches_df = pd.read_sql_query("SELECT * FROM Matches", conn)
        else:
            matches_df = pd.read_sql_query("SELECT * FROM Matches WHERE season = ?", conn, params=[int(season)])
        conn.close()
        
        if not matches_df.empty:
            # Chart 1: Wins
            fig1 = show_team_wins(matches_df)
            canvas1 = FigureCanvasTkAgg(fig1, master=self.chart_frame_left)
            canvas1.draw()
            canvas1.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
            self.chart_canvases.append(canvas1)
            
            # Chart 2: Player of the Match
            fig2 = show_player_of_match(matches_df)
            canvas2 = FigureCanvasTkAgg(fig2, master=self.chart_frame_right)
            canvas2.draw()
            canvas2.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
            self.chart_canvases.append(canvas2)
