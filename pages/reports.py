import os
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
import pandas as pd

# PDF Export (ReportLab) imports
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

# Excel Export (OpenPyXL) imports
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

class ReportsPage(ctk.CTkFrame):
    def __init__(self, parent, db, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.db = db
        
        # Grid structure: three columns of export options
        self.grid_columnconfigure((0, 1, 2), weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Ensure reports output directory exists
        os.makedirs("reports", exist_ok=True)
        
        # ==========================
        # CARD 1: TEAM EXPORTS
        # ==========================
        self.team_card = ctk.CTkFrame(self, fg_color="#0E1E38", border_color="#1E293B", border_width=1, corner_radius=12)
        self.team_card.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        team_title = ctk.CTkLabel(self.team_card, text="👥 TEAM REPORTS", font=("Outfit", 14, "bold"), text_color="#00F0FF")
        team_title.pack(pady=15)
        
        team_desc = "Generate a comprehensive analysis report for a specific IPL franchise, including player rosters, top runs, and wickets."
        self.team_desc_lbl = ctk.CTkLabel(self.team_card, text=team_desc, font=("Inter", 11), text_color="#8A99AD", wraplength=200, justify="center")
        self.team_desc_lbl.pack(padx=15, pady=5)
        
        # Team Selector
        self.team_var = ctk.StringVar()
        self.team_dropdown = ctk.CTkComboBox(self.team_card, values=[], variable=self.team_var, font=("Inter", 12), width=180)
        self.team_dropdown.pack(pady=20)
        
        self.team_pdf_btn = ctk.CTkButton(self.team_card, text="Export PDF Report", fg_color="#00FF87", text_color="#0A1931", hover_color="#00D770", font=("Inter", 12, "bold"), command=self.export_team_pdf)
        self.team_pdf_btn.pack(pady=5)
        
        self.team_xls_btn = ctk.CTkButton(self.team_card, text="Export Excel Sheet", fg_color="#00F0FF", text_color="#0A1931", hover_color="#00D0DF", font=("Inter", 12, "bold"), command=self.export_team_excel)
        self.team_xls_btn.pack(pady=5)

        # ==========================
        # CARD 2: SEASON EXPORTS
        # ==========================
        self.season_card = ctk.CTkFrame(self, fg_color="#0E1E38", border_color="#1E293B", border_width=1, corner_radius=12)
        self.season_card.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        
        season_title = ctk.CTkLabel(self.season_card, text="📊 SEASON REPORTS", font=("Outfit", 14, "bold"), text_color="#FFD700")
        season_title.pack(pady=15)
        
        season_desc = "Export a full season dossier containing Champion details, match counts, tournament Orange/Purple cap metrics, and boundaries."
        self.season_desc_lbl = ctk.CTkLabel(self.season_card, text=season_desc, font=("Inter", 11), text_color="#8A99AD", wraplength=200, justify="center")
        self.season_desc_lbl.pack(padx=15, pady=5)
        
        # Season Selector
        self.season_var = ctk.StringVar()
        self.season_dropdown = ctk.CTkComboBox(self.season_card, values=[], variable=self.season_var, font=("Inter", 12), width=180)
        self.season_dropdown.pack(pady=20)
        
        self.season_pdf_btn = ctk.CTkButton(self.season_card, text="Export PDF Report", fg_color="#00FF87", text_color="#0A1931", hover_color="#00D770", font=("Inter", 12, "bold"), command=self.export_season_pdf)
        self.season_pdf_btn.pack(pady=5)
        
        self.season_xls_btn = ctk.CTkButton(self.season_card, text="Export Excel Sheet", fg_color="#00F0FF", text_color="#0A1931", hover_color="#00D0DF", font=("Inter", 12, "bold"), command=self.export_season_excel)
        self.season_xls_btn.pack(pady=5)

        # ==========================
        # CARD 3: PLAYER EXPORTS
        # ==========================
        self.player_card = ctk.CTkFrame(self, fg_color="#0E1E38", border_color="#1E293B", border_width=1, corner_radius=12)
        self.player_card.grid(row=0, column=2, padx=10, pady=10, sticky="nsew")
        
        player_title = ctk.CTkLabel(self.player_card, text="⭐ PLAYER DOSSIERS", font=("Outfit", 14, "bold"), text_color="#FF007F")
        player_title.pack(pady=15)
        
        player_desc = "Generate a custom PDF player profile containing comprehensive career history, batting/bowling statistics, and fielding scorecard."
        self.player_desc_lbl = ctk.CTkLabel(self.player_card, text=player_desc, font=("Inter", 11), text_color="#8A99AD", wraplength=200, justify="center")
        self.player_desc_lbl.pack(padx=15, pady=5)
        
        # Player Selector
        self.player_var = ctk.StringVar()
        self.player_dropdown = ctk.CTkComboBox(self.player_card, values=[], variable=self.player_var, font=("Inter", 12), width=180)
        self.player_dropdown.pack(pady=20)
        
        self.player_pdf_btn = ctk.CTkButton(self.player_card, text="Export PDF Profile", fg_color="#00FF87", text_color="#0A1931", hover_color="#00D770", font=("Inter", 12, "bold"), command=self.export_player_pdf)
        self.player_pdf_btn.pack(pady=5)
        
        # Initialize combobox values
        self.populate_dropdowns()

    def populate_dropdowns(self):
        # 1. Populate teams
        teams = [t["name"] for t in self.db.get_team_list()]
        self.team_dropdown.configure(values=teams)
        if teams:
            self.team_var.set(teams[0])
            
        # 2. Populate seasons
        seasons = self.db.get_season_list()
        self.season_dropdown.configure(values=seasons)
        if seasons:
            self.season_var.set(seasons[0])
            
        # 3. Populate players
        players = self.db.get_player_list()
        self.player_dropdown.configure(values=players)
        if players:
            self.player_var.set("V Kohli" if "V Kohli" in players else players[0])

    # ==========================
    # EXPORT LOGIC: PDF (ReportLab)
    # ==========================

    def export_team_pdf(self):
        team = self.team_var.get()
        if not team:
            return
            
        filename = f"reports/{team.replace(' ', '_')}_Report.pdf"
        doc = SimpleDocTemplate(filename, pagesize=letter, leftMargin=40, rightMargin=40, topMargin=40, bottomMargin=40)
        styles = getSampleStyleSheet()
        
        # Custom styles matching theme
        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=24,
            textColor=colors.HexColor('#0A1931'),
            spaceAfter=15
        )
        
        section_style = ParagraphStyle(
            'SectionStyle',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=14,
            textColor=colors.HexColor('#1E3A8A'),
            spaceBefore=12,
            spaceAfter=6
        )
        
        body_style = ParagraphStyle(
            'BodyStyle',
            parent=styles['BodyText'],
            fontName='Helvetica',
            fontSize=10,
            textColor=colors.HexColor('#334155'),
            spaceAfter=8
        )
        
        story = []
        story.append(Paragraph(f"🏏 IPL Franchise Dossier: {team}", title_style))
        story.append(Spacer(1, 10))
        
        # Team Profile details
        teams_list = self.db.get_team_list()
        t_profile = next((t for t in teams_list if t["name"] == team), None)
        if t_profile:
            story.append(Paragraph(f"<b>Captain:</b> {t_profile['captain']}", body_style))
            story.append(Paragraph(f"<b>Home Ground:</b> {t_profile['home_ground']}", body_style))
            story.append(Spacer(1, 10))
            
        # Fetch Top Batters
        story.append(Paragraph("Top Run Scorers (Overall)", section_style))
        df_bat = self.db.get_batting_stats(team=team, limit=5)
        if not df_bat.empty:
            data = [["Rank", "Player", "Matches", "Runs", "Average", "Strike Rate"]]
            for idx, r in df_bat.iterrows():
                data.append([idx+1, r["player_name"], r["matches"], r["runs"], r["average"], r["strike_rate"]])
                
            table = Table(data, colWidths=[40, 150, 60, 60, 60, 70])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0E1E38')),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,0), 10),
                ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#F8FAFC')),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
                ('BOTTOMPADDING', (0,0), (-1,-1), 5),
                ('TOPPADDING', (0,0), (-1,-1), 5),
            ]))
            story.append(table)
            
        story.append(Spacer(1, 15))
        
        # Fetch Top Bowlers
        story.append(Paragraph("Top Wicket Takers (Overall)", section_style))
        df_bowl = self.db.get_bowling_stats(team=team, limit=5)
        if not df_bowl.empty:
            data = [["Rank", "Player", "Matches", "Wickets", "Economy", "Best"]]
            for idx, r in df_bowl.iterrows():
                data.append([idx+1, r["player_name"], r["matches"], r["wickets"], r["economy"], r["best_figures"]])
                
            table = Table(data, colWidths=[40, 150, 60, 60, 60, 70])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0E1E38')),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,0), 10),
                ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#F8FAFC')),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
                ('BOTTOMPADDING', (0,0), (-1,-1), 5),
                ('TOPPADDING', (0,0), (-1,-1), 5),
            ]))
            story.append(table)
            
        try:
            doc.build(story)
            messagebox.showinfo("Export Successful", f"PDF report successfully saved to:\n{os.path.abspath(filename)}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"Unable to generate PDF:\n\n{e}")

    def export_player_pdf(self):
        player = self.player_var.get()
        if not player:
            return
            
        filename = f"reports/{player.replace(' ', '_')}_Profile.pdf"
        doc = SimpleDocTemplate(filename, pagesize=letter, leftMargin=40, rightMargin=40, topMargin=40, bottomMargin=40)
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=24,
            textColor=colors.HexColor('#0A1931'),
            spaceAfter=15
        )
        
        section_style = ParagraphStyle(
            'SectionStyle',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=14,
            textColor=colors.HexColor('#1E3A8A'),
            spaceBefore=12,
            spaceAfter=6
        )
        
        body_style = ParagraphStyle(
            'BodyStyle',
            parent=styles['BodyText'],
            fontName='Helvetica',
            fontSize=10,
            textColor=colors.HexColor('#334155'),
            spaceAfter=8
        )
        
        story = []
        story.append(Paragraph(f"⭐ Player Performance Dossier", title_style))
        story.append(Spacer(1, 10))
        
        p = self.db.get_player_profile(player)
        if p:
            story.append(Paragraph(f"<b>Name:</b> {p['name']}", body_style))
            story.append(Paragraph(f"<b>Team:</b> {p['team']}", body_style))
            story.append(Paragraph(f"<b>Role:</b> {p['role']}", body_style))
            story.append(Paragraph(f"<b>Jersey Number:</b> #{p['jersey_number']}", body_style))
            story.append(Paragraph(f"<b>Batting Style:</b> {p['batting_style']}", body_style))
            story.append(Paragraph(f"<b>Bowling Style:</b> {p['bowling_style']}", body_style))
            story.append(Spacer(1, 15))
            
            story.append(Paragraph("Batting Career Metrics", section_style))
            bat_data = [
                ["Matches", "Runs", "Average", "Strike Rate", "Highest Score", "Fours (4s)", "Sixes (6s)"],
                [p["matches"], p["runs"], p["average"], p["strike_rate"], p["highest_score"], p["fours"], p["sixes"]]
            ]
            t1 = Table(bat_data, colWidths=[60, 60, 70, 70, 80, 70, 70])
            t1.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#FF822A')),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#FFF3EB')),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
                ('BOTTOMPADDING', (0,0), (-1,-1), 5),
                ('TOPPADDING', (0,0), (-1,-1), 5),
            ]))
            story.append(t1)
            story.append(Spacer(1, 15))
            
            story.append(Paragraph("Bowling Career Metrics", section_style))
            bowl_data = [
                ["Matches", "Wickets", "Economy", "Catches", "Run Outs", "Stumpings"],
                [p["matches"], p["wickets"], p["economy"], p["catches"], p["run_outs"], p["stumpings"]]
            ]
            t2 = Table(bowl_data, colWidths=[80, 80, 80, 80, 80, 80])
            t2.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#8B5CF6')),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#F5F3FF')),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
                ('BOTTOMPADDING', (0,0), (-1,-1), 5),
                ('TOPPADDING', (0,0), (-1,-1), 5),
            ]))
            story.append(t2)
            
        try:
            doc.build(story)
            messagebox.showinfo("Export Successful", f"PDF profile successfully saved to:\n{os.path.abspath(filename)}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"Unable to generate PDF:\n\n{e}")

    def export_season_pdf(self):
        season = self.season_var.get()
        if not season:
            return
            
        filename = f"reports/IPL_Season_{season}_Report.pdf"
        doc = SimpleDocTemplate(filename, pagesize=letter, leftMargin=40, rightMargin=40, topMargin=40, bottomMargin=40)
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=24,
            textColor=colors.HexColor('#0A1931'),
            spaceAfter=15
        )
        
        section_style = ParagraphStyle(
            'SectionStyle',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=14,
            textColor=colors.HexColor('#1E3A8A'),
            spaceBefore=12,
            spaceAfter=6
        )
        
        body_style = ParagraphStyle(
            'BodyStyle',
            parent=styles['BodyText'],
            fontName='Helvetica',
            fontSize=10,
            textColor=colors.HexColor('#334155'),
            spaceAfter=8
        )
        
        story = []
        story.append(Paragraph(f"🏆 IPL Tournament Report: Season {season}", title_style))
        story.append(Spacer(1, 10))
        
        stats = self.db.get_season_stats(season)
        story.append(Paragraph(f"<b>Champion Team:</b> {stats['champion']}", body_style))
        story.append(Paragraph(f"<b>Runner-Up Team:</b> {stats['runner_up']}", body_style))
        story.append(Paragraph(f"<b>Orange Cap Winner:</b> {stats['orange_cap']}", body_style))
        story.append(Paragraph(f"<b>Purple Cap Winner:</b> {stats['purple_cap']}", body_style))
        story.append(Spacer(1, 15))
        
        story.append(Paragraph("Tournament Statistical Aggregates", section_style))
        agg_data = [
            ["Total Runs Scored", "Total Wickets Taken", "Total Fours Hit", "Total Sixes Hit"],
            [f"{stats['runs']:,}", f"{stats['wickets']:,}", f"{stats['fours']:,}", f"{stats['sixes']:,}"]
        ]
        t = Table(agg_data, colWidths=[120, 120, 120, 120])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0E1E38')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#F8FAFC')),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
            ('BOTTOMPADDING', (0,0), (-1,-1), 5),
            ('TOPPADDING', (0,0), (-1,-1), 5),
        ]))
        story.append(t)
        
        try:
            doc.build(story)
            messagebox.showinfo("Export Successful", f"PDF season report successfully saved to:\n{os.path.abspath(filename)}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"Unable to generate PDF:\n\n{e}")

    # ==========================
    # EXPORT LOGIC: EXCEL (OpenPyXL)
    # ==========================

    def export_team_excel(self):
        team = self.team_var.get()
        if not team:
            return
            
        filename = f"reports/{team.replace(' ', '_')}_Report.xlsx"
        
        try:
            wb = openpyxl.Workbook()
            # Rename default sheet
            ws_bat = wb.active
            ws_bat.title = "Batting Stats"
            
            # Fetch batting stats
            df_bat = self.db.get_batting_stats(team=team, limit=50)
            self.write_df_to_excel(ws_bat, df_bat, header_color="FFA500") # Orange header for batting
            
            # Add second sheet for bowling
            ws_bowl = wb.create_sheet(title="Bowling Stats")
            df_bowl = self.db.get_bowling_stats(team=team, limit=50)
            self.write_df_to_excel(ws_bowl, df_bowl, header_color="8A2BE2") # Purple header for bowling
            
            wb.save(filename)
            messagebox.showinfo("Export Successful", f"Excel sheet successfully saved to:\n{os.path.abspath(filename)}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"Unable to generate Excel:\n\n{e}")

    def export_season_excel(self):
        season = self.season_var.get()
        if not season:
            return
            
        filename = f"reports/IPL_Season_{season}_Report.xlsx"
        
        try:
            wb = openpyxl.Workbook()
            
            # Sheet 1: Season Summary
            ws_sum = wb.active
            ws_sum.title = "Summary"
            
            stats = self.db.get_season_stats(season)
            
            ws_sum.append(["IPL SEASON ANALYSIS", season])
            ws_sum.append([])
            ws_sum.append(["Winner", stats["champion"]])
            ws_sum.append(["Runner Up", stats["runner_up"]])
            ws_sum.append(["Orange Cap", stats["orange_cap"]])
            ws_sum.append(["Purple Cap", stats["purple_cap"]])
            ws_sum.append([])
            ws_sum.append(["Aggregate Metrics"])
            ws_sum.append(["Total Runs", stats["runs"]])
            ws_sum.append(["Total Wickets", stats["wickets"]])
            ws_sum.append(["Total Fours", stats["fours"]])
            ws_sum.append(["Total Sixes", stats["sixes"]])
            
            # Apply styling
            for row in ws_sum.iter_rows(min_row=1, max_row=1, min_col=1, max_col=2):
                for cell in row:
                    cell.font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
                    cell.fill = PatternFill(fill_type="solid", start_color="1E3A8A")
                    
            # Auto width columns
            for col in ws_sum.columns:
                max_len = max(len(str(cell.value or '')) for cell in col)
                col_letter = openpyxl.utils.get_column_letter(col[0].column)
                ws_sum.column_dimensions[col_letter].width = max(max_len + 3, 15)
                
            wb.save(filename)
            messagebox.showinfo("Export Successful", f"Excel sheet successfully saved to:\n{os.path.abspath(filename)}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"Unable to generate Excel:\n\n{e}")

    def write_df_to_excel(self, ws, df, header_color="1F497D"):
        if df.empty:
            ws.append(["No data available for this selection"])
            return
            
        # Append Header
        headers = [col.replace("_", " ").upper() for col in df.columns]
        ws.append(headers)
        
        # Append rows
        for idx, row in df.iterrows():
            ws.append(row.tolist())
            
        # Style Header
        header_fill = PatternFill(fill_type="solid", start_color=header_color)
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")
            
        # Auto width columns
        for col in ws.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = openpyxl.utils.get_column_letter(col[0].column)
            ws.column_dimensions[col_letter].width = max(max_len + 3, 12)
            
        # Cell border style
        thin = Side(border_style="thin", color="CBD5E1")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
            for cell in row:
                cell.border = border
