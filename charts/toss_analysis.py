from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from charts.theme import apply_chart_theme, THEME_COLORS

def show_toss_analysis(matches_df, parent=None):
    toss_data = matches_df["toss_decision"].value_counts()
    fig, ax = plt.subplots(figsize=(5, 4))
    
    colors = [THEME_COLORS["cyan"], THEME_COLORS["pink"]]
    
    wedges, texts, autotexts = ax.pie(
        toss_data.values,
        labels=[t.upper() for t in toss_data.index],
        autopct="%1.1f%%",
        startangle=90,
        colors=colors,
        textprops=dict(color=THEME_COLORS["text"], weight="bold")
    )
    
    for autotext in autotexts:
        autotext.set_color("#0A1931")
        autotext.set_weight("bold")
        
    ax.set_title("Toss Decision Analysis")
    apply_chart_theme(fig, ax)
    ax.grid(False)
    
    if parent:
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(side="left", padx=10, pady=10, fill="both", expand=True)
        return canvas
    return fig
