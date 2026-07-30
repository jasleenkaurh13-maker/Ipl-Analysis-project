import matplotlib.pyplot as plt
import seaborn as sns

# Color palette definition matching the neon sports theme
THEME_COLORS = {
    "bg_dark": "#0A1931",
    "bg_card": "#112240",
    "text": "#E2E8F0",
    "grid": "#1E293B",
    "cyan": "#00F0FF",
    "pink": "#FF007F",
    "gold": "#FFD700",
    "green": "#00FF87",
    "purple": "#A855F7",
    "orange": "#FF822A"
}

PALETTE = [
    THEME_COLORS["cyan"],
    THEME_COLORS["pink"],
    THEME_COLORS["gold"],
    THEME_COLORS["green"],
    THEME_COLORS["purple"],
    THEME_COLORS["orange"]
]

def apply_chart_theme(fig, ax):
    """Applies the uniform dark-blue neon sports styling to a Matplotlib figure and axis."""
    # Set background colors
    fig.patch.set_facecolor(THEME_COLORS["bg_dark"])
    ax.set_facecolor(THEME_COLORS["bg_dark"])
    
    # Configure spines
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(THEME_COLORS["grid"])
        ax.spines[spine].set_linewidth(1.5)
        
    # Configure ticks and labels
    ax.tick_params(colors=THEME_COLORS["text"], which="both", labelsize=9)
    ax.xaxis.label.set_color(THEME_COLORS["text"])
    ax.yaxis.label.set_color(THEME_COLORS["text"])
    ax.title.set_color(THEME_COLORS["text"])
    ax.title.set_weight("bold")
    ax.title.set_fontsize(12)
    
    # Configure grid
    ax.grid(True, linestyle="--", alpha=0.3, color=THEME_COLORS["grid"])
    
    # Configure legend if it exists
    legend = ax.get_legend()
    if legend:
        legend.get_frame().set_facecolor(THEME_COLORS["bg_card"])
        legend.get_frame().set_edgecolor(THEME_COLORS["grid"])
        for text in legend.get_texts():
            text.set_color(THEME_COLORS["text"])
            
    # Set layout padding
    fig.tight_layout()
