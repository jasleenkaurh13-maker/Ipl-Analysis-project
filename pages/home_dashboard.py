import customtkinter as ctk
from components.kpi_card import KPICard
from charts.team_wins import show_team_wins
from charts.player_of_match import show_player_of_match
from charts.toss_analysis import show_toss_analysis
from charts.venue_analysis import show_venue_analysis
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

class HomeDashboardPage(ctk.CTkScrollableFrame):
    def __init__(self, parent, db, **kwargs):
        super().__init__(
            parent,
            fg_color="transparent",  # Let the animated bg show through
            label_text="",
            **kwargs
        )
        self.db = db
        self.chart_canvases = []
        
        # KPI Row container
        self.kpi_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.kpi_frame.pack(fill="x", padx=10, pady=10)
        
        # Configure columns for 7 KPI cards
        for col in range(7):
            self.kpi_frame.grid_columnconfigure(col, weight=1)
            
        self.kpis = {}
        kpi_defs = [
            ("Matches", "matches", "🏟", "#00F0FF"),
            ("Teams", "teams", "👥", "#FF007F"),
            ("Players", "players", "⭐", "#FFD700"),
            ("Runs", "runs", "🏏", "#00FF87"),
            ("Wickets", "wickets", "🎯", "#A855F7"),
            ("Fours (4s)", "fours", "💥", "#FF822A"),
            ("Sixes (6s)", "sixes", "🚀", "#FF3333")
        ]
        
        for idx, (label, key, icon, color) in enumerate(kpi_defs):
            card = KPICard(self.kpi_frame, label, 0, icon=icon, glow_color=color)
            card.grid(row=0, column=idx, padx=6, pady=5, sticky="ew")
            self.kpis[key] = card
            
        # Charts container (2x2 Grid)
        self.charts_grid = ctk.CTkFrame(self, fg_color="transparent")
        self.charts_grid.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.charts_grid.grid_columnconfigure((0, 1), weight=1)
        self.charts_grid.grid_rowconfigure((0, 1), weight=1)
        
        # Setup four chart containers (glassmorphic frames)
        self.chart_frames = []
        for row in range(2):
            for col in range(2):
                frame = ctk.CTkFrame(
                    self.charts_grid,
                    fg_color="#0E1E38",
                    border_color="#1E293B",
                    border_width=1,
                    corner_radius=12
                )
                frame.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
                self.chart_frames.append(frame)

    def refresh(self, season):
        """Fetches fresh dashboard data for the selected season and redraws KPIs and charts."""
        # 1. Update KPI stats
        kpi_data = self.db.get_kpi_stats(season)
        for key, card in self.kpis.items():
            val = kpi_data[key]
            card.update_value(f"{val:,}" if isinstance(val, (int, float)) else val)
            
        # 2. Clear old chart canvases
        for canvas in self.chart_canvases:
            canvas.get_tk_widget().destroy()
        self.chart_canvases.clear()
        
        # Close previous figures to release memory
        plt.close("all")
        
        # 3. Query filtered matches dataset
        conn = self.db.get_connection()
        if season == "All":
            matches_df = pd_read_query = pd_read_matches(conn)
        else:
            matches_df = pd_read_query = pd_read_matches_season(conn, season)
        conn.close()
        
        if matches_df.empty:
            return
            
        # Draw Charts inside respective frames
        # Chart 1: Wins
        fig1 = show_team_wins(matches_df)
        self.embed_chart(fig1, self.chart_frames[0])
        
        # Chart 2: Player of the Match
        fig2 = show_player_of_match(matches_df)
        self.embed_chart(fig2, self.chart_frames[1])
        
        # Chart 3: Toss Analysis
        fig3 = show_toss_analysis(matches_df)
        self.embed_chart(fig3, self.chart_frames[2])
        
        # Chart 4: Venue Analysis
        fig4 = show_venue_analysis(matches_df)
        self.embed_chart(fig4, self.chart_frames[3])

    def embed_chart(self, fig, parent_frame):
        canvas = FigureCanvasTkAgg(fig, master=parent_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        self.chart_canvases.append(canvas)

# Helper function to load matches safely
def pd_read_matches(conn):
    import pandas as pd
    return pd.read_sql_query("SELECT * FROM Matches", conn)

def pd_read_matches_season(conn, season):
    import pandas as pd
    return pd.read_sql_query("SELECT * FROM Matches WHERE season = ?", conn, params=[int(season)])
