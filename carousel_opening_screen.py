import patch_tkinter
import os
import datetime
import tkinter as tk
from PIL import Image
import customtkinter as ctk

# Set styling themes
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def find_image_path(filename):
    """Searches for image file in multiple directories with fallback extensions."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Directories to search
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

        # Display label for images
        self.image_label = ctk.CTkLabel(self, text="")
        self.image_label.pack(fill="both", expand=True, padx=20, pady=20)

        # Bind resize event to scale images dynamically
        self.image_label.bind("<Configure>", self.on_resize)

        # Prev and Next buttons overlay
        self.prev_btn = ctk.CTkButton(
            self,
            text="◀",
            width=40,
            height=40,
            fg_color="#122543", 
            hover_color="#00F0FF",
            text_color="#FFFFFF",
            font=("Outfit", 14, "bold"),
            corner_radius=20,
            command=self.prev_slide
        )
        self.prev_btn.place(x=35, rely=0.5, anchor="w")

        self.next_btn = ctk.CTkButton(
            self,
            text="▶",
            width=40,
            height=40,
            fg_color="#122543",
            hover_color="#00F0FF",
            text_color="#FFFFFF",
            font=("Outfit", 14, "bold"),
            corner_radius=20,
            command=self.manual_next_slide
        )
        self.next_btn.place(relx=1.0, x=-35, rely=0.5, anchor="e")

        # Indicator dots container
        self.indicator_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.indicator_frame.place(relx=0.5, rely=0.92, anchor="center")

        self.indicators = []
        for i in range(len(self.images)):
            dot = ctk.CTkLabel(
                self.indicator_frame,
                text="●",
                font=("Inter", 16),
                text_color="#8A99AD" if i != 0 else "#00F0FF"
            )
            dot.pack(side="left", padx=6)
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
        self.update_image_display(event.width, event.height)

    def update_image_display(self, width=None, height=None):
        if not self.images:
            return

        if width is None:
            width = self.image_label.winfo_width()
        if height is None:
            height = self.image_label.winfo_height()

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
            
            # Keep only the last few images to avoid memory leaks while ensuring active image is referenced
            if len(self.image_objects) > 10:
                self.image_objects.pop(0)

            self.image_label.configure(image=ctk_img, text="")
            self.image_label.image = ctk_img  # Reference block to avoid garbage collection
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
        self.current_idx = (self.current_idx + 1) % len(self.images)
        self.update_image_display()
        self.slideshow_after_id = self.after(3000, self.next_slide)

    def prev_slide(self):
        """Manually transition to the previous slide and reset timer."""
        if self.slideshow_after_id:
            self.after_cancel(self.slideshow_after_id)
        
        self.current_idx = (self.current_idx - 1) % len(self.images)
        self.update_image_display()
        self.start_slideshow()

    def manual_next_slide(self):
        """Manually transition to the next slide and reset timer."""
        if self.slideshow_after_id:
            self.after_cancel(self.slideshow_after_id)
            
        self.current_idx = (self.current_idx + 1) % len(self.images)
        self.update_image_display()
        self.start_slideshow()

    def destroy(self):
        """Cancel active transitions to prevent reference exceptions after window closes."""
        if hasattr(self, "slideshow_after_id") and self.slideshow_after_id:
            try:
                self.after_cancel(self.slideshow_after_id)
            except Exception:
                pass
        super().destroy()


class OpeningScreenApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("IPL Analytics Pro")
        self.geometry("1200x750")
        
        # Centering the window
        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w - 1200) // 2
        y = (screen_h - 750) // 2
        self.geometry(f"1200x750+{x}+{y}")

        # Setup sidebar toggle state
        self.sidebar_width = 240
        self.collapsed_width = 50
        self.sidebar_expanded = False
        self.sidebar_x = -(self.sidebar_width - self.collapsed_width)
        self.animation_in_progress = False
        self.clock_after_id = None
        self.sidebar_after_id = None

        # Load Carousel Images
        self.image_filenames = ["1.png", "2.png", "3.png", "4.png", "5.png", "6.png"]
        self.fallback_filenames = {
            "1.png": "1.webp",
            "2.png": "2.jfif",
            "3.png": "3.jpg",
            "4.png": "4.webp",
            "5.png": "5jfif.jfif",
            "6.png": "6.jfif"
        }
        self.carousel_images = []
        self.load_images()

        # ==========================
        # SIDEBAR COMPONENT
        # ==========================
        self.sidebar_frame = ctk.CTkFrame(self, fg_color="#060F24", width=self.sidebar_width, corner_radius=0)
        self.sidebar_frame.place(x=self.sidebar_x, y=0, relheight=1)

        # Brand / Heading Label
        self.brand_lbl = ctk.CTkLabel(
            self.sidebar_frame,
            text="IPL ANALYTICS PRO",
            font=("Outfit", 15, "bold"),
            text_color="#00F0FF"
        )
        self.brand_lbl.place(x=15, y=28)

        # Slide Toggle Button (Floating on the right-most edge of the sidebar)
        self.toggle_btn = ctk.CTkButton(
            self.sidebar_frame,
            text=">",
            width=36,
            height=36,
            fg_color="#122543",
            hover_color="#00F0FF",
            text_color="#FFFFFF",
            font=("Outfit", 15, "bold"),
            corner_radius=18,
            command=self.toggle_sidebar
        )
        self.toggle_btn.place(x=197, rely=0.5, anchor="center")

        # Menu container
        self.menu_container = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent", width=220)
        tk.Frame.place(self.menu_container, x=0, y=80, relheight=1, height=-80)

        menu_items = [
            ("Home Dashboard", "🏠"),
            ("Batting Analytics", "🏏"),
            ("Bowling Analytics", "🎯"),
            ("Fielding Analytics", "🧤"),
            ("Team Management", "👥"),
            ("Season Analytics", "📊"),
            ("Venue Analytics", "🏟"),
            ("Player Comparison", "⭐"),
            ("Reports", "📑"),
            ("Settings", "⚙️")
        ]

        for idx, (label, icon) in enumerate(menu_items):
            btn = ctk.CTkButton(
                self.menu_container,
                text=f"{icon}  {label}",
                anchor="w",
                font=("Inter", 13),
                fg_color="transparent",
                text_color="#8A99AD",
                hover_color="#122543",
                corner_radius=6,
                height=40,
                command=lambda l=label: self.on_menu_select(l)
            )
            btn.pack(fill="x", padx=12, pady=4)

        # ==========================
        # MAIN LAYOUT FRAME
        # ==========================
        self.main_frame = ctk.CTkFrame(self, fg_color="#0E1E38", corner_radius=0)
        tk.Frame.place(self.main_frame, x=self.collapsed_width, y=0, relheight=1, relwidth=1.0, width=-self.collapsed_width)

        # Header section inside main layout
        self.header_frame = ctk.CTkFrame(self.main_frame, fg_color="#091326", height=70, corner_radius=0)
        self.header_frame.pack(fill="x", side="top")

        self.page_title_lbl = ctk.CTkLabel(
            self.header_frame,
            text="🏆 HOME DASHBOARD",
            font=("Outfit", 16, "bold"),
            text_color="#FFFFFF"
        )
        self.page_title_lbl.pack(side="left", padx=25, pady=20)

        self.clock_lbl = ctk.CTkLabel(
            self.header_frame,
            text="",
            font=("Consolas", 12),
            text_color="#8A99AD"
        )
        self.clock_lbl.pack(side="right", padx=25, pady=20)
        self.update_clock()

        # Image Carousel Component
        if self.carousel_images:
            self.carousel = AnimatedCarousel(self.main_frame, self.carousel_images, on_explore_click=self.open_sidebar)
            self.carousel.pack(fill="both", expand=True, padx=15, pady=15)
        else:
            self.error_lbl = ctk.CTkLabel(
                self.main_frame,
                text="⚠️ No carousel images found in images/ directory!\nPlease add 1-6 image files.",
                font=("Inter", 14),
                text_color="#FF3333"
            )
            self.error_lbl.pack(expand=True)

    def load_images(self):
        """Loads required slideshow images using PIL with multi-path lookup and detailed error logging."""
        self.carousel_images = []
        
        for fname in self.image_filenames:
            path = find_image_path(fname)
            if path is not None:
                try:
                    # Load with PIL
                    pil_img = Image.open(path)
                    self.carousel_images.append(pil_img)
                    print(f"Successfully loaded image: '{fname}' from '{path}'")
                except Exception as e:
                    print(f"Error loading image '{fname}' from path '{path}': {e}")
            else:
                # Print a clear error message as requested instead of failing silently
                print(f"Error: Required image resource for '{fname}' was not found in directory 'images/' or root folder with any valid extension (.png, .webp, .jfif, .jpg, .jpeg).")

    def update_clock(self):
        """Refreshes the live clock display."""
        now = datetime.datetime.now().strftime("%a, %b %d, %Y  %I:%M:%S %p")
        self.clock_lbl.configure(text=now)
        self.clock_after_id = self.after(1000, self.update_clock)

    def on_menu_select(self, label):
        """Updates page header to simulate menu routing."""
        self.page_title_lbl.configure(text=f"🏆 {label.upper()}")

    def update_layout(self, x):
        """Shifts sidebar frame and adjusts main frame geometry automatically."""
        self.sidebar_x = x
        self.sidebar_frame.place_configure(x=x)
        
        # Re-place main frame relative to new sidebar boundary
        right_boundary = x + self.sidebar_width
        tk.Frame.place_configure(self.main_frame, x=right_boundary, width=-right_boundary)

    def toggle_sidebar(self):
        """Triggers collapsible animation flow safely."""
        if self.animation_in_progress:
            return
        
        self.animation_in_progress = True
        
        if self.sidebar_expanded:
            # Shift sidebar off screen, leaving visible width = collapsed_width (50px)
            self.target_x = -(self.sidebar_width - self.collapsed_width)
            self.animate_collapse()
        else:
            # Slide full sidebar back into view
            self.target_x = 0
            self.animate_expand()

    def open_sidebar(self):
        """Forces the sidebar to slide open."""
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

    def destroy(self):
        """Clean up child widgets to cancel pending after loops."""
        if hasattr(self, "clock_after_id") and self.clock_after_id:
            try:
                self.after_cancel(self.clock_after_id)
            except Exception:
                pass
        if hasattr(self, "sidebar_after_id") and self.sidebar_after_id:
            try:
                self.after_cancel(self.sidebar_after_id)
            except Exception:
                pass
        if hasattr(self, "carousel") and self.carousel:
            try:
                self.carousel.destroy()
            except Exception:
                pass
        super().destroy()

if __name__ == "__main__":
    app = OpeningScreenApp()
    app.mainloop()
