import patch_tkinter
import os
import sys
import customtkinter as ctk
import tkinter as tk
from PIL import Image

from database import IPLDatabase
from components.animated_background import AnimatedBackground
from components.sidebar import Sidebar
from components.header import Header

# Import all pages
from pages.home_dashboard import HomeDashboardPage
from pages.batting_analytics import BattingAnalyticsPage
from pages.bowling_analytics import BowlingAnalyticsPage
from pages.fielding_analytics import FieldingAnalyticsPage
from pages.team_management import TeamManagementPage
from pages.player_profile import PlayerProfilePage
from pages.player_comparison import PlayerComparisonPage
from pages.season_analytics import SeasonAnalyticsPage
from pages.venue_analytics import VenueAnalyticsPage
from pages.reports import ReportsPage
from pages.settings import SettingsPage

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def find_image_path(filename):
    """Searches for image file in multiple directories with fallback extensions."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Directories to search (handles relative execution paths safely)
    search_dirs = [
        script_dir,
        os.path.join(script_dir, "images"),
        os.getcwd(),
        os.path.join(os.getcwd(), "images")
    ]
    
    base, ext = os.path.splitext(filename)
    # Target extensions to try in sequence
    extensions = [ext, ".webp", ".jfif", ".jpg", ".jpeg", ".png"]
    
    # Special lookup mapping for '5' which is '5jfif.jfif' in images folder
    if base == "5":
        extensions.append("jfif.jfif")

    for directory in search_dirs:
        for f_ext in extensions:
            candidate_name = f"{base}{f_ext}"
            if base == "5" and f_ext == "jfif.jfif":
                candidate_name = "5jfif.jfif"
                
            candidate_path = os.path.join(directory, candidate_name)
            if os.path.exists(candidate_path):
                return candidate_path
                
    return None

class AnimatedCarousel(ctk.CTkFrame):
    def __init__(self, parent, images, on_explore_click=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.images = images
        self.current_idx = 0
        self.slideshow_after_id = None
        self.image_objects = []  # Persistent list to prevent garbage collection of CTkImages
        self.on_explore_click = on_explore_click

        # Container for clipping sliding labels
        self.slide_container = ctk.CTkFrame(self, fg_color="transparent")
        self.slide_container.pack(fill="both", expand=True)

        # Initial label
        self.current_label = ctk.CTkLabel(self.slide_container, text="")
        self.current_label.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)

        # Bind resize event to scale images dynamically
        self.slide_container.bind("<Configure>", self.on_resize)

        # Indicator dots container (floats on top of the slide container)
        self.indicator_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.indicator_frame.place(relx=0.5, rely=0.95, anchor="center")

        self.indicators = []
        for i in range(len(self.images)):
            dot = ctk.CTkLabel(
                self.indicator_frame,
                text="●",
                font=("Inter", 14),
                text_color="#8A99AD" if i != 0 else "#00F0FF"
            )
            dot.pack(side="left", padx=5)
            self.indicators.append(dot)

        # Explore Button (arrow to open fields)
        if self.on_explore_click:
            self.explore_btn = ctk.CTkButton(
                self,
                text="EXPLORE FIELDS  ➔",
                font=("Outfit", 14, "bold"),
                fg_color="#00F0FF",
                text_color="#060F24",
                hover_color="#FFFFFF",
                corner_radius=20,
                width=180,
                height=40,
                command=self.on_explore_click
            )
            self.explore_btn.place(relx=0.5, rely=0.82, anchor="center")

        # Start automatic transitions
        self.start_slideshow()

    def on_resize(self, event):
        """Dynamic resizing handler that maintains aspect ratio on window changes."""
        self.update_image_display()

    def update_image_display(self):
        if not self.images:
            return

        width = self.slide_container.winfo_width()
        height = self.slide_container.winfo_height()

        # Fallback to standard display dimensions if label geometry is not resolved yet
        if width <= 10 or height <= 10:
            width = 800
            height = 500

        pil_img = self.images[self.current_idx]
        img_w, img_h = pil_img.size

        # Calculate best-fit dimensions maintaining aspect ratio
        ratio = min(width / img_w, height / img_h)
        new_w = max(int(img_w * ratio), 10)
        new_h = max(int(img_h * ratio), 10)

        try:
            # Create CustomTkinter image instance
            ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(new_w, new_h))
            
            # Store in persistent list to prevent garbage collection
            self.image_objects.append(ctk_img)
            if len(self.image_objects) > 20:
                self.image_objects.pop(0)

            self.current_label.configure(image=ctk_img, text="")
            self.current_label.image = ctk_img  # Reference to avoid garbage collection
        except Exception as e:
            print(f"Error configuring CTkImage display label: {e}")

        # Sync visual indicator dots
        self.update_indicators()

    def update_indicators(self):
        for i, dot in enumerate(self.indicators):
            if i == self.current_idx:
                dot.configure(text_color="#00F0FF")
            else:
                dot.configure(text_color="#8A99AD")

    def start_slideshow(self):
        if self.images:
            self.slideshow_after_id = self.after(3000, self.next_slide)

    def next_slide(self):
        if not self.images or len(self.images) < 2:
            return
        # Get next index
        next_idx = (self.current_idx + 1) % len(self.images)
        self.animate_slide_transition(next_idx)

    def animate_slide_transition(self, next_idx):
        """Prepares the next slide off-screen and launches the slide animation loop."""
        width = self.slide_container.winfo_width()
        height = self.slide_container.winfo_height()
        if width <= 10 or height <= 10:
            width = 800
            height = 500

        # Create next label
        self.next_label = ctk.CTkLabel(self.slide_container, text="")

        # Load next image
        pil_img = self.images[next_idx]
        img_w, img_h = pil_img.size
        ratio = min(width / img_w, height / img_h)
        new_w = max(int(img_w * ratio), 10)
        new_h = max(int(img_h * ratio), 10)

        try:
            ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(new_w, new_h))
            self.image_objects.append(ctk_img)
            self.next_label.configure(image=ctk_img, text="")
            self.next_label.image = ctk_img
        except Exception as e:
            print(f"Error preparing transition image: {e}")
            return

        # Place next label off-screen to the right
        self.next_label.place(relx=1.0, rely=0.0, relwidth=1.0, relheight=1.0)

        # Initialize slide animation coordinates
        self.slide_relx = 0.0
        self.next_idx = next_idx
        
        self.run_slide_animation()

    def run_slide_animation(self):
        """Horizontal slide transition shift loops."""
        self.slide_relx -= 0.08  # Animates sliding shift step (~12 frames)
        
        if self.slide_relx > -1.0:
            self.current_label.place_configure(relx=self.slide_relx)
            self.next_label.place_configure(relx=self.slide_relx + 1.0)
            self.slideshow_after_id = self.after(15, self.run_slide_animation)
        else:
            # Slide complete
            self.next_label.place_configure(relx=0.0)
            self.current_label.destroy()
            
            # Swap active labels
            self.current_label = self.next_label
            self.current_idx = self.next_idx
            
            # Sync indicator dots
            self.update_indicators()
            
            # Schedule next slide transition
            self.slideshow_after_id = self.after(3000, self.next_slide)

    def destroy(self):
        """Cancel active transitions to prevent reference exceptions after window closes."""
        if self.slideshow_after_id:
            self.after_cancel(self.slideshow_after_id)
        super().destroy()

class IPLDashboard(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("IPL Analytics Pro")
        self.geometry("1400x820")
        
        # Maximize the window automatically on Windows
        try:
            self.state("zoomed")
        except Exception:
            pass
            
        # Initialize database instance
        self.db = IPLDatabase()
        
        # Setup sidebar collapsible toggle state
        self.sidebar_width = 240
        self.collapsed_width = 0  # Sidebar collapses fully off-screen
        self.sidebar_expanded = False  # Starts collapsed on startup
        self.sidebar_x = -(self.sidebar_width - self.collapsed_width) # -240
        self.animation_in_progress = False
        self.sidebar_after_id = None

        self.current_page_id = None
        self.pages = {}
        
        # Spawn the background animator canvas at the bottom z-index
        self.bg_animator = AnimatedBackground(self)
        self.bg_animator.place(relwidth=1, relheight=1)
        
        # 1. Sidebar Navigation (width specified explicitly, starts offset)
        self.sidebar = Sidebar(self, on_page_select=self.switch_page, width=self.sidebar_width)
        self.sidebar.place(x=self.sidebar_x, y=0, relheight=1)

        # Slide Toggle Button (Placed directly on root, floats dynamically in sync with sidebar)
        self.toggle_btn = ctk.CTkButton(
            self,
            text=">", # Starts as '>' since it is collapsed
            width=36,
            height=36,
            fg_color="#122543",
            hover_color="#00F0FF",
            text_color="#FFFFFF",
            font=("Outfit", 15, "bold"),
            corner_radius=18,
            command=self.toggle_sidebar
        )
        self.toggle_btn.place(x=self.sidebar_x + self.sidebar_width + 15, rely=0.5, anchor="center")
        
        # 2. Main Container for Header + Sub-Pages (starts aligned with collapsed width)
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        tk.Frame.place(
            self.main_container,
            x=self.collapsed_width,
            y=10,
            relheight=1,
            height=-20,
            relwidth=1.0,
            width=-self.collapsed_width - 150
        )
        
        # 3. Header Bar
        self.header = Header(
            self.main_container, 
            seasons=self.db.get_season_list(), 
            on_season_change=self.on_season_change
        )
        self.header.pack(fill="x", pady=(0, 10))
        
        # 4. Page Display Frame Container
        self.page_container = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.page_container.pack(fill="both", expand=True)
        
        # 5. Instantiate all sub-pages
        self.pages["home"] = HomeDashboardPage(self.page_container, self.db)
        self.pages["batting"] = BattingAnalyticsPage(self.page_container, self.db)
        self.pages["bowling"] = BowlingAnalyticsPage(self.page_container, self.db)
        self.pages["fielding"] = FieldingAnalyticsPage(self.page_container, self.db)
        self.pages["teams"] = TeamManagementPage(self.page_container, self.db, show_player_profile_callback=self.show_player_profile)
        self.pages["profile"] = PlayerProfilePage(self.page_container, self.db)
        self.pages["compare"] = PlayerComparisonPage(self.page_container, self.db)
        self.pages["season"] = SeasonAnalyticsPage(self.page_container, self.db)
        self.pages["venues"] = VenueAnalyticsPage(self.page_container, self.db)
        self.pages["reports"] = ReportsPage(self.page_container, self.db)
        self.pages["settings"] = SettingsPage(self.page_container, self.db, app_instance=self)

        # 6. Welcome Landing Page (Image Carousel)
        self.image_filenames = ["1.png", "2.png", "3.png", "4.png", "5.png", "6.png"]
        self.carousel_images = []
        self.load_carousel_images()
        if self.carousel_images:
            self.pages["welcome"] = AnimatedCarousel(
                self.page_container,
                self.carousel_images,
                on_explore_click=self.open_sidebar
            )
        else:
            self.pages["welcome"] = ctk.CTkLabel(
                self.page_container, 
                text="⚠️ Add images in images/ directory to start carousel.", 
                text_color="#FF3333"
            )

        # Force welcome landing page on startup
        self.switch_page("welcome")

    def load_carousel_images(self):
        """Loads required slideshow images from local images folder with extension fallback mapping."""
        for fname in self.image_filenames:
            path = find_image_path(fname)
            if path is not None:
                try:
                    pil_img = Image.open(path)
                    self.carousel_images.append(pil_img)
                except Exception as e:
                    print(f"Error reading image file {path}: {e}")
            else:
                print(f"Image resource missing: {fname}")

    def update_layout(self, x):
        """Shifts sidebar frame and adjusts main container geometry automatically."""
        self.sidebar_x = x
        self.sidebar.place_configure(x=x)
        
        # Re-place main container relative to new sidebar boundary
        right_boundary = max(0, x + self.sidebar_width)
        tk.Frame.place_configure(
            self.main_container,
            x=right_boundary,
            width=-right_boundary - 150
        )
        
        # Re-place the floating arrow toggle button right next to the sidebar edge
        self.toggle_btn.place_configure(x=x + self.sidebar_width + 15)

    def toggle_sidebar(self):
        """Triggers collapsible animation flow safely."""
        if self.animation_in_progress:
            return
        
        self.animation_in_progress = True
        
        if self.sidebar_expanded:
            self.target_x = -(self.sidebar_width - self.collapsed_width)
            self.animate_collapse()
        else:
            self.target_x = 0
            self.animate_expand()

    def open_sidebar(self):
        """Forces the sidebar to slide open (expand)."""
        if self.animation_in_progress:
            return
        if not self.sidebar_expanded:
            self.animation_in_progress = True
            self.target_x = 0
            self.animate_expand()

    def animate_collapse(self):
        """Collapsing side slide transition."""
        current_x = self.sidebar_x
        if current_x > self.target_x:
            new_x = max(current_x - 16, self.target_x)
            self.update_layout(new_x)
            self.sidebar_after_id = self.after(10, self.animate_collapse)
        else:
            self.sidebar_expanded = False
            self.animation_in_progress = False
            self.toggle_btn.configure(text=">")

    def animate_expand(self):
        """Expanding side slide transition."""
        current_x = self.sidebar_x
        if current_x < self.target_x:
            new_x = min(current_x + 16, self.target_x)
            self.update_layout(new_x)
            self.sidebar_after_id = self.after(10, self.animate_expand)
        else:
            self.sidebar_expanded = True
            self.animation_in_progress = False
            self.toggle_btn.configure(text="<")

    def switch_page(self, page_id):
        """Swaps the visible content page and triggers updates."""
        if page_id == self.current_page_id:
            return
            
        # Hide current page
        if self.current_page_id in self.pages:
            self.pages[self.current_page_id].pack_forget()
            
        # Show new page
        self.current_page_id = page_id
        active_page = self.pages[page_id]
        active_page.pack(fill="both", expand=True)
        
        # Update Header Title text
        title_map = {
            "welcome": "🏆 IPL Analytics Pro",
            "home": "🏠 Home Dashboard",
            "batting": "🏏 Batting Analytics",
            "bowling": "🎯 Bowling Analytics",
            "fielding": "🧤 Fielding Analytics",
            "teams": "👥 Team Management",
            "profile": "👤 Player Profile",
            "compare": "⭐ Player Comparison",
            "season": "📊 Season Analytics",
            "venues": "🏟 Venue Analytics",
            "reports": "📑 Reports",
            "settings": "⚙ Settings"
        }
        self.header.update_title(title_map.get(page_id, "IPL Analytics Pro"))
        
        # Trigger page data refresh for selected season
        if hasattr(active_page, "refresh"):
            active_page.refresh(self.header.season_var.get())

    def on_season_change(self, selected_season):
        """Callback from Header combobox. Refreshes the currently visible page."""
        active_page = self.pages.get(self.current_page_id)
        if active_page and hasattr(active_page, "refresh"):
            active_page.refresh(selected_season)

    def show_player_profile(self, player_name):
        """Action hook to transition to a player's profile from other pages (e.g. roster clicks)."""
        self.sidebar.select_page("profile")
        self.pages["profile"].load_player_profile(player_name)

    def show_splash_rebuild(self):
        """Closes the dashboard and triggers database re-import through main.py launcher."""
        self.destroy()
        
        # Spawn main.py with rebuild command line arguments
        python_executable = sys.executable
        os.spawnl(os.P_NOWAIT, python_executable, python_executable, "main.py", "--rebuild")

    def destroy(self):
        """Clean up welcome page carousel to cancel pending after loops."""
        if hasattr(self, "sidebar_after_id") and self.sidebar_after_id:
            try:
                self.after_cancel(self.sidebar_after_id)
            except Exception:
                pass
        if hasattr(self, "bg_animator") and self.bg_animator:
            try:
                self.bg_animator.destroy()
            except Exception:
                pass
        if hasattr(self, "pages") and "welcome" in self.pages:
            welcome_page = self.pages["welcome"]
            if hasattr(welcome_page, "destroy"):
                try:
                    welcome_page.destroy()
                except Exception:
                    pass
        super().destroy()

    def run(self):
        self.mainloop()