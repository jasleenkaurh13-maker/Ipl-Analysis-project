import sqlite3
import os
import pandas as pd
import numpy as np

TEAM_DETAILS = {
    "Chennai Super Kings": {"logo": "CSK", "home_ground": "M. A. Chidambaram Stadium, Chepauk", "captain": "Ruturaj Gaikwad"},
    "Mumbai Indians": {"logo": "MI", "home_ground": "Wankhede Stadium", "captain": "Hardik Pandya"},
    "Royal Challengers Bangalore": {"logo": "RCB", "home_ground": "M. Chinnaswamy Stadium", "captain": "Faf du Plessis"},
    "Royal Challengers Bengaluru": {"logo": "RCB", "home_ground": "M. Chinnaswamy Stadium", "captain": "Faf du Plessis"},
    "Kolkata Knight Riders": {"logo": "KKR", "home_ground": "Eden Gardens", "captain": "Shreyas Iyer"},
    "Rajasthan Royals": {"logo": "RR", "home_ground": "Sawai Mansingh Stadium", "captain": "Sanju Samson"},
    "Delhi Capitals": {"logo": "DC", "home_ground": "Arun Jaitley Stadium", "captain": "Rishabh Pant"},
    "Delhi Daredevils": {"logo": "DC", "home_ground": "Feroz Shah Kotla Ground", "captain": "Virender Sehwag"},
    "Kings XI Punjab": {"logo": "PBKS", "home_ground": "Punjab Cricket Association Stadium, Mohali", "captain": "KL Rahul"},
    "Punjab Kings": {"logo": "PBKS", "home_ground": "Mullanpur Stadium", "captain": "Shikhar Dhawan"},
    "Sunrisers Hyderabad": {"logo": "SRH", "home_ground": "Rajiv Gandhi International Cricket Stadium, Uppal", "captain": "Pat Cummins"},
    "Deccan Chargers": {"logo": "SRH", "home_ground": "Rajiv Gandhi International Stadium", "captain": "Adam Gilchrist"},
    "Gujarat Titans": {"logo": "GT", "home_ground": "Narendra Modi Stadium, Motera", "captain": "Shubman Gill"},
    "Lucknow Super Giants": {"logo": "LSG", "home_ground": "Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium", "captain": "KL Rahul"},
    "Gujarat Lions": {"logo": "GL", "home_ground": "Saurashtra Cricket Association Stadium", "captain": "Suresh Raina"},
    "Pune Warriors": {"logo": "PWI", "home_ground": "Subrata Roy Sahara Stadium", "captain": "Sourav Ganguly"},
    "Rising Pune Supergiant": {"logo": "RPS", "home_ground": "Maharashtra Cricket Association Stadium", "captain": "Steve Smith"},
    "Rising Pune Supergiants": {"logo": "RPS", "home_ground": "Maharashtra Cricket Association Stadium", "captain": "MS Dhoni"},
    "Kochi Tuskers Kerala": {"logo": "KTK", "home_ground": "Jawaharlal Nehru Stadium", "captain": "Mahela Jayawardene"}
}

class IPLDatabase:
    def __init__(self, db_path="data/ipl_analytics.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def check_and_initialize(self, status_callback=None):
        """Returns True if DB exists and has data, False otherwise."""
        if not os.path.exists(self.db_path):
            return False
        
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM Matches")
            count = cursor.fetchone()[0]
            conn.close()
            return count > 0
        except sqlite3.OperationalError:
            return False

    def run_etl(self, status_callback=None):
        """Imports CSV files into SQLite database, sets up tables, indexes, and player mappings."""
        def update_status(text, progress):
            if status_callback:
                status_callback(text, progress)

        update_status("Reading CSV files...", 0.1)
        matches_df = pd.read_csv("data/matches.csv")
        deliveries_df = pd.read_csv("data/deliveries.csv")

        conn = self.get_connection()
        cursor = conn.cursor()

        # Create Tables
        update_status("Creating database tables...", 0.2)
        cursor.execute("DROP TABLE IF EXISTS Matches")
        cursor.execute("DROP TABLE IF EXISTS Deliveries")
        cursor.execute("DROP TABLE IF EXISTS Teams")
        cursor.execute("DROP TABLE IF EXISTS Players")

        cursor.execute("""
        CREATE TABLE Matches (
            id INTEGER PRIMARY KEY,
            season INTEGER,
            city TEXT,
            date TEXT,
            match_type TEXT,
            player_of_match TEXT,
            venue TEXT,
            team1 TEXT,
            team2 TEXT,
            toss_winner TEXT,
            toss_decision TEXT,
            winner TEXT,
            result TEXT,
            result_margin REAL,
            target_runs INTEGER,
            target_overs REAL,
            super_over INTEGER,
            method TEXT,
            umpire1 TEXT,
            umpire2 TEXT
        )""")

        cursor.execute("""
        CREATE TABLE Deliveries (
            match_id INTEGER,
            inning INTEGER,
            batting_team TEXT,
            bowling_team TEXT,
            over INTEGER,
            ball INTEGER,
            batter TEXT,
            bowler TEXT,
            non_striker TEXT,
            batsman_runs INTEGER,
            extra_runs INTEGER,
            total_runs INTEGER,
            extras_type TEXT,
            is_wicket INTEGER,
            player_dismissed TEXT,
            dismissal_kind TEXT,
            fielder TEXT,
            FOREIGN KEY (match_id) REFERENCES Matches(id)
        )""")

        cursor.execute("""
        CREATE TABLE Teams (
            team_name TEXT PRIMARY KEY,
            team_logo TEXT,
            home_ground TEXT,
            captain TEXT
        )""")

        cursor.execute("""
        CREATE TABLE Players (
            player_name TEXT PRIMARY KEY,
            team_name TEXT,
            role TEXT,
            batting_style TEXT,
            bowling_style TEXT,
            jersey_number INTEGER,
            FOREIGN KEY (team_name) REFERENCES Teams(team_name)
        )""")

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS UserCreatedTeams (
            team_name TEXT PRIMARY KEY,
            team_logo TEXT,
            home_ground TEXT,
            captain TEXT
        )""")

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS UserCreatedPlayers (
            player_name TEXT PRIMARY KEY,
            team_name TEXT,
            role TEXT,
            batting_style TEXT,
            bowling_style TEXT,
            jersey_number INTEGER
        )""")

        conn.commit()

        # Insert Matches
        update_status("Importing matches data...", 0.4)
        matches_df.to_sql("Matches", conn, if_exists="append", index=False)

        # Insert Deliveries
        update_status("Importing deliveries data (this may take a few seconds)...", 0.6)
        deliveries_df.to_sql("Deliveries", conn, if_exists="append", index=False)

        # Populate Teams
        update_status("Extracting teams...", 0.7)
        unique_teams = pd.concat([matches_df["team1"], matches_df["team2"]]).unique()
        for team in unique_teams:
            details = TEAM_DETAILS.get(team, {"logo": team[:3].upper(), "home_ground": "Unknown Stadium", "captain": "Unknown"})
            cursor.execute("INSERT OR REPLACE INTO Teams VALUES (?, ?, ?, ?)", (team, details["logo"], details["home_ground"], details["captain"]))

        # Populate Players
        update_status("Extracting players and analyzing roles...", 0.8)
        
        # Determine player's primary team by delivery appearances
        batter_teams = deliveries_df.groupby(["batter", "batting_team"]).size().reset_index(name="count")
        batter_top_team = batter_teams.sort_values("count", ascending=False).groupby("batter").first().reset_index()
        batter_team_map = dict(zip(batter_top_team["batter"], batter_top_team["batting_team"]))

        bowler_teams = deliveries_df.groupby(["bowler", "bowling_team"]).size().reset_index(name="count")
        bowler_top_team = bowler_teams.sort_values("count", ascending=False).groupby("bowler").first().reset_index()
        bowler_team_map = dict(zip(bowler_top_team["bowler"], bowler_top_team["bowling_team"]))

        # Extract stats to guess roles
        runs_scored = deliveries_df.groupby("batter")["batsman_runs"].sum()
        wickets_taken = deliveries_df[
            (deliveries_df["is_wicket"] == 1) & 
            (~deliveries_df["dismissal_kind"].isin(["run out", "retired hurt", "obstructing the field"]))
        ].groupby("bowler").size()

        all_players = set(deliveries_df["batter"].unique()) | set(deliveries_df["bowler"].unique())
        
        for name in all_players:
            runs = runs_scored.get(name, 0)
            wkts = wickets_taken.get(name, 0)
            
            # Estimate role
            if wkts > 15 and runs < 300:
                role = "Bowler"
            elif runs > 500 and wkts < 5:
                role = "Batter"
            elif runs > 300 and wkts > 10:
                role = "All-Rounder"
            else:
                # Wicketkeeper guestimation based on dismissals caught/stumped as fielder
                is_wk = len(deliveries_df[(deliveries_df["fielder"] == name) & (deliveries_df["dismissal_kind"] == "stumped")]) > 0
                role = "Wicketkeeper" if is_wk else "All-Rounder"

            team = batter_team_map.get(name, bowler_team_map.get(name, "Unassigned"))
            
            # Determine batting/bowling style (placeholders, but look realistic)
            batting_style = "Right Handed" if hash(name) % 3 != 0 else "Left Handed"
            bowling_style = "Right-arm Fast-medium" if hash(name) % 4 != 0 else "Slow Left-arm Orthodox"
            jersey_number = int((hash(name) % 99) + 1)

            cursor.execute("INSERT OR REPLACE INTO Players VALUES (?, ?, ?, ?, ?, ?)", (name, team, role, batting_style, bowling_style, jersey_number))

        conn.commit()

        # Create Indexes for optimization
        update_status("Building query indexes...", 0.9)
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_matches_season ON Matches(season)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_matches_id ON Matches(id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_deliveries_match_id ON Deliveries(match_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_deliveries_batter ON Deliveries(batter)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_deliveries_bowler ON Deliveries(bowler)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_deliveries_is_wicket ON Deliveries(is_wicket)")
        
        conn.commit()
        conn.close()
        update_status("Database ready!", 1.0)

    # ==========================
    # STATISTICS QUERIES
    # ==========================

    def get_kpi_stats(self, season="All"):
        conn = self.get_connection()
        cursor = conn.cursor()

        where_clause = ""
        params = []
        if season != "All":
            where_clause = "WHERE season = ?"
            params = [int(season)]

        # Matches Count
        cursor.execute(f"SELECT COUNT(*) FROM Matches {where_clause}", params)
        total_matches = cursor.fetchone()[0]

        # Active Teams Count
        cursor.execute(f"SELECT COUNT(DISTINCT team_name) FROM (SELECT team_name FROM Teams UNION SELECT team_name FROM UserCreatedTeams)")
        total_teams = cursor.fetchone()[0]

        # Players Count
        cursor.execute(f"SELECT COUNT(DISTINCT player_name) FROM (SELECT player_name FROM Players UNION SELECT player_name FROM UserCreatedPlayers)")
        total_players = cursor.fetchone()[0]

        # Runs, Wickets, Fours, Sixes from Deliveries
        if season == "All":
            cursor.execute("SELECT SUM(total_runs) FROM Deliveries")
            total_runs = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COUNT(*) FROM Deliveries WHERE is_wicket = 1 AND dismissal_kind NOT IN ('run out', 'retired hurt', 'obstructing the field', 'retired out')")
            total_wickets = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COUNT(*) FROM Deliveries WHERE batsman_runs = 4")
            total_fours = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COUNT(*) FROM Deliveries WHERE batsman_runs = 6")
            total_sixes = cursor.fetchone()[0] or 0
        else:
            cursor.execute("""
                SELECT 
                    SUM(d.total_runs),
                    COUNT(CASE WHEN d.is_wicket = 1 AND d.dismissal_kind NOT IN ('run out', 'retired hurt', 'obstructing the field', 'retired out') THEN 1 END),
                    SUM(CASE WHEN d.batsman_runs = 4 THEN 1 ELSE 0 END),
                    SUM(CASE WHEN d.batsman_runs = 6 THEN 1 ELSE 0 END)
                FROM Deliveries d
                JOIN Matches m ON d.match_id = m.id
                WHERE m.season = ?
            """, params)
            row = cursor.fetchone()
            total_runs, total_wickets, total_fours, total_sixes = row[0] or 0, row[1] or 0, row[2] or 0, row[3] or 0

        conn.close()

        return {
            "matches": total_matches,
            "teams": total_teams,
            "players": total_players,
            "runs": total_runs,
            "wickets": total_wickets,
            "fours": total_fours,
            "sixes": total_sixes
        }

    def get_batting_stats(self, season="All", team="All", limit=50):
        conn = self.get_connection()
        
        where_parts = []
        params = []
        if season != "All":
            where_parts.append("m.season = ?")
            params.append(int(season))
        if team != "All":
            where_parts.append("d.batting_team = ?")
            params.append(team)
        
        where_clause = "WHERE " + " AND ".join(where_parts) if where_parts else ""

        # Query 1: Basic aggregate statistics (select both player_name and batter explicitly)
        query = f"""
            SELECT 
                d.batter as player_name,
                d.batter as batter,
                d.batting_team as team_name,
                COUNT(DISTINCT d.match_id) as matches,
                SUM(d.batsman_runs) as runs,
                COUNT(CASE WHEN d.player_dismissed = d.batter THEN 1 END) as dismissals,
                COUNT(CASE WHEN d.extras_type IS NULL OR d.extras_type != 'wides' THEN 1 END) as balls_faced,
                SUM(CASE WHEN d.batsman_runs = 4 THEN 1 ELSE 0 END) as fours,
                SUM(CASE WHEN d.batsman_runs = 6 THEN 1 ELSE 0 END) as sixes
            FROM Deliveries d
            JOIN Matches m ON d.match_id = m.id
            {where_clause}
            GROUP BY d.batter
            ORDER BY runs DESC
            LIMIT {limit}
        """
        
        df_basic = pd.read_sql_query(query, conn, params=params)

        if df_basic.empty:
            conn.close()
            return df_basic

        # Query 2: High Scores and Milestones (50s, 100s)
        match_runs_query = f"""
            SELECT 
                batter,
                MAX(match_runs) as highest_score,
                SUM(CASE WHEN match_runs >= 100 THEN 1 ELSE 0 END) as hundreds,
                SUM(CASE WHEN match_runs >= 50 AND match_runs < 100 THEN 1 ELSE 0 END) as fifties
            FROM (
                SELECT d.match_id, d.batter, SUM(d.batsman_runs) as match_runs
                FROM Deliveries d
                JOIN Matches m ON d.match_id = m.id
                {where_clause}
                GROUP BY d.match_id, d.batter
            )
            GROUP BY batter
        """
        df_milestones = pd.read_sql_query(match_runs_query, conn, params=params)

        # Apply reset_index() on both dataframes to ensure index is cleared/aligned
        df_basic = df_basic.reset_index()
        df_milestones = df_milestones.reset_index()

        # Clean up any potential 'index' or 'level_0' column created by reset_index()
        if 'index' in df_basic.columns:
            df_basic = df_basic.drop(columns=['index'])
        if 'index' in df_milestones.columns:
            df_milestones = df_milestones.drop(columns=['index'])

        df_merged = pd.merge(df_basic, df_milestones, on="batter", how="left")
        conn.close()

        # Calculate averages and strike rates
        df_merged["average"] = np.where(df_merged["dismissals"] > 0, (df_merged["runs"] / df_merged["dismissals"]).round(2), df_merged["runs"].astype(float))
        df_merged["strike_rate"] = np.where(df_merged["balls_faced"] > 0, ((df_merged["runs"] * 100.0) / df_merged["balls_faced"]).round(2), 0.0)
        
        return df_merged

    def get_bowling_stats(self, season="All", team="All", limit=50):
        conn = self.get_connection()

        where_parts = []
        params = []
        if season != "All":
            where_parts.append("m.season = ?")
            params.append(int(season))
        if team != "All":
            where_parts.append("d.bowling_team = ?")
            params.append(team)

        where_clause = "WHERE " + " AND ".join(where_parts) if where_parts else ""

        # Query 1: Basic aggregate statistics (select bowler and player_name explicitly)
        query = f"""
            SELECT 
                d.bowler as player_name,
                d.bowler as bowler,
                d.bowling_team as team_name,
                COUNT(DISTINCT d.match_id) as matches,
                COUNT(CASE WHEN d.is_wicket = 1 AND d.dismissal_kind NOT IN ('run out', 'retired hurt', 'obstructing the field', 'retired out') THEN 1 END) as wickets,
                SUM(d.batsman_runs + d.extra_runs) - SUM(CASE WHEN d.extras_type IN ('byes', 'legbyes') THEN d.extra_runs ELSE 0 END) as runs_conceded,
                COUNT(CASE WHEN d.extras_type IS NULL OR d.extras_type NOT IN ('wides', 'noballs') THEN 1 END) as balls_bowled,
                SUM(CASE WHEN d.batsman_runs = 0 AND d.extra_runs = 0 THEN 1 ELSE 0 END) as dot_balls
            FROM Deliveries d
            JOIN Matches m ON d.match_id = m.id
            {where_clause}
            GROUP BY d.bowler
            ORDER BY wickets DESC
            LIMIT {limit}
        """

        df_bowling = pd.read_sql_query(query, conn, params=params)

        if df_bowling.empty:
            conn.close()
            return df_bowling

        # Get best bowling figures
        best_figures_query = f"""
            SELECT 
                bowler,
                match_wickets,
                match_runs
            FROM (
                SELECT 
                    d.bowler,
                    d.match_id,
                    COUNT(CASE WHEN d.is_wicket = 1 AND d.dismissal_kind NOT IN ('run out', 'retired hurt', 'obstructing the field', 'retired out') THEN 1 END) as match_wickets,
                    SUM(d.batsman_runs + d.extra_runs) - SUM(CASE WHEN d.extras_type IN ('byes', 'legbyes') THEN d.extra_runs ELSE 0 END) as match_runs
                FROM Deliveries d
                JOIN Matches m ON d.match_id = m.id
                {where_clause}
                GROUP BY d.bowler, d.match_id
            )
            ORDER BY match_wickets DESC, match_runs ASC
        """
        df_best = pd.read_sql_query(best_figures_query, conn, params=params)
        df_best_unique = df_best.drop_duplicates(subset=["bowler"], keep="first")

        # Apply reset_index() on both dataframes to ensure index is cleared/aligned
        df_bowling = df_bowling.reset_index()
        df_best_unique = df_best_unique.reset_index()

        # Clean up any potential 'index' or 'level_0' column created by reset_index()
        if 'index' in df_bowling.columns:
            df_bowling = df_bowling.drop(columns=['index'])
        if 'index' in df_best_unique.columns:
            df_best_unique = df_best_unique.drop(columns=['index'])

        df_merged = pd.merge(df_bowling, df_best_unique, on="bowler", how="left")
        conn.close()

        # Calculate metrics
        df_merged["overs"] = (df_merged["balls_bowled"] // 6) + (df_merged["balls_bowled"] % 6) / 10.0
        df_merged["economy"] = np.where(df_merged["balls_bowled"] > 0, ((df_merged["runs_conceded"] * 6.0) / df_merged["balls_bowled"]).round(2), 0.0)
        df_merged["average"] = np.where(df_merged["wickets"] > 0, (df_merged["runs_conceded"] / df_merged["wickets"]).round(2), df_merged["runs_conceded"].astype(float))
        df_merged["strike_rate"] = np.where(df_merged["wickets"] > 0, (df_merged["balls_bowled"] / df_merged["wickets"]).round(2), 0.0)
        df_merged["dot_ball_percent"] = np.where(df_merged["balls_bowled"] > 0, ((df_merged["dot_balls"] * 100.0) / df_merged["balls_bowled"]).round(1), 0.0)
        df_merged["best_figures"] = df_merged["match_wickets"].astype(str) + "/" + df_merged["match_runs"].astype(str)

        return df_merged

    def get_fielding_stats(self, season="All", team="All", limit=50):
        conn = self.get_connection()
        where_parts = []
        params = []
        if season != "All":
            where_parts.append("m.season = ?")
            params.append(int(season))
        if team != "All":
            where_parts.append("d.bowling_team = ?")  # Fielding team is bowling team
            params.append(team)

        where_clause = "WHERE " + " AND ".join(where_parts) if where_parts else ""

        query = f"""
            SELECT 
                d.fielder as player_name,
                d.bowling_team as team_name,
                COUNT(CASE WHEN d.dismissal_kind = 'caught' THEN 1 END) as catches,
                COUNT(CASE WHEN d.dismissal_kind = 'run out' THEN 1 END) as run_outs,
                COUNT(CASE WHEN d.dismissal_kind = 'stumped' THEN 1 END) as stumpings
            FROM Deliveries d
            JOIN Matches m ON d.match_id = m.id
            {where_clause}
            AND d.fielder IS NOT NULL AND d.fielder != '' AND d.fielder != 'NaN'
            GROUP BY d.fielder
            ORDER BY (catches + run_outs + stumpings) DESC
            LIMIT {limit}
        """

        df = pd.read_sql_query(query, conn, params=params)
        conn.close()

        if not df.empty:
            # Formula: catches*10 + run_outs*15 + stumpings*20
            df["fielding_impact"] = df["catches"] * 10 + df["run_outs"] * 15 + df["stumpings"] * 20
            df = df.sort_values(by="fielding_impact", ascending=False)
            
        return df

    # ==========================
    # PLAYER PROFILE & COMPARISON
    # ==========================

    def get_player_list(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT player_name FROM Players
            UNION
            SELECT player_name FROM UserCreatedPlayers
            ORDER BY player_name ASC
        """)
        players = [row[0] for row in cursor.fetchall()]
        conn.close()
        return players

    def get_player_profile(self, name):
        conn = self.get_connection()
        cursor = conn.cursor()

        # Check in standard and user tables
        cursor.execute("SELECT team_name, role, batting_style, bowling_style, jersey_number FROM Players WHERE player_name = ?", (name,))
        row = cursor.fetchone()
        if not row:
            cursor.execute("SELECT team_name, role, batting_style, bowling_style, jersey_number FROM UserCreatedPlayers WHERE player_name = ?", (name,))
            row = cursor.fetchone()
            
        if not row:
            conn.close()
            return None

        team, role, bat_style, bowl_style, jersey = row

        # Batting stats
        cursor.execute("""
            SELECT 
                COUNT(DISTINCT match_id),
                SUM(batsman_runs),
                COUNT(CASE WHEN player_dismissed = batter THEN 1 END),
                COUNT(CASE WHEN extras_type IS NULL OR extras_type != 'wides' THEN 1 END),
                SUM(CASE WHEN batsman_runs = 4 THEN 1 ELSE 0 END),
                SUM(CASE WHEN batsman_runs = 6 THEN 1 ELSE 0 END)
            FROM Deliveries 
            WHERE batter = ?
        """, (name,))
        b_row = cursor.fetchone()
        matches = b_row[0] or 0
        runs = b_row[1] or 0
        dismissals = b_row[2] or 0
        balls = b_row[3] or 0
        fours = b_row[4] or 0
        sixes = b_row[5] or 0

        avg = round(runs / dismissals, 2) if dismissals > 0 else float(runs)
        sr = round((runs * 100.0) / balls, 2) if balls > 0 else 0.0

        # Highest Score
        cursor.execute("""
            SELECT MAX(match_runs) 
            FROM (SELECT match_id, SUM(batsman_runs) as match_runs FROM Deliveries WHERE batter = ? GROUP BY match_id)
        """, (name,))
        hs_row = cursor.fetchone()
        highest_score = hs_row[0] or 0

        # Bowling stats
        cursor.execute("""
            SELECT 
                COUNT(CASE WHEN is_wicket = 1 AND dismissal_kind NOT IN ('run out', 'retired hurt', 'obstructing the field', 'retired out') THEN 1 END),
                SUM(batsman_runs + extra_runs) - SUM(CASE WHEN extras_type IN ('byes', 'legbyes') THEN extra_runs ELSE 0 END),
                COUNT(CASE WHEN extras_type IS NULL OR extras_type NOT IN ('wides', 'noballs') THEN 1 END)
            FROM Deliveries
            WHERE bowler = ?
        """, (name,))
        bowl_row = cursor.fetchone()
        wickets = bowl_row[0] or 0
        runs_conceded = bowl_row[1] or 0
        balls_bowled = bowl_row[2] or 0

        economy = round((runs_conceded * 6.0) / balls_bowled, 2) if balls_bowled > 0 else 0.0
        
        # Fielding stats
        cursor.execute("""
            SELECT 
                COUNT(CASE WHEN dismissal_kind = 'caught' THEN 1 END),
                COUNT(CASE WHEN dismissal_kind = 'run out' THEN 1 END),
                COUNT(CASE WHEN dismissal_kind = 'stumped' THEN 1 END)
            FROM Deliveries
            WHERE fielder = ?
        """, (name,))
        f_row = cursor.fetchone()
        catches = f_row[0] or 0
        run_outs = f_row[1] or 0
        stumpings = f_row[2] or 0

        conn.close()

        return {
            "name": name,
            "team": team,
            "role": role,
            "batting_style": bat_style,
            "bowling_style": bowl_style,
            "jersey_number": jersey,
            "matches": matches,
            "runs": runs,
            "average": avg,
            "strike_rate": sr,
            "highest_score": highest_score,
            "fours": fours,
            "sixes": sixes,
            "wickets": wickets,
            "economy": economy,
            "catches": catches,
            "run_outs": run_outs,
            "stumpings": stumpings
        }

    # ==========================
    # TEAM CRUD & MANAGEMENT
    # ==========================

    def get_team_list(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT team_name, team_logo, home_ground, captain FROM Teams
            UNION
            SELECT team_name, team_logo, home_ground, captain FROM UserCreatedTeams
            ORDER BY team_name ASC
        """)
        teams = [{"name": r[0], "logo": r[1], "home_ground": r[2], "captain": r[3]} for r in cursor.fetchall()]
        conn.close()
        return teams

    def add_team(self, name, logo, home_ground, captain):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO UserCreatedTeams VALUES (?, ?, ?, ?)", (name, logo, home_ground, captain))
        conn.commit()
        conn.close()

    def update_team(self, old_name, new_name, logo, home_ground, captain):
        conn = self.get_connection()
        cursor = conn.cursor()
        # If renamed, delete old from UserCreatedTeams
        if old_name != new_name:
            cursor.execute("DELETE FROM UserCreatedTeams WHERE team_name = ?", (old_name,))
            cursor.execute("DELETE FROM Teams WHERE team_name = ?", (old_name,))
            # Update players team association
            cursor.execute("UPDATE Players SET team_name = ? WHERE team_name = ?", (new_name, old_name))
            cursor.execute("UPDATE UserCreatedPlayers SET team_name = ? WHERE team_name = ?", (new_name, old_name))

        cursor.execute("INSERT OR REPLACE INTO UserCreatedTeams VALUES (?, ?, ?, ?)", (new_name, logo, home_ground, captain))
        conn.commit()
        conn.close()

    def delete_team(self, name):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Teams WHERE team_name = ?", (name,))
        cursor.execute("DELETE FROM UserCreatedTeams WHERE team_name = ?", (name,))
        cursor.execute("UPDATE Players SET team_name = 'Unassigned' WHERE team_name = ?", (name,))
        cursor.execute("UPDATE UserCreatedPlayers SET team_name = 'Unassigned' WHERE team_name = ?", (name,))
        conn.commit()
        conn.close()

    # ==========================
    # PLAYER CRUD & MANAGEMENT
    # ==========================

    def get_team_players(self, team_name):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT player_name, team_name, role, batting_style, bowling_style, jersey_number FROM Players WHERE team_name = ?
            UNION
            SELECT player_name, team_name, role, batting_style, bowling_style, jersey_number FROM UserCreatedPlayers WHERE team_name = ?
            ORDER BY player_name ASC
        """, (team_name, team_name))
        players = [{"name": r[0], "team": r[1], "role": r[2], "batting_style": r[3], "bowling_style": r[4], "jersey_number": r[5]} for r in cursor.fetchall()]
        conn.close()
        return players

    def add_player(self, name, team, role, batting_style, bowling_style, jersey_number):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO UserCreatedPlayers VALUES (?, ?, ?, ?, ?, ?)", (name, team, role, batting_style, bowling_style, int(jersey_number)))
        conn.commit()
        conn.close()

    def update_player(self, old_name, name, team, role, batting_style, bowling_style, jersey_number):
        conn = self.get_connection()
        cursor = conn.cursor()
        if old_name != name:
            cursor.execute("DELETE FROM Players WHERE player_name = ?", (old_name,))
            cursor.execute("DELETE FROM UserCreatedPlayers WHERE player_name = ?", (old_name,))

        cursor.execute("INSERT OR REPLACE INTO UserCreatedPlayers VALUES (?, ?, ?, ?, ?, ?)", (name, team, role, batting_style, bowling_style, int(jersey_number)))
        conn.commit()
        conn.close()

    def delete_player(self, name):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Players WHERE player_name = ?", (name,))
        cursor.execute("DELETE FROM UserCreatedPlayers WHERE player_name = ?", (name,))
        conn.commit()
        conn.close()

    def transfer_player(self, name, new_team):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE Players SET team_name = ? WHERE player_name = ?", (new_team, name))
        cursor.execute("UPDATE UserCreatedPlayers SET team_name = ? WHERE player_name = ?", (new_team, name))
        conn.commit()
        conn.close()

    # ==========================
    # SEASON STATISTICS
    # ==========================

    def get_season_list(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT season FROM Matches ORDER BY season DESC")
        seasons = [str(r[0]) for r in cursor.fetchall()]
        conn.close()
        return seasons

    def get_season_stats(self, season):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if season == "All":
            where_clause = ""
            params = []
        else:
            where_clause = "WHERE season = ?"
            params = [int(season)]

        # Champion & Runner-Up: The last match of the season/overall by date (and ID) is the final!
        cursor.execute(f"""
            SELECT winner, team1, team2, id
            FROM Matches 
            {where_clause}
            ORDER BY date DESC, id DESC 
            LIMIT 1
        """, params)
        final = cursor.fetchone()
        
        champion = "Unknown"
        runner_up = "Unknown"
        if final:
            champion = final[0]
            runner_up = final[1] if final[0] == final[2] else final[2]

        # Orange Cap: Batter with the most runs in this season/overall
        deliveries_where = "WHERE m.season = ?" if season != "All" else ""
        cursor.execute(f"""
            SELECT d.batter, SUM(d.batsman_runs) as runs
            FROM Deliveries d
            {"JOIN Matches m ON d.match_id = m.id" if season != "All" else ""}
            {deliveries_where}
            GROUP BY d.batter
            ORDER BY runs DESC
            LIMIT 1
        """, params)
        orange_row = cursor.fetchone()
        orange_cap = f"{orange_row[0]} ({orange_row[1]} Runs)" if orange_row else "N/A"

        # Purple Cap: Bowler with the most wickets in this season/overall
        purple_where_parts = []
        if season != "All":
            purple_where_parts.append("m.season = ?")
        purple_where_parts.append("d.is_wicket = 1 AND d.dismissal_kind NOT IN ('run out', 'retired hurt', 'obstructing the field', 'retired out')")
        purple_where = "WHERE " + " AND ".join(purple_where_parts)

        cursor.execute(f"""
            SELECT d.bowler, COUNT(*) as wickets
            FROM Deliveries d
            {"JOIN Matches m ON d.match_id = m.id" if season != "All" else ""}
            {purple_where}
            GROUP BY d.bowler
            ORDER BY wickets DESC
            LIMIT 1
        """, params)
        purple_row = cursor.fetchone()
        purple_cap = f"{purple_row[0]} ({purple_row[1]} Wickets)" if purple_row else "N/A"

        # Aggregates
        cursor.execute(f"""
            SELECT 
                SUM(d.total_runs),
                COUNT(CASE WHEN d.is_wicket = 1 AND d.dismissal_kind NOT IN ('run out', 'retired hurt', 'obstructing the field', 'retired out') THEN 1 END),
                SUM(CASE WHEN d.batsman_runs = 6 THEN 1 ELSE 0 END),
                SUM(CASE WHEN d.batsman_runs = 4 THEN 1 ELSE 0 END)
            FROM Deliveries d
            {"JOIN Matches m ON d.match_id = m.id" if season != "All" else ""}
            {deliveries_where}
        """, params)
        aggregates = cursor.fetchone()
        total_runs = aggregates[0] or 0
        total_wickets = aggregates[1] or 0
        total_sixes = aggregates[2] or 0
        total_fours = aggregates[3] or 0

        conn.close()

        return {
            "champion": champion,
            "runner_up": runner_up,
            "orange_cap": orange_cap,
            "purple_cap": purple_cap,
            "runs": total_runs,
            "wickets": total_wickets,
            "sixes": total_sixes,
            "fours": total_fours
        }

    # ==========================
    # VENUE STATISTICS
    # ==========================

    def get_venue_list(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT venue FROM Matches ORDER BY venue ASC")
        venues = [r[0] for r in cursor.fetchall() if r[0]]
        conn.close()
        return venues

    def get_venue_stats(self, venue_name="All"):
        conn = self.get_connection()
        cursor = conn.cursor()

        where_clause = ""
        params = []
        if venue_name != "All":
            where_clause = "WHERE venue = ?"
            params = [venue_name]

        # Top Venues
        cursor.execute("""
            SELECT venue, COUNT(*) as matches_played 
            FROM Matches 
            GROUP BY venue 
            ORDER BY matches_played DESC 
            LIMIT 10
        """)
        top_venues = cursor.fetchall()

        # Highest Score & Lowest Score
        cursor.execute(f"""
            SELECT MAX(inn_score), MIN(inn_score)
            FROM (
                SELECT d.match_id, d.inning, SUM(d.total_runs) as inn_score
                FROM Deliveries d
                JOIN Matches m ON d.match_id = m.id
                {where_clause}
                GROUP BY d.match_id, d.inning
            )
        """, params)
        hs_ls = cursor.fetchone()
        highest_score = hs_ls[0] or 0
        lowest_score = hs_ls[1] or 0

        # Avg First Innings Score
        cursor.execute(f"""
            SELECT AVG(first_inn_score)
            FROM (
                SELECT d.match_id, SUM(d.total_runs) as first_inn_score
                FROM Deliveries d
                JOIN Matches m ON d.match_id = m.id
                {where_clause}
                WHERE d.inning = 1
                GROUP BY d.match_id
            )
        """, params)
        avg_1st_inn = cursor.fetchone()[0] or 0
        avg_1st_inn = round(avg_1st_inn, 2)

        # Winning Percentage (Batting First vs Chasing)
        cursor.execute(f"""
            SELECT 
                COUNT(*),
                COUNT(CASE WHEN winner = toss_winner AND toss_decision = 'bat' THEN 1 
                           WHEN winner != toss_winner AND toss_decision = 'field' THEN 1 END) as bat_first_wins
            FROM Matches
            {where_clause}
            {"AND" if venue_name != "All" else "WHERE"} winner IS NOT NULL AND winner != 'NaN' AND winner != ''
        """, params)
        total_wins_row = cursor.fetchone()
        total_wins = total_wins_row[0] or 1
        bat_first_wins = total_wins_row[1] or 0
        chasing_wins = total_wins - bat_first_wins

        bat_first_pct = round((bat_first_wins * 100.0) / total_wins, 2)
        chasing_pct = round((chasing_wins * 100.0) / total_wins, 2)

        conn.close()

        return {
            "top_venues": top_venues,
            "highest_score": highest_score,
            "lowest_score": lowest_score,
            "avg_first_innings": avg_1st_inn,
            "bat_first_pct": bat_first_pct,
            "chasing_pct": chasing_pct
        }
