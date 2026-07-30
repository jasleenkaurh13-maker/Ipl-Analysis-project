import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
from database import TEAM_DETAILS

class TeamManagementPage(ctk.CTkFrame):
    def __init__(self, parent, db, show_player_profile_callback, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.db = db
        self.show_player_profile_callback = show_player_profile_callback
        
        # Grid layout: Left team profile, Right team roster
        self.grid_columnconfigure(0, weight=4) # Team details card
        self.grid_columnconfigure(1, weight=6) # Player list
        self.grid_rowconfigure(0, weight=1)
        
        # ==========================
        # LEFT PANEL: TEAM DETAILS
        # ==========================
        self.left_card = ctk.CTkFrame(
            self,
            fg_color="#0E1E38",
            border_color="#1E293B",
            border_width=1,
            corner_radius=12
        )
        self.left_card.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        # Selector Combobox
        self.selector_lbl = ctk.CTkLabel(self.left_card, text="SELECT TEAM", font=("Outfit", 12, "bold"), text_color="#8A99AD")
        self.selector_lbl.pack(pady=(15, 2))
        
        self.team_var = ctk.StringVar()
        self.team_dropdown = ctk.CTkComboBox(
            self.left_card,
            values=[],
            variable=self.team_var,
            width=220,
            font=("Inter", 12),
            command=self.on_team_change
        )
        self.team_dropdown.pack(pady=5)
        
        # Canvas for Drawing Badge
        self.badge_canvas = tk.Canvas(self.left_card, width=120, height=120, bg="#0E1E38", highlightthickness=0)
        self.badge_canvas.pack(pady=15)
        
        # Team Text Details
        self.team_name_lbl = ctk.CTkLabel(self.left_card, text="Team Name", font=("Outfit", 20, "bold"), text_color="#FFFFFF")
        self.team_name_lbl.pack(pady=2)
        
        self.captain_lbl = ctk.CTkLabel(self.left_card, text="Captain: None", font=("Inter", 13, "bold"), text_color="#00F0FF")
        self.captain_lbl.pack(pady=2)
        
        self.ground_lbl = ctk.CTkLabel(self.left_card, text="Home: None", font=("Inter", 12), text_color="#8A99AD")
        self.ground_lbl.pack(pady=2)
        
        # Team CRUD buttons container
        self.team_crud_frame = ctk.CTkFrame(self.left_card, fg_color="transparent")
        self.team_crud_frame.pack(pady=20)
        
        self.add_team_btn = ctk.CTkButton(self.team_crud_frame, text="New Team", width=90, fg_color="#00FF87", text_color="#0A1931", hover_color="#00D770", font=("Inter", 11, "bold"), command=self.add_team_modal)
        self.add_team_btn.pack(side="left", padx=5)
        
        self.edit_team_btn = ctk.CTkButton(self.team_crud_frame, text="Edit Team", width=90, fg_color="#00F0FF", text_color="#0A1931", hover_color="#00D0DF", font=("Inter", 11, "bold"), command=self.edit_team_modal)
        self.edit_team_btn.pack(side="left", padx=5)
        
        self.delete_team_btn = ctk.CTkButton(self.team_crud_frame, text="Delete", width=90, fg_color="#FF007F", text_color="#FFFFFF", hover_color="#DF006D", font=("Inter", 11, "bold"), command=self.delete_team_action)
        self.delete_team_btn.pack(side="left", padx=5)

        # ==========================
        # RIGHT PANEL: PLAYER ROSTER
        # ==========================
        self.right_card = ctk.CTkFrame(
            self,
            fg_color="#0E1E38",
            border_color="#1E293B",
            border_width=1,
            corner_radius=12
        )
        self.right_card.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        
        # Header for Roster
        roster_header = ctk.CTkFrame(self.right_card, fg_color="transparent")
        roster_header.pack(fill="x", padx=15, pady=10)
        
        roster_title = ctk.CTkLabel(roster_header, text="PLAYER ROSTER", font=("Outfit", 14, "bold"), text_color="#E2E8F0")
        roster_title.pack(side="left")
        
        # Treeview Data Table
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Roster.Treeview",
            background="#0E1E38",
            foreground="#E2E8F0",
            rowheight=26,
            fieldbackground="#0E1E38",
            font=("Inter", 10)
        )
        style.map(
            "Roster.Treeview",
            background=[('selected', '#122543')],
            foreground=[('selected', '#00F0FF')]
        )
        style.configure(
            "Roster.Treeview.Heading",
            background="#060F24",
            foreground="#FFFFFF",
            font=("Inter", 10, "bold")
        )
        
        self.cols = ("Player Name", "Role", "Batting Style", "Bowling Style", "Jersey")
        self.tree = ttk.Treeview(
            self.right_card,
            columns=self.cols,
            show="headings",
            style="Roster.Treeview"
        )
        
        col_widths = {"Player Name": 140, "Role": 100, "Batting Style": 110, "Bowling Style": 120, "Jersey": 45}
        for col in self.cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=col_widths.get(col, 80), anchor="center" if col != "Player Name" else "w")
            
        self.tree.pack(fill="both", expand=True, padx=15, pady=5)
        self.tree.bind("<Double-1>", self.on_player_double_click)
        
        # Player CRUD and Transfer Buttons
        self.player_crud_frame = ctk.CTkFrame(self.right_card, fg_color="transparent")
        self.player_crud_frame.pack(fill="x", padx=15, pady=15)
        
        self.add_player_btn = ctk.CTkButton(self.player_crud_frame, text="Add Player", width=85, fg_color="#00FF87", text_color="#0A1931", font=("Inter", 11, "bold"), command=self.add_player_modal)
        self.add_player_btn.pack(side="left", padx=3)
        
        self.edit_player_btn = ctk.CTkButton(self.player_crud_frame, text="Edit Player", width=85, fg_color="#00F0FF", text_color="#0A1931", font=("Inter", 11, "bold"), command=self.edit_player_modal)
        self.edit_player_btn.pack(side="left", padx=3)
        
        self.delete_player_btn = ctk.CTkButton(self.player_crud_frame, text="Delete", width=85, fg_color="#FF007F", text_color="#FFFFFF", font=("Inter", 11, "bold"), command=self.delete_player_action)
        self.delete_player_btn.pack(side="left", padx=3)
        
        # Transfer dropdown
        transfer_lbl = ctk.CTkLabel(self.player_crud_frame, text="Transfer To:", font=("Inter", 11), text_color="#8A99AD")
        transfer_lbl.pack(side="left", padx=(15, 3))
        
        self.transfer_team_var = ctk.StringVar()
        self.transfer_dropdown = ctk.CTkComboBox(self.player_crud_frame, values=[], variable=self.transfer_team_var, width=140, font=("Inter", 11))
        self.transfer_dropdown.pack(side="left", padx=3)
        
        self.transfer_btn = ctk.CTkButton(self.player_crud_frame, text="Apply", width=65, font=("Inter", 11, "bold"), command=self.transfer_player_action)
        self.transfer_btn.pack(side="left", padx=3)
        
        # Initialize
        self.populate_teams()

    def populate_teams(self, select_team=None):
        teams = self.db.get_team_list()
        team_names = [t["name"] for t in teams]
        
        self.team_dropdown.configure(values=team_names)
        self.transfer_dropdown.configure(values=team_names)
        
        if team_names:
            default_val = select_team if select_team in team_names else team_names[0]
            self.team_var.set(default_val)
            self.on_team_change(default_val)

    def on_team_change(self, team_name):
        # Fetch team stats/details
        teams = self.db.get_team_list()
        current_team = next((t for t in teams if t["name"] == team_name), None)
        
        if current_team:
            self.team_name_lbl.configure(text=current_team["name"])
            self.captain_lbl.configure(text=f"Captain: {current_team['captain']}")
            self.ground_lbl.configure(text=f"Home: {current_team['home_ground']}")
            
            # Draw Badge on Canvas
            self.draw_badge(current_team["name"], current_team["logo"])
            
            # Populate roster
            self.populate_roster(current_team["name"])

    def draw_badge(self, name, abbreviation):
        # Get team colors or use random sports color hashing
        colors = {
            "CSK": ("#FDB913", "#004BA0"),
            "MI": ("#004B87", "#D1AB3E"),
            "RCB": ("#000000", "#E21D24"),
            "KKR": ("#3A225D", "#B3A123"),
            "RR": ("#EA1B85", "#004BA0"),
            "DC": ("#131A3B", "#E21D24"),
            "SRH": ("#FF822A", "#000000"),
            "PBKS": ("#ED1B24", "#D1D3D4"),
            "GT": ("#0B2240", "#C5A059"),
            "LSG": ("#00A3E0", "#D2B48C")
        }
        
        bg_col, fg_col = colors.get(abbreviation, ("#1E293B", "#E2E8F0"))
        
        self.badge_canvas.delete("all")
        # Glow ring
        self.badge_canvas.create_oval(5, 5, 115, 115, outline=bg_col, width=3)
        # Inner solid shield circle
        self.badge_canvas.create_oval(12, 12, 108, 108, fill=bg_col, outline="#FFFFFF", width=2)
        # Initials Text
        self.badge_canvas.create_text(60, 60, text=abbreviation[:3], fill=fg_col, font=("Outfit", 26, "bold"))

    def populate_roster(self, team_name):
        # Clear Treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        players = self.db.get_team_players(team_name)
        for p in players:
            self.tree.insert("", "end", values=(
                p["name"],
                p["role"],
                p["batting_style"],
                p["bowling_style"],
                p["jersey_number"]
            ))

    def on_player_double_click(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            player_name = self.tree.item(selected_item[0])["values"][0]
            if self.show_player_profile_callback:
                self.show_player_profile_callback(player_name)

    # ==========================
    # TEAM CRUD ACTIONS
    # ==========================
    def delete_team_action(self):
        team = self.team_var.get()
        if not team:
            return
            
        confirm = messagebox.askyesno("Delete Team", f"Are you sure you want to delete {team}?\nAll rostered players will become unassigned.")
        if confirm:
            self.db.delete_team(team)
            self.populate_teams()

    def add_team_modal(self):
        self.spawn_team_form(mode="add")

    def edit_team_modal(self):
        team = self.team_var.get()
        if not team:
            return
        self.spawn_team_form(mode="edit", team_name=team)

    def spawn_team_form(self, mode="add", team_name=None):
        form = ctk.CTkToplevel(self)
        form.title("Add Team" if mode == "add" else "Edit Team")
        form.geometry("380x360")
        form.resizable(False, False)
        form.configure(fg_color="#0A1931")
        form.grab_set() # Modal state
        
        # Form fields
        lbl = ctk.CTkLabel(form, text="TEAM PROFILE", font=("Outfit", 16, "bold"), text_color="#00F0FF")
        lbl.pack(pady=15)
        
        name_lbl = ctk.CTkLabel(form, text="Team Name:", font=("Inter", 11), text_color="#8A99AD")
        name_lbl.pack(anchor="w", padx=25, pady=2)
        name_entry = ctk.CTkEntry(form, width=330, font=("Inter", 12))
        name_entry.pack(padx=25, pady=2)
        
        logo_lbl = ctk.CTkLabel(form, text="Abbreviation / Logo (e.g. CSK):", font=("Inter", 11), text_color="#8A99AD")
        logo_lbl.pack(anchor="w", padx=25, pady=2)
        logo_entry = ctk.CTkEntry(form, width=330, font=("Inter", 12))
        logo_entry.pack(padx=25, pady=2)
        
        ground_lbl = ctk.CTkLabel(form, text="Home Ground Stadium:", font=("Inter", 11), text_color="#8A99AD")
        ground_lbl.pack(anchor="w", padx=25, pady=2)
        ground_entry = ctk.CTkEntry(form, width=330, font=("Inter", 12))
        ground_entry.pack(padx=25, pady=2)
        
        cap_lbl = ctk.CTkLabel(form, text="Team Captain Name:", font=("Inter", 11), text_color="#8A99AD")
        cap_lbl.pack(anchor="w", padx=25, pady=2)
        cap_entry = ctk.CTkEntry(form, width=330, font=("Inter", 12))
        cap_entry.pack(padx=25, pady=2)
        
        # Populate fields if editing
        if mode == "edit" and team_name:
            teams = self.db.get_team_list()
            t = next((team for team in teams if team["name"] == team_name), None)
            if t:
                name_entry.insert(0, t["name"])
                logo_entry.insert(0, t["logo"])
                ground_entry.insert(0, t["home_ground"])
                cap_entry.insert(0, t["captain"])
                
        def save():
            name = name_entry.get().strip()
            logo = logo_entry.get().strip().upper()
            ground = ground_entry.get().strip()
            captain = cap_entry.get().strip()
            
            if not name or not logo or not ground or not captain:
                messagebox.showerror("Error", "All fields are required!", parent=form)
                return
                
            if mode == "add":
                self.db.add_team(name, logo, ground, captain)
            else:
                self.db.update_team(team_name, name, logo, ground, captain)
                
            form.destroy()
            self.populate_teams(select_team=name)
            
        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        save_btn = ctk.CTkButton(btn_frame, text="Save", width=120, fg_color="#00FF87", text_color="#0A1931", command=save)
        save_btn.pack(side="left", padx=10)
        
        cancel_btn = ctk.CTkButton(btn_frame, text="Cancel", width=120, fg_color="#1E293B", text_color="#FFFFFF", command=form.destroy)
        cancel_btn.pack(side="left", padx=10)

    # ==========================
    # PLAYER CRUD ACTIONS
    # ==========================
    def delete_player_action(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a player to delete.")
            return
            
        player_name = self.tree.item(selected_item[0])["values"][0]
        confirm = messagebox.askyesno("Delete Player", f"Are you sure you want to delete {player_name} from the database?")
        if confirm:
            self.db.delete_player(player_name)
            self.on_team_change(self.team_var.get())

    def transfer_player_action(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a player to transfer.")
            return
            
        player_name = self.tree.item(selected_item[0])["values"][0]
        target_team = self.transfer_team_var.get()
        
        if not target_team:
            return
            
        self.db.transfer_player(player_name, target_team)
        self.on_team_change(self.team_var.get())

    def add_player_modal(self):
        self.spawn_player_form(mode="add")

    def edit_player_modal(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a player to edit.")
            return
        player_name = self.tree.item(selected_item[0])["values"][0]
        self.spawn_player_form(mode="edit", player_name=player_name)

    def spawn_player_form(self, mode="add", player_name=None):
        form = ctk.CTkToplevel(self)
        form.title("Add Player" if mode == "add" else "Edit Player")
        form.geometry("380x440")
        form.resizable(False, False)
        form.configure(fg_color="#0A1931")
        form.grab_set()
        
        lbl = ctk.CTkLabel(form, text="PLAYER DETAILS", font=("Outfit", 16, "bold"), text_color="#00F0FF")
        lbl.pack(pady=15)
        
        name_lbl = ctk.CTkLabel(form, text="Player Name:", font=("Inter", 11), text_color="#8A99AD")
        name_lbl.pack(anchor="w", padx=25, pady=2)
        name_entry = ctk.CTkEntry(form, width=330, font=("Inter", 12))
        name_entry.pack(padx=25, pady=2)
        
        role_lbl = ctk.CTkLabel(form, text="Playing Role:", font=("Inter", 11), text_color="#8A99AD")
        role_lbl.pack(anchor="w", padx=25, pady=2)
        role_entry = ctk.CTkComboBox(form, values=["Batter", "Bowler", "All-Rounder", "Wicketkeeper"], width=330)
        role_entry.pack(padx=25, pady=2)
        
        bat_lbl = ctk.CTkLabel(form, text="Batting Style:", font=("Inter", 11), text_color="#8A99AD")
        bat_lbl.pack(anchor="w", padx=25, pady=2)
        bat_entry = ctk.CTkComboBox(form, values=["Right Handed", "Left Handed"], width=330)
        bat_entry.pack(padx=25, pady=2)
        
        bowl_lbl = ctk.CTkLabel(form, text="Bowling Style:", font=("Inter", 11), text_color="#8A99AD")
        bowl_lbl.pack(anchor="w", padx=25, pady=2)
        bowl_entry = ctk.CTkEntry(form, width=330, font=("Inter", 12))
        bowl_entry.pack(padx=25, pady=2)
        bowl_entry.insert(0, "Right-arm Fast-medium")
        
        jersey_lbl = ctk.CTkLabel(form, text="Jersey Number:", font=("Inter", 11), text_color="#8A99AD")
        jersey_lbl.pack(anchor="w", padx=25, pady=2)
        jersey_entry = ctk.CTkEntry(form, width=330, font=("Inter", 12))
        jersey_entry.pack(padx=25, pady=2)
        jersey_entry.insert(0, "18")
        
        # Populate values if editing
        if mode == "edit" and player_name:
            p = self.db.get_player_profile(player_name)
            if p:
                name_entry.insert(0, p["name"])
                role_entry.set(p["role"])
                bat_entry.set(p["batting_style"])
                bowl_entry.delete(0, tk.END)
                bowl_entry.insert(0, p["bowling_style"])
                jersey_entry.delete(0, tk.END)
                jersey_entry.insert(0, str(p["jersey_number"]))
                
        def save():
            name = name_entry.get().strip()
            role = role_entry.get().strip()
            bat_style = bat_entry.get().strip()
            bowl_style = bowl_entry.get().strip()
            jersey_str = jersey_entry.get().strip()
            
            if not name or not role or not bat_style or not bowl_style or not jersey_str:
                messagebox.showerror("Error", "All fields are required!", parent=form)
                return
                
            try:
                jersey = int(jersey_str)
            except ValueError:
                messagebox.showerror("Error", "Jersey number must be an integer!", parent=form)
                return
                
            current_team = self.team_var.get()
            
            if mode == "add":
                self.db.add_player(name, current_team, role, bat_style, bowl_style, jersey)
            else:
                self.db.update_player(player_name, name, current_team, role, bat_style, bowl_style, jersey)
                
            form.destroy()
            self.on_team_change(current_team)
            
        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        save_btn = ctk.CTkButton(btn_frame, text="Save", width=120, fg_color="#00FF87", text_color="#0A1931", command=save)
        save_btn.pack(side="left", padx=10)
        
        cancel_btn = ctk.CTkButton(btn_frame, text="Cancel", width=120, fg_color="#1E293B", text_color="#FFFFFF", command=form.destroy)
        cancel_btn.pack(side="left", padx=10)
