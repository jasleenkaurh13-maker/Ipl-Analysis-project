import tkinter as tk
import customtkinter as ctk

class PlayerProfilePage(ctk.CTkFrame):
    def __init__(self, parent, db, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.db = db
        
        # Grid structure: search header row, profile details row, stats card row
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, minsize=60)  # Search bar
        self.grid_rowconfigure(1, minsize=180) # Profile header card
        self.grid_rowconfigure(2, weight=1)    # Detailed stats
        
        # ==========================
        # SEARCH HEADER
        # ==========================
        self.search_frame = ctk.CTkFrame(self, fg_color="#0E1E38", corner_radius=12, height=50)
        self.search_frame.grid(row=0, column=0, padx=10, pady=(5, 10), sticky="ew")
        
        search_lbl = ctk.CTkLabel(self.search_frame, text="🔍 SEARCH PLAYER PROFILE:", font=("Outfit", 12, "bold"), text_color="#00F0FF")
        search_lbl.pack(side="left", padx=15, pady=10)
        
        self.player_var = ctk.StringVar()
        self.player_dropdown = ctk.CTkComboBox(
            self.search_frame,
            values=[],
            variable=self.player_var,
            width=280,
            font=("Inter", 12),
            command=self.load_player_profile
        )
        self.player_dropdown.pack(side="left", padx=10, pady=10)
        
        # ==========================
        # PROFILE HEADER CARD
        # ==========================
        self.profile_card = ctk.CTkFrame(
            self,
            fg_color="#0E1E38",
            border_color="#1E293B",
            border_width=1,
            corner_radius=12
        )
        self.profile_card.grid(row=1, column=0, padx=10, pady=5, sticky="ew")
        
        # Left Side Avatar Canvas
        self.avatar_canvas = tk.Canvas(self.profile_card, width=110, height=110, bg="#0E1E38", highlightthickness=0)
        self.avatar_canvas.pack(side="left", padx=20, pady=20)
        
        # Text Info Frame
        self.info_frame = ctk.CTkFrame(self.profile_card, fg_color="transparent")
        self.info_frame.pack(side="left", fill="both", expand=True, pady=20)
        
        self.p_name_lbl = ctk.CTkLabel(self.info_frame, text="Player Name", font=("Outfit", 26, "bold"), text_color="#FFFFFF")
        self.p_name_lbl.pack(anchor="w")
        
        self.p_meta_lbl = ctk.CTkLabel(self.info_frame, text="Team • Role", font=("Inter", 13, "bold"), text_color="#00F0FF")
        self.p_meta_lbl.pack(anchor="w", pady=2)
        
        self.p_style_lbl = ctk.CTkLabel(self.info_frame, text="Batting Style • Bowling Style", font=("Inter", 12), text_color="#8A99AD")
        self.p_style_lbl.pack(anchor="w", pady=2)
        
        # Right Side Jersey Number Display
        self.jersey_frame = ctk.CTkFrame(self.profile_card, fg_color="transparent")
        self.jersey_frame.pack(side="right", padx=30, pady=20)
        
        self.jersey_num_lbl = ctk.CTkLabel(self.jersey_frame, text="#18", font=("Outfit", 54, "bold"), text_color="#1F2E4A")
        self.jersey_num_lbl.pack()
        
        self.jersey_title = ctk.CTkLabel(self.jersey_frame, text="JERSEY", font=("Inter", 10, "bold"), text_color="#8A99AD")
        self.jersey_title.pack()

        # ==========================
        # DETAILED STATS ROW
        # ==========================
        self.stats_grid = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_grid.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")
        
        self.stats_grid.grid_columnconfigure((0, 1, 2), weight=1)
        self.stats_grid.grid_rowconfigure(0, weight=1)
        
        # Card 1: Batting
        self.batting_card = ctk.CTkFrame(self.stats_grid, fg_color="#0E1E38", border_color="#1E293B", border_width=1, corner_radius=12)
        self.batting_card.grid(row=0, column=0, padx=(0, 8), pady=5, sticky="nsew")
        
        bat_title = ctk.CTkLabel(self.batting_card, text="🏏 BATTING STATISTICS", font=("Outfit", 13, "bold"), text_color="#FF822A")
        bat_title.pack(pady=10)
        
        self.bat_stats_frame = ctk.CTkFrame(self.batting_card, fg_color="transparent")
        self.bat_stats_frame.pack(fill="both", expand=True, padx=20, pady=5)
        
        # Card 2: Bowling
        self.bowling_card = ctk.CTkFrame(self.stats_grid, fg_color="#0E1E38", border_color="#1E293B", border_width=1, corner_radius=12)
        self.bowling_card.grid(row=0, column=1, padx=8, pady=5, sticky="nsew")
        
        bowl_title = ctk.CTkLabel(self.bowling_card, text="🎯 BOWLING STATISTICS", font=("Outfit", 13, "bold"), text_color="#A855F7")
        bowl_title.pack(pady=10)
        
        self.bowl_stats_frame = ctk.CTkFrame(self.bowling_card, fg_color="transparent")
        self.bowl_stats_frame.pack(fill="both", expand=True, padx=20, pady=5)
        
        # Card 3: Fielding & Match Count
        self.fielding_card = ctk.CTkFrame(self.stats_grid, fg_color="#0E1E38", border_color="#1E293B", border_width=1, corner_radius=12)
        self.fielding_card.grid(row=0, column=2, padx=(8, 0), pady=5, sticky="nsew")
        
        field_title = ctk.CTkLabel(self.fielding_card, text="🧤 FIELDING STATISTICS", font=("Outfit", 13, "bold"), text_color="#00FF87")
        field_title.pack(pady=10)
        
        self.field_stats_frame = ctk.CTkFrame(self.fielding_card, fg_color="transparent")
        self.field_stats_frame.pack(fill="both", expand=True, padx=20, pady=5)
        
        # Initialize
        self.populate_player_list()

    def populate_player_list(self):
        players = self.db.get_player_list()
        self.player_dropdown.configure(values=players)
        if players:
            default_p = "V Kohli" if "V Kohli" in players else players[0]
            self.player_var.set(default_p)
            self.load_player_profile(default_p)

    def load_player_profile(self, player_name):
        p = self.db.get_player_profile(player_name)
        if not p:
            return
            
        self.player_var.set(p["name"])
        
        # Update Text Details
        self.p_name_lbl.configure(text=p["name"])
        self.p_meta_lbl.configure(text=f"{p['team']}  •  {p['role']}")
        self.p_style_lbl.configure(text=f"Bat: {p['batting_style']}  •  Bowl: {p['bowling_style']}")
        self.jersey_num_lbl.configure(text=f"#{p['jersey_number']}")
        
        # Draw Avatar based on role
        self.draw_avatar(p["role"])
        
        # Update Stats Cards
        self.update_stats_display(p)

    def draw_avatar(self, role):
        self.avatar_canvas.delete("all")
        # Glow ring
        self.avatar_canvas.create_oval(5, 5, 105, 105, outline="#00F0FF", width=2)
        
        # Draw a beautiful circle silhouette
        self.avatar_canvas.create_oval(15, 15, 95, 95, fill="#122543", outline="")
        
        # Draw initials representation
        emoji_map = {"Batter": "🏏", "Bowler": "🎯", "Wicketkeeper": "🧤", "All-Rounder": "⚡"}
        emoji = emoji_map.get(role, "👤")
        self.avatar_canvas.create_text(55, 55, text=emoji, font=("Arial", 38))

    def update_stats_display(self, p):
        # 1. Clear previous sub-widgets in frames
        for frame in [self.bat_stats_frame, self.bowl_stats_frame, self.field_stats_frame]:
            for widget in frame.winfo_children():
                widget.destroy()
                
        # Helper to create stats rows
        def add_stat_row(parent, label, val):
            row = ctk.CTkFrame(parent, fg_color="transparent", height=30)
            row.pack(fill="x", pady=4)
            
            lbl = ctk.CTkLabel(row, text=label, font=("Inter", 12), text_color="#8A99AD")
            lbl.pack(side="left")
            
            value = ctk.CTkLabel(row, text=str(val), font=("Outfit", 13, "bold"), text_color="#FFFFFF")
            value.pack(side="right")
            
        # Batting stats populate
        add_stat_row(self.bat_stats_frame, "Matches Played", p["matches"])
        add_stat_row(self.bat_stats_frame, "Total Runs scored", p["runs"])
        add_stat_row(self.bat_stats_frame, "Batting Average", p["average"])
        add_stat_row(self.bat_stats_frame, "Strike Rate (SR)", p["strike_rate"])
        add_stat_row(self.bat_stats_frame, "Highest Score (HS)", p["highest_score"])
        add_stat_row(self.bat_stats_frame, "Fours (4s) hit", p["fours"])
        add_stat_row(self.bat_stats_frame, "Sixes (6s) hit", p["sixes"])
        
        # Bowling stats populate
        add_stat_row(self.bowl_stats_frame, "Matches Played", p["matches"])
        add_stat_row(self.bowl_stats_frame, "Wickets Taken", p["wickets"])
        add_stat_row(self.bowl_stats_frame, "Economy Rate", p["economy"])
        
        # Fielding stats populate
        add_stat_row(self.field_stats_frame, "Catches Taken", p["catches"])
        add_stat_row(self.field_stats_frame, "Run Outs affected", p["run_outs"])
        add_stat_row(self.field_stats_frame, "Stumpings affected", p["stumpings"])
        impact = p["catches"] * 10 + p["run_outs"] * 15 + p["stumpings"] * 20
        add_stat_row(self.field_stats_frame, "Fielding Impact Score", impact)
