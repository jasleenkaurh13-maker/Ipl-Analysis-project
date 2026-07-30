import patch_tkinter
import os
import sys
import threading
import datetime
import tkinter as tk
import customtkinter as ctk
from PIL import Image
import audio_manager

from database import IPLDatabase
from dashboard import IPLDashboard

# Centering function for Tkinter windows
def center_window(window, width, height):
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    window.geometry(f"{width}x{height}+{x}+{y}")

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
    def __init__(self, parent, images, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.images = images
        self.current_idx = 0
        self.slideshow_after_id = None
        self.image_objects = []  # Persistent list to prevent garbage collection of CTkImages

        # Display label for images
        self.image_label = ctk.CTkLabel(self, text="")
        self.image_label.pack(fill="both", expand=True, padx=20, pady=10)

        # Bind resize event to scale images dynamically
        self.image_label.bind("<Configure>", self.on_resize)

        # Indicator dots container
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
            height = 420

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
            if len(self.image_objects) > 10:
                self.image_objects.pop(0)

            self.image_label.configure(image=ctk_img, text="")
            self.image_label.image = ctk_img  # Reference to avoid garbage collection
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

    def destroy(self):
        """Cancel active transitions to prevent reference exceptions after window closes."""
        if self.slideshow_after_id:
            self.after_cancel(self.slideshow_after_id)
        super().destroy()


class SplashApp(ctk.CTk):
    def __init__(self, rebuild=False, already_initialized=False):
        super().__init__()
        
        # Start playing background music automatically
        audio_manager.start_background_music()
        
        self.rebuild = rebuild
        self.already_initialized = already_initialized
        self.loading_after_id = None
        
        self.title("IPL Analytics Pro - Initialization")
        self.overrideredirect(True)  # Borderless window for clean intro look
        center_window(self, 850, 620)
        self.configure(fg_color="#0A1931")  # Dark blue background
        
        # Outer Border Frame
        self.border_frame = ctk.CTkFrame(
            self,
            fg_color="#0A1931",
            border_color="#00F0FF",  # Cyan glowing border
            border_width=2,
            corner_radius=12
        )
        self.border_frame.pack(fill="both", expand=True, padx=2, pady=2)
        
        # Header Brand Label
        self.brand_lbl = ctk.CTkLabel(
            self.border_frame,
            text="🏏 IPL ANALYTICS PRO",
            font=("Outfit", 20, "bold"),
            text_color="#00F0FF"
        )
        self.brand_lbl.pack(pady=(20, 2))
        
        # Subtitle
        self.subtitle_lbl = ctk.CTkLabel(
            self.border_frame,
            text="SPORTS DATABASE ENGINE & SYSTEM STATUS",
            font=("Inter", 10, "bold"),
            text_color="#8A99AD"
        )
        self.subtitle_lbl.pack(pady=2)
        
        # Load Carousel Images
        self.image_filenames = ["1.png", "2.png", "3.png", "4.png", "5.png", "6.png"]
        self.carousel_images = []
        self.load_images()

        if self.carousel_images:
            self.carousel = AnimatedCarousel(self.border_frame, self.carousel_images)
            self.carousel.pack(fill="both", expand=True, padx=20, pady=10)
        else:
            self.carousel_placeholder = ctk.CTkLabel(
                self.border_frame,
                text="⚠️ Loading media slides...",
                font=("Inter", 12),
                text_color="#8A99AD"
            )
            self.carousel_placeholder.pack(expand=True)
            
        # Current status label
        self.status_lbl = ctk.CTkLabel(
            self.border_frame,
            text="Checking system database status...",
            font=("Inter", 12),
            text_color="#FFFFFF"
        )
        self.status_lbl.pack(pady=(10, 2))
        
        # Progress Bar
        self.progress_bar = ctk.CTkProgressBar(
            self.border_frame,
            width=500,
            height=6,
            fg_color="#1E293B",
            progress_color="#00F0FF"
        )
        self.progress_bar.set(0.0)
        self.progress_bar.pack(pady=(2, 25))
        
        # Database instance
        self.db = IPLDatabase()
        
        # Start database ETL or run animation loop
        if self.already_initialized and not self.rebuild:
            self.progress_val = 0.0
            self.simulate_loading()
        else:
            self.etl_thread = threading.Thread(target=self.run_background_etl, daemon=True)
            self.etl_thread.start()

    def load_images(self):
        """Loads required slideshow images from local images folder with extension fallback mapping."""
        for fname in self.image_filenames:
            path = find_image_path(fname)
            if path is not None:
                try:
                    pil_img = Image.open(path)
                    self.carousel_images.append(pil_img)
                except Exception as e:
                    print(f"Error loading image '{fname}' from path '{path}': {e}")
            else:
                print(f"Image resource missing: {fname}")

    def simulate_loading(self):
        """Smoothly animates progress bar and status text when DB is already initialized."""
        if self.progress_val < 1.0:
            self.progress_val += 0.05
            self.progress_bar.set(self.progress_val)
            
            status_msgs = [
                "Loading database engine metrics...",
                "Retrieving matches history...",
                "Calculating batting aggregates...",
                "Preparing team standings charts...",
                "System initialisation complete!",
            ]
            msg_idx = min(int(self.progress_val * len(status_msgs)), len(status_msgs) - 1)
            self.status_lbl.configure(text=status_msgs[msg_idx])
            
            self.loading_after_id = self.after(150, self.simulate_loading)
        else:
            self.loading_after_id = self.after(100, self.launch_main_app)

    def run_background_etl(self):
        """Runs the CSV-to-SQLite ETL flow on a background thread so the GUI doesn't hang."""
        try:
            # Re-update GUI elements safely using after
            def gui_callback(text, progress):
                self.after(0, lambda: self.status_lbl.configure(text=text))
                self.after(0, lambda: self.progress_bar.set(progress))
                
            self.db.run_etl(status_callback=gui_callback)
            
            # Transition to main app once finished
            self.after(500, self.launch_main_app)
        except Exception as e:
            def show_err():
                import tkinter.messagebox as msg
                msg.showerror("Database Error", f"Fatal error initializing database:\n\n{e}")
                self.destroy()
                sys.exit(1)
            self.after(0, show_err)

    def destroy(self):
        """Clean up child widgets to cancel pending after loops."""
        if hasattr(self, "loading_after_id") and self.loading_after_id:
            try:
                self.after_cancel(self.loading_after_id)
            except Exception:
                pass
        if hasattr(self, "carousel") and self.carousel:
            try:
                self.carousel.destroy()
            except Exception:
                pass
        super().destroy()

    def launch_main_app(self):
        """Closes splash and loads the main dashboard window."""
        self.destroy()
        
        # Run main dashboard app in the main loop thread
        app = IPLDashboard()
        app.run()

def main():
    db = IPLDatabase()
    
    # Check if database needs rebuild or does not exist
    is_initialized = db.check_and_initialize()
    force_rebuild = "--rebuild" in sys.argv
    
    # Always show SplashApp opening screen first to display carousel
    splash = SplashApp(rebuild=force_rebuild, already_initialized=is_initialized)
    splash.mainloop()

if __name__ == "__main__":
    main()
