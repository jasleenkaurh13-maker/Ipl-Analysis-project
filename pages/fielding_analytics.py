import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from charts.theme import apply_chart_theme, THEME_COLORS

class FieldingAnalyticsPage(ctk.CTkScrollableFrame):
    def __init__(self, parent, db, **kwargs):
        super().__init__(parent, fg_color="transparent", label_text="", **kwargs)
        self.db = db
        self.chart_canvases = []
        self.active_season = "All"
        
        # Grid layout matching other analytics pages
        self.top_container = ctk.CTkFrame(self, fg_color="transparent")
        self.top_container.pack(fill="x", padx=10, pady=10)
        
        self.top_container.grid_columnconfigure(0, weight=3)
        self.top_container.grid_columnconfigure(1, weight=7)
        
        # 1. Left Side: Impact Score Info & Filters
        self.left_panel = ctk.CTkFrame(self.top_container, fg_color="transparent")
        self.left_panel.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        
        # Impact Score explanation card
        self.formula_card = ctk.CTkFrame(
            self.left_panel, 
            fg_color="#0E1E38",
            border_color="#00F0FF", # Cyan border
            border_width=2,
            corner_radius=12
        )
        self.formula_card.pack(fill="x", pady=(0, 10))
        
        self.formula_title = ctk.CTkLabel(
            self.formula_card,
            text="⚡ FIELDING IMPACT SCORE",
            font=("Outfit", 12, "bold"),
            text_color="#00F0FF"
        )
        self.formula_title.pack(pady=(12, 5))
        
        formula_text = (
            "A specialized sports metric designed to value fielding contribution:\n\n"
            "• Catch: +10 pts\n"
            "• Run Out: +15 pts\n"
            "• Stumping: +20 pts\n\n"
            "Formula:\n"
            "Impact = (10 × Catches) +\n"
            "(15 × Run Outs) + (20 × Stumpings)"
        )
        self.formula_body = ctk.CTkLabel(
            self.formula_card,
            text=formula_text,
            font=("Inter", 11),
            text_color="#8A99AD",
            justify="left"
        )
        self.formula_body.pack(padx=15, pady=(0, 15))
        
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
            text="FIELDING FILTERS",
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
        
        table_title = ctk.CTkLabel(
            self.table_frame,
            text="IPL FIELDERS LEADERBOARD",
            font=("Outfit", 13, "bold"),
            text_color="#E2E8F0"
        )
        table_title.pack(anchor="w", padx=15, pady=8)
        
        # Style Treeview
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Fielding.Treeview",
            background="#0E1E38",
            foreground="#E2E8F0",
            rowheight=26,
            fieldbackground="#0E1E38",
            font=("Inter", 10)
        )
        style.map(
            "Fielding.Treeview",
            background=[('selected', '#122543')],
            foreground=[('selected', '#00F0FF')]
        )
        style.configure(
            "Fielding.Treeview.Heading",
            background="#060F24",
            foreground="#FFFFFF",
            font=("Inter", 10, "bold")
        )
        
        # Columns
        self.cols = ("Rank", "Player", "Team", "Catches", "Run Outs", "Stumpings", "Impact Score")
        self.tree = ttk.Treeview(
            self.table_frame,
            columns=self.cols,
            show="headings",
            style="Fielding.Treeview"
        )
        
        col_widths = {
            "Rank": 45, "Player": 130, "Team": 110, "Catches": 65, 
            "Run Outs": 75, "Stumpings": 75, "Impact Score": 90
        }
        for col in self.cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=col_widths.get(col, 60), anchor="center" if col != "Player" else "w")
            
        self.tree.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Bottom Side: Chart container (Full width)
        self.chart_card = ctk.CTkFrame(
            self,
            fg_color="#0E1E38",
            border_color="#1E293B",
            border_width=1,
            corner_radius=12
        )
        self.chart_card.pack(fill="x", padx=10, pady=10)

    def apply_filters(self, *args):
        self.refresh(self.active_season)

    def refresh(self, season):
        self.active_season = season
        team = self.team_var.get()
        
        # 1. Fetch Stats from DB
        df = self.db.get_fielding_stats(season=season, team=team, limit=50)
        
        # 2. Clear Treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # 3. Populate Treeview
        if not df.empty:
            for idx, row in df.iterrows():
                self.tree.insert("", "end", values=(
                    idx + 1,
                    row["player_name"],
                    row["team_name"],
                    int(row["catches"]),
                    int(row["run_outs"]),
                    int(row["stumpings"]),
                    int(row["fielding_impact"])
                ))
                
        # 4. Redraw Chart
        for canvas in self.chart_canvases:
            canvas.get_tk_widget().destroy()
        self.chart_canvases.clear()
        
        plt.close("all")
        
        if not df.empty:
            self.draw_fielding_chart(df.head(10))

    def draw_fielding_chart(self, top_df):
        fig, ax = plt.subplots(figsize=(10, 3.8))
        
        # Horizontal bar chart of top fielders ranked by impact score
        ax.barh(top_df["player_name"], top_df["fielding_impact"], color=THEME_COLORS["green"], height=0.6)
        ax.set_title("Top 10 Fielders by Impact Score")
        ax.set_xlabel("Impact Score (Catches×10 + RunOuts×15 + Stumpings×20)")
        ax.invert_yaxis()
        
        apply_chart_theme(fig, ax)
        
        canvas = FigureCanvasTkAgg(fig, master=self.chart_card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        self.chart_canvases.append(canvas)
