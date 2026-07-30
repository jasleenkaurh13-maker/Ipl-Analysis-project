import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from charts.theme import apply_chart_theme, THEME_COLORS

class BowlingAnalyticsPage(ctk.CTkScrollableFrame):
    def __init__(self, parent, db, **kwargs):
        super().__init__(parent, fg_color="transparent", label_text="", **kwargs)
        self.db = db
        self.chart_canvases = []
        self.active_season = "All"
        
        # Grid layout matching Batting Analytics page
        self.top_container = ctk.CTkFrame(self, fg_color="transparent")
        self.top_container.pack(fill="x", padx=10, pady=10)
        
        self.top_container.grid_columnconfigure(0, weight=3)
        self.top_container.grid_columnconfigure(1, weight=7)
        
        # 1. Left Side: Purple Cap Card & Filters
        self.left_panel = ctk.CTkFrame(self.top_container, fg_color="transparent")
        self.left_panel.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        
        # Purple Cap Card
        self.purple_cap_card = ctk.CTkFrame(
            self.left_panel, 
            fg_color="#8A55F7", # IPL Purple Cap violet/purple
            corner_radius=12,
            border_width=2,
            border_color="#FFFFFF",
            height=180
        )
        self.purple_cap_card.pack(fill="x", pady=(0, 10))
        
        self.pc_title = ctk.CTkLabel(
            self.purple_cap_card,
            text="💜 PURPLE CAP LEADER",
            font=("Outfit", 12, "bold"),
            text_color="#FFFFFF"
        )
        self.pc_title.pack(pady=(10, 2))
        
        self.pc_name = ctk.CTkLabel(
            self.purple_cap_card,
            text="Loading...",
            font=("Outfit", 20, "bold"),
            text_color="#FFFFFF"
        )
        self.pc_name.pack(pady=2)
        
        self.pc_stats = ctk.CTkLabel(
            self.purple_cap_card,
            text="Wickets: 0 | Econ: 0.0",
            font=("Inter", 12, "bold"),
            text_color="#FFFFFF"
        )
        self.pc_stats.pack(pady=(2, 10))
        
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
            text="BOWLING FILTERS",
            font=("Outfit", 12, "bold"),
            text_color="#A855F7"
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
            text="IPL BOWLER LEADERBOARD",
            font=("Outfit", 13, "bold"),
            text_color="#E2E8F0"
        )
        table_title.pack(anchor="w", padx=15, pady=8)
        
        # Create Treeview Style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Bowling.Treeview",
            background="#0E1E38",
            foreground="#E2E8F0",
            rowheight=26,
            fieldbackground="#0E1E38",
            font=("Inter", 10)
        )
        style.map(
            "Bowling.Treeview",
            background=[('selected', '#122543')],
            foreground=[('selected', '#A855F7')]
        )
        style.configure(
            "Bowling.Treeview.Heading",
            background="#060F24",
            foreground="#FFFFFF",
            font=("Inter", 10, "bold")
        )
        
        # Columns definition
        self.cols = ("Player", "Team", "Mat", "Wkts", "Avg", "Econ", "SR", "Dots %", "Best")
        self.tree = ttk.Treeview(
            self.table_frame,
            columns=self.cols,
            show="headings",
            style="Bowling.Treeview"
        )
        
        col_widths = {
            "Player": 130, "Team": 110, "Mat": 45, "Wkts": 50, "Avg": 50, 
            "Econ": 50, "SR": 50, "Dots %": 55, "Best": 60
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
        df = self.db.get_bowling_stats(season=season, team=team, limit=50)
        
        # 2. Clear Treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # 3. Populate Treeview & Get Leader
        leader_name = "N/A"
        leader_wkts = 0
        leader_econ = 0.0
        
        if not df.empty:
            leader = df.iloc[0]
            leader_name = leader["player_name"]
            leader_wkts = int(leader["wickets"])
            leader_econ = float(leader["economy"])
            
            for index, row in df.iterrows():
                self.tree.insert("", "end", values=(
                    row["player_name"],
                    row["team_name"],
                    row["matches"],
                    int(row["wickets"]),
                    row["average"],
                    row["economy"],
                    row["strike_rate"],
                    f"{row['dot_ball_percent']}%",
                    row["best_figures"]
                ))
                
        # 4. Update Purple Cap display
        self.pc_name.configure(text=leader_name)
        self.pc_stats.configure(text=f"Wickets: {leader_wkts} | Econ: {leader_econ:.2f}")
        
        # 5. Redraw Bowling Charts
        for canvas in self.chart_canvases:
            canvas.get_tk_widget().destroy()
        self.chart_canvases.clear()
        
        plt.close("all")
        
        if not df.empty:
            # Chart 1: Top 10 wicket-takers (Bar Chart)
            self.draw_top_wickets_chart(df.head(10))
            # Chart 2: Wickets trends (Line Chart)
            self.draw_wicket_trends_chart()

    def draw_top_wickets_chart(self, top_df):
        fig, ax = plt.subplots(figsize=(5, 3.5))
        
        ax.barh(top_df["player_name"], top_df["wickets"], color=THEME_COLORS["purple"], height=0.6)
        ax.set_title("Top 10 Bowlers by Wickets")
        ax.set_xlabel("Wickets")
        ax.invert_yaxis()
        
        apply_chart_theme(fig, ax)
        
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame_left)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        self.chart_canvases.append(canvas)

    def draw_wicket_trends_chart(self):
        fig, ax = plt.subplots(figsize=(5, 3.5))
        
        conn = self.db.get_connection()
        query = """
            SELECT m.season, COUNT(*) as total_wickets
            FROM Deliveries d
            JOIN Matches m ON d.match_id = m.id
            WHERE d.is_wicket = 1 AND d.dismissal_kind NOT IN ('run out', 'retired hurt', 'obstructing the field', 'retired out')
            GROUP BY m.season
            ORDER BY m.season ASC
        """
        trends_df = pd.read_sql_query(query, conn)
        conn.close()
        
        if not trends_df.empty:
            ax.plot(trends_df["season"].astype(str), trends_df["total_wickets"], color=THEME_COLORS["green"], marker="s", linewidth=2.5)
            ax.set_title("IPL Total Wickets Trend (Season Wise)")
            ax.set_xlabel("Season")
            ax.set_ylabel("Total Wickets Taken")
            ax.tick_params(axis="x", labelrotation=45)
            
        apply_chart_theme(fig, ax)
        
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame_right)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        self.chart_canvases.append(canvas)
