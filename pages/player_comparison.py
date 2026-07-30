import tkinter as tk
import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from charts.theme import apply_chart_theme, THEME_COLORS

class PlayerComparisonPage(ctk.CTkScrollableFrame):
    def __init__(self, parent, db, **kwargs):
        super().__init__(parent, fg_color="transparent", label_text="", **kwargs)
        self.db = db
        self.chart_canvases = []
        
        # Grid structure: search selectors, comparison cards, visual comparison chart
        self.selectors_frame = ctk.CTkFrame(self, fg_color="#0E1E38", corner_radius=12)
        self.selectors_frame.pack(fill="x", padx=10, pady=10)
        
        # Configure columns: player 1, VS label, player 2
        self.selectors_frame.grid_columnconfigure((0, 2), weight=5)
        self.selectors_frame.grid_columnconfigure(1, weight=1)
        self.selectors_frame.grid_rowconfigure(0, weight=1)
        
        # Player 1 dropdown selector
        p1_container = ctk.CTkFrame(self.selectors_frame, fg_color="transparent")
        p1_container.grid(row=0, column=0, padx=15, pady=10, sticky="ew")
        
        p1_lbl = ctk.CTkLabel(p1_container, text="PLAYER 1", font=("Outfit", 12, "bold"), text_color="#00F0FF")
        p1_lbl.pack(anchor="w")
        
        self.p1_var = ctk.StringVar()
        self.p1_dropdown = ctk.CTkComboBox(p1_container, values=[], variable=self.p1_var, font=("Inter", 12), command=self.on_player_change)
        self.p1_dropdown.pack(fill="x", pady=5)
        
        # VS separator
        vs_lbl = ctk.CTkLabel(self.selectors_frame, text="VS", font=("Outfit", 22, "bold"), text_color="#FF007F")
        vs_lbl.grid(row=0, column=1, pady=10)
        
        # Player 2 dropdown selector
        p2_container = ctk.CTkFrame(self.selectors_frame, fg_color="transparent")
        p2_container.grid(row=0, column=2, padx=15, pady=10, sticky="ew")
        
        p2_lbl = ctk.CTkLabel(p2_container, text="PLAYER 2", font=("Outfit", 12, "bold"), text_color="#FFD700")
        p2_lbl.pack(anchor="w")
        
        self.p2_var = ctk.StringVar()
        self.p2_dropdown = ctk.CTkComboBox(p2_container, values=[], variable=self.p2_var, font=("Inter", 12), command=self.on_player_change)
        self.p2_dropdown.pack(fill="x", pady=5)
        
        # ==========================
        # COMPARISON STATS GRID
        # ==========================
        self.stats_card = ctk.CTkFrame(
            self,
            fg_color="#0E1E38",
            border_color="#1E293B",
            border_width=1,
            corner_radius=12
        )
        self.stats_card.pack(fill="x", padx=10, pady=5)
        
        self.comparison_body = ctk.CTkFrame(self.stats_card, fg_color="transparent")
        self.comparison_body.pack(fill="both", expand=True, padx=20, pady=15)
        
        # ==========================
        # COMPARISON CHART CARD
        # ==========================
        self.chart_card = ctk.CTkFrame(
            self,
            fg_color="#0E1E38",
            border_color="#1E293B",
            border_width=1,
            corner_radius=12
        )
        self.chart_card.pack(fill="x", padx=10, pady=10)
        
        # Initialize players
        self.populate_selectors()

    def populate_selectors(self):
        players = self.db.get_player_list()
        self.p1_dropdown.configure(values=players)
        self.p2_dropdown.configure(values=players)
        
        if len(players) >= 2:
            default1 = "V Kohli" if "V Kohli" in players else players[0]
            default2 = "RG Sharma" if "RG Sharma" in players else (players[1] if len(players) > 1 else players[0])
            self.p1_var.set(default1)
            self.p2_var.set(default2)
            self.compare_players(default1, default2)

    def on_player_change(self, *args):
        self.compare_players(self.p1_var.get(), self.p2_var.get())

    def compare_players(self, name1, name2):
        p1 = self.db.get_player_profile(name1)
        p2 = self.db.get_player_profile(name2)
        
        if not p1 or not p2:
            return
            
        # 1. Clear comparison rows
        for widget in self.comparison_body.winfo_children():
            widget.destroy()
            
        # Configure grid headers
        self.comparison_body.grid_columnconfigure((0, 2), weight=4)
        self.comparison_body.grid_columnconfigure(1, weight=2)
        
        # Top Header Row: Player names
        p1_title = ctk.CTkLabel(self.comparison_body, text=p1["name"], font=("Outfit", 16, "bold"), text_color="#00F0FF")
        p1_title.grid(row=0, column=0, pady=10, sticky="w")
        
        metric_header = ctk.CTkLabel(self.comparison_body, text="METRIC", font=("Outfit", 11, "bold"), text_color="#8A99AD")
        metric_header.grid(row=0, column=1, pady=10)
        
        p2_title = ctk.CTkLabel(self.comparison_body, text=p2["name"], font=("Outfit", 16, "bold"), text_color="#FFD700")
        p2_title.grid(row=0, column=2, pady=10, sticky="e")
        
        # Compare metrics: (Key, Label text, Type: "high_is_better" or "low_is_better")
        compare_items = [
            ("matches", "MATCHES PLAYED", "high"),
            ("runs", "TOTAL RUNS", "high"),
            ("average", "BATTING AVERAGE", "high"),
            ("strike_rate", "BATTING STRIKE RATE", "high"),
            ("highest_score", "HIGHEST SCORE", "high"),
            ("fours", "FOURS HIT", "high"),
            ("sixes", "SIXES HIT", "high"),
            ("wickets", "WICKETS TAKEN", "high"),
            ("economy", "BOWLING ECONOMY", "low"),
            ("catches", "CATCHES TAKEN", "high")
        ]
        
        row_idx = 1
        for key, label, comparison_type in compare_items:
            v1 = p1[key]
            v2 = p2[key]
            
            # Determine color colors: green for winner, gray for weaker/equal
            c1, c2 = "#FFFFFF", "#FFFFFF"
            
            # Check values
            if comparison_type == "high":
                if v1 > v2:
                    c1 = "#00FF87" # Green highlight
                    c2 = "#8A99AD"
                elif v2 > v1:
                    c1 = "#8A99AD"
                    c2 = "#00FF87"
            else: # Low is better (e.g. economy, but handle economy of 0 as no bowls)
                v1_c = v1 if v1 > 0 else 999.0
                v2_c = v2 if v2 > 0 else 999.0
                if v1_c < v2_c:
                    c1 = "#00FF87"
                    c2 = "#8A99AD"
                elif v2_c < v1_c:
                    c1 = "#8A99AD"
                    c2 = "#00FF87"
                    
            # Create Row
            lbl1 = ctk.CTkLabel(self.comparison_body, text=f"{v1:,}" if isinstance(v1, (int, float)) else str(v1), font=("Outfit", 13, "bold"), text_color=c1)
            lbl1.grid(row=row_idx, column=0, pady=4, sticky="w")
            
            lbl_m = ctk.CTkLabel(self.comparison_body, text=label, font=("Inter", 10, "bold"), text_color="#8A99AD")
            lbl_m.grid(row=row_idx, column=1, pady=4)
            
            lbl2 = ctk.CTkLabel(self.comparison_body, text=f"{v2:,}" if isinstance(v2, (int, float)) else str(v2), font=("Outfit", 13, "bold"), text_color=c2)
            lbl2.grid(row=row_idx, column=2, pady=4, sticky="e")
            
            row_idx += 1
            
        # 2. Redraw Chart Comparison
        for canvas in self.chart_canvases:
            canvas.get_tk_widget().destroy()
        self.chart_canvases.clear()
        
        plt.close("all")
        self.draw_comparison_chart(p1, p2)

    def draw_comparison_chart(self, p1, p2):
        fig, ax = plt.subplots(figsize=(10, 3.5))
        
        metrics = ["Runs", "Strike Rate", "Wickets", "Catches"]
        val1 = [p1["runs"] / 10.0, p1["strike_rate"], p1["wickets"] * 5, p1["catches"] * 10]  # Normalizing dimensions slightly for visual balance
        val2 = [p2["runs"] / 10.0, p2["strike_rate"], p2["wickets"] * 5, p2["catches"] * 10]
        
        # Parallel bar charts
        import numpy as np
        x = np.arange(len(metrics))
        width = 0.35
        
        ax.bar(x - width/2, val1, width, label=f"{p1['name']} (scaled)", color=THEME_COLORS["cyan"])
        ax.bar(x + width/2, val2, width, label=f"{p2['name']} (scaled)", color=THEME_COLORS["gold"])
        
        ax.set_title("Performance Metrics Comparison (Scaled)")
        ax.set_xticks(x)
        ax.set_xticklabels(metrics)
        ax.legend()
        
        apply_chart_theme(fig, ax)
        
        canvas = FigureCanvasTkAgg(fig, master=self.chart_card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        self.chart_canvases.append(canvas)
