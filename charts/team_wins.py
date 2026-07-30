from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import seaborn as sns
from charts.theme import apply_chart_theme, THEME_COLORS

def show_team_wins(matches_df, parent=None):
    wins = matches_df["winner"].value_counts().head(10)
    fig, ax = plt.subplots(figsize=(6, 4))
    
    # Generate custom colors cycling through neon cyan and pink
    colors = [THEME_COLORS["cyan"] if i % 2 == 0 else THEME_COLORS["pink"] for i in range(len(wins))]
    
    sns.barplot(
        x=wins.values,
        y=wins.index,
        ax=ax,
        palette=colors,
        hue=wins.index,
        legend=False
    )
    
    ax.set_title("Matches Won By Team")
    ax.set_xlabel("Wins")
    ax.set_ylabel("")
    
    apply_chart_theme(fig, ax)
    
    if parent:
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(side="left", padx=10, pady=10, fill="both", expand=True)
        return canvas
    return fig
