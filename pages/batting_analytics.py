import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from charts.theme import apply_chart_theme, THEME_COLORS

class BattingAnalyticsPage(ctk.CTkScrollableFrame):
    def __init__(self, parent, db, **kwargs):
        super().__init__(parent, fg_color="transparent", label_text="", **kwargs)
        self.db = db
        self.chart_canvases = []
        self.active_season = "All"
        
        # Configure layout: top row for info/filters and table, bottom row for charts
        self.top_container = ctk.CTkFrame(self, fg_color="transparent")
        self.top_container.pack(fill="x", padx=10, pady=10)
        
        self.top_container.grid_columnconfigure(0, weight=3) # Highlight card / filters
        self.top_container.grid_columnconfigure(1, weight=7) # Stats Table
        
        # 1. Left Side: Orange Cap Highlight & Filters
        self.left_panel = ctk.CTkFrame(self.top_container, fg_color="transparent")
        self.left_panel.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        
        # Orange Cap Card
        self.orange_cap_card = ctk.CTkFrame(
            self.left_panel, 
            fg_color="#FDB913", # IPL Orange Cap goldish orange
            corner_radius=12,
            border_width=2,
            border_color="#FFFFFF",
            height=180
        )
        self.orange_cap_card.pack(fill="x", pady=(0, 10))
        
        self.oc_title = ctk.CTkLabel(
            self.orange_cap_card,
            text="🍊 ORANGE CAP LEADER",
            font=("Outfit", 12, "bold"),
            text_color="#0A1931"
        )
        self.oc_title.pack(pady=(10, 2))
        
        self.oc_name = ctk.CTkLabel(
            self.orange_cap_card,
            text="Loading...",
            font=("Outfit", 20, "bold"),
            text_color="#0A1931"
        )
        self.oc_name.pack(pady=2)
        
        self.oc_stats = ctk.CTkLabel(
            self.orange_cap_card,
            text="Runs: 0 | SR: 0.0",
            font=("Inter", 12, "bold"),
            text_color="#0A1931"
        )
        self.oc_stats.pack(pady=(2, 10))
        
        # Filters Frame
        self.filters_card = ctk.CTkFrame(
            self.left_panel,
            fg_color="#0E1E38",
            border_color="#1E293B",
            border_width=1,
            corner_radius=12
        )
        self.filters_card.pack(fill="x")
        
        filter_title = ctk.CTkLabel(
            self.filters_card,
            text="BATTING FILTERS",
            font=("Outfit", 12, "bold"),
            text_color="#00F0FF"
        )
        filter_title.pack(pady=8)
        
        # Team Dropdown Filter
        team_lbl = ctk.CTkLabel(self.filters_card, text="Select Team:", font=("Inter", 11), text_color="#8A99AD")
        team_lbl.pack(anchor="w", padx=15, pady=1)
        
        self.team_var = ctk.StringVar(value="All")
        teams_list = ["All"] + [t["name"] for t in self.db.get_team_list()]
        self.team_dropdown = ctk.CTkComboBox(
            self.filters_card,
            values=teams_list,
            variable=self.team_var,
            font=("Inter", 12),
            command=self.apply_filters
        )
        self.team_dropdown.pack(fill="x", padx=15, pady=(0, 10))
        
        # 2. Right Side: Treeview Data Table
        self.table_frame = ctk.CTkFrame(
            self.top_container,
            fg_color="#0E1E38",
            border_color="#1E293B",
            border_width=1,
            corner_radius=12
        )
        self.table_frame.grid(row=0, column=1, sticky="nsew")
        
        # Title of Table
        table_title = ctk.CTkLabel(
            self.table_frame,
            text="IPL BATSMEN LEADERBOARD",
            font=("Outfit", 13, "bold"),
            text_color="#E2E8F0"
        )
        table_title.pack(anchor="w", padx=15, pady=8)
        
        # Create Treeview Style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Batting.Treeview",
            background="#0E1E38",
            foreground="#E2E8F0",
            rowheight=26,
            fieldbackground="#0E1E38",
            font=("Inter", 10)
        )
        style.map(
            "Batting.Treeview",
            background=[('selected', '#122543')],
            foreground=[('selected', '#00F0FF')]
        )
        style.configure(
            "Batting.Treeview.Heading",
            background="#060F24",
            foreground="#FFFFFF",
            font=("Inter", 10, "bold")
        )
        
        # Columns definition
        self.cols = ("Player", "Team", "Mat", "Runs", "Avg", "SR", "HS", "100s", "50s", "4s", "6s")
        self.tree = ttk.Treeview(
            self.table_frame,
            columns=self.cols,
            show="headings",
            style="Batting.Treeview"
        )
        
        col_widths = {
            "Player": 130, "Team": 110, "Mat": 45, "Runs": 55, "Avg": 50, 
            "SR": 55, "HS": 45, "100s": 45, "50s": 45, "4s": 40, "6s": 40
        }
        for col in self.cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=col_widths.get(col, 50), anchor="center" if col != "Player" else "w")
            
        self.tree.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Bottom Side: Charts container (1 row, 2 columns)
        self.charts_container = ctk.CTkFrame(self, fg_color="transparent")
        self.charts_container.pack(fill="x", padx=10, pady=10)
        self.charts_container.grid_columnconfigure((0, 1), weight=1)
        
        self.chart_frame_left = ctk.CTkFrame(self.charts_container, fg_color="#0E1E38", border_color="#1E293B", border_width=1, corner_radius=12)
        self.chart_frame_left.grid(row=0, column=0, padx=(0, 8), pady=5, sticky="nsew")
        
        self.chart_frame_right = ctk.CTkFrame(self.charts_container, fg_color="#0E1E38", border_color="#1E293B", border_width=1, corner_radius=12)
        self.chart_frame_right.grid(row=0, column=1, padx=(8, 0), pady=5, sticky="nsew")

    def apply_filters(self, *args):
        self.refresh(self.active_season)

    def refresh(self, season):
        self.active_season = season
        team = self.team_var.get()
        
        # 1. Fetch Stats from DB
        df = self.db.get_batting_stats(season=season, team=team, limit=50)
        
        # 2. Clear Treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # 3. Populate Treeview & Get Leader
        leader_name = "N/A"
        leader_runs = 0
        leader_sr = 0.0
        
        if not df.empty:
            # Top row is the leader
            leader = df.iloc[0]
            leader_name = leader["player_name"]
            leader_runs = int(leader["runs"])
            leader_sr = float(leader["strike_rate"])
            
            for index, row in df.iterrows():
                self.tree.insert("", "end", values=(
                    row["player_name"],
                    row["team_name"],
                    row["matches"],
                    f"{int(row['runs']):,}",
                    row["average"],
                    row["strike_rate"],
                    int(row["highest_score"]),
                    int(row["hundreds"]),
                    int(row["fifties"]),
                    int(row["fours"]),
                    int(row["sixes"])
                ))
                
        # 4. Update Orange Cap display
        self.oc_name.configure(text=leader_name)
        self.oc_stats.configure(text=f"Runs: {leader_runs:,} | SR: {leader_sr:.1f}")
        
        # 5. Redraw Batting Charts
        for canvas in self.chart_canvases:
            canvas.get_tk_widget().destroy()
        self.chart_canvases.clear()
        
        plt.close("all")
        
        if not df.empty:
            # Chart 1: Top 10 run-scorers (Bar Chart)
            self.draw_top_scorers_chart(df.head(10))
            # Chart 2: Season wise run trends (Line Chart)
            self.draw_run_trends_chart()

    def draw_top_scorers_chart(self, top_df):
        fig, ax = plt.subplots(figsize=(5, 3.5))
        
        # Plot top scorers horizontally
        ax.barh(top_df["player_name"], top_df["runs"], color=THEME_COLORS["cyan"], height=0.6)
        ax.set_title("Top 10 Scored Runs")
        ax.set_xlabel("Runs")
        ax.invert_yaxis() # Highest runs on top
        
        apply_chart_theme(fig, ax)
        
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame_left)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        self.chart_canvases.append(canvas)

    def draw_run_trends_chart(self):
        fig, ax = plt.subplots(figsize=(5, 3.5))
        
        # Query total runs per season
        conn = self.db.get_connection()
        query = """
            SELECT m.season, SUM(d.total_runs) as total_runs
            FROM Deliveries d
            JOIN Matches m ON d.match_id = m.id
            GROUP BY m.season
            ORDER BY m.season ASC
        """
        trends_df = pd.read_sql_query(query, conn)
        conn.close()
        
        if not trends_df.empty:
            ax.plot(trends_df["season"].astype(str), trends_df["total_runs"], color=THEME_COLORS["pink"], marker="o", linewidth=2.5)
            ax.set_title("IPL Total Runs Trend (Season Wise)")
            ax.set_xlabel("Season")
            ax.set_ylabel("Total Runs Scored")
            # Rotate x-axis labels if needed
            ax.tick_params(axis="x", labelrotation=45)
            
        apply_chart_theme(fig, ax)
        
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame_right)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        self.chart_canvases.append(canvas)
