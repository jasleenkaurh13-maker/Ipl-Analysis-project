from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import seaborn as sns
from charts.theme import apply_chart_theme, THEME_COLORS

def show_venue_analysis(matches_df, parent=None):
    venue_data = matches_df["venue"].value_counts().head(10)
    fig, ax = plt.subplots(figsize=(6, 4))
    
    colors = [THEME_COLORS["purple"] if i % 2 == 0 else THEME_COLORS["orange"] for i in range(len(venue_data))]
    
    sns.barplot(
        x=venue_data.values,
        y=venue_data.index,
        ax=ax,
        palette=colors,
        hue=venue_data.index,
        legend=False
    )
    
    ax.set_title("Top 10 IPL Venues")
    ax.set_xlabel("Matches Hosted")
    ax.set_ylabel("")
    
    apply_chart_theme(fig, ax)
    
    if parent:
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(side="right", padx=10, pady=10, fill="both", expand=True)
        return canvas
    return fig
