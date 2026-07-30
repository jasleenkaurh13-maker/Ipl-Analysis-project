from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import seaborn as sns
from charts.theme import apply_chart_theme, THEME_COLORS

def show_player_of_match(matches_df, parent=None):
    pom = matches_df["player_of_match"].value_counts().head(10)
    fig, ax = plt.subplots(figsize=(6, 4))
    
    colors = [THEME_COLORS["gold"] if i % 2 == 0 else THEME_COLORS["green"] for i in range(len(pom))]
    
    sns.barplot(
        x=pom.values,
        y=pom.index,
        ax=ax,
        palette=colors,
        hue=pom.index,
        legend=False
    )
    
    ax.set_title("Top 10 Player of Match Awards")
    ax.set_xlabel("Awards Won")
    ax.set_ylabel("")
    
    apply_chart_theme(fig, ax)
    
    if parent:
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(side="right", padx=10, pady=10, fill="both", expand=True)
        return canvas
    return fig
