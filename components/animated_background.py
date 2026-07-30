import os
import math
import random
import tkinter as tk
from PIL import Image, ImageTk
import pygame

# Initialize pygame headless audio and image systems safely
try:
    pygame.display.init()
except Exception:
    pass

# Safe import of audio_manager
try:
    import audio_manager
except ImportError:
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import audio_manager

class AnimatedBackground(tk.Canvas):
    def __init__(self, parent, trophy_path="images/ipl-trophy.png", bg_path="images/background.jpg", **kwargs):
        super().__init__(parent, highlightthickness=0, **kwargs)
        self.trophy_path = trophy_path
        self.bg_path = bg_path
        
        self.width = 800
        self.height = 600
        
        # Load resources
        self.trophy_img = None
        self.bg_static_img = None
        self.load_assets()
        
        # Animation parameters
        self.spotlights = [
            {"base": (0.1, 1.0), "angle": 0.0, "speed": 0.015, "range": (-0.4, 0.4), "color": (0, 240, 255, 25), "len": 0.9},
            {"base": (0.9, 1.0), "angle": 3.1415, "speed": 0.01, "range": (-0.4, 0.4), "color": (255, 0, 127, 20), "len": 0.95},
            {"base": (0.5, 1.0), "angle": 1.57, "speed": 0.02, "range": (-0.6, 0.6), "color": (255, 215, 0, 15), "len": 0.8}
        ]
        
        self.crowd_flashes = [
            {"x": random.uniform(0.1, 0.9), "y": random.uniform(0.7, 0.95), "alpha": random.randint(50, 200), "dir": random.choice([-5, 5])}
            for _ in range(40)
        ]
        
        self.time_tick = 0
        self.animate = True
        self.tick_after_id = None
        
        # Tkinter PhotoImage reference to avoid garbage collection
        self.photo_img = None
        
        # Initialize background music
        audio_manager.start_background_music()
        self.is_muted = False
        self.volume = 0.5
        
        # Try to sync volume state with pygame mixer
        try:
            if pygame.mixer.get_init():
                self.volume = pygame.mixer.music.get_volume()
                if self.volume == 0.0:
                    self.is_muted = True
                    self.volume = 0.5
        except Exception:
            pass
            
        # Bind resize event
        self.bind("<Configure>", self.on_resize)
        
        # Bind click and hover events for audio controls
        self.bind("<Button-1>", self.on_canvas_click)
        self.bind("<Motion>", self.on_mouse_move)
        
        # Start loop
        self.tick()

    def load_assets(self):
        # Load trophy
        if os.path.exists(self.trophy_path):
            try:
                self.trophy_img = pygame.image.load(self.trophy_path).convert_alpha()
            except Exception:
                pass
        
        # Load static bg
        if os.path.exists(self.bg_path):
            try:
                self.bg_static_img = pygame.image.load(self.bg_path).convert()
            except Exception:
                pass

    def on_resize(self, event):
        self.width = event.width
        self.height = event.height
        # Redraw immediately if animation is paused
        if not self.animate:
            self.draw_frame()

    def set_animation_state(self, animate):
        self.animate = bool(animate)
        if self.animate:
            self.tick()
        else:
            self.draw_frame()

    def draw_frame(self):
        w, h = max(100, self.width), max(100, self.height)
        
        # Create Pygame surface
        surface = pygame.Surface((w, h))
        
        # 1. Base Gradient Background (Dark Blue to Darker Navy/Black)
        if self.bg_static_img:
            # Scale static image to fit canvas
            scaled_bg = pygame.transform.scale(self.bg_static_img, (w, h))
            surface.blit(scaled_bg, (0, 0))
            
            # Apply a dark overlay to ensure text readability
            overlay = pygame.Surface((w, h), pygame.SRCALPHA)
            overlay.fill((10, 25, 49, 170))  # Semi-transparent dark blue
            surface.blit(overlay, (0, 0))
        else:
            surface.fill((10, 25, 49))  # Fallback solid dark blue
            
        # 2. Draw IPL Trophy Watermark
        if self.trophy_img:
            # Scale trophy (keep aspect ratio or set max height of 40% window height)
            t_h = int(h * 0.4)
            aspect = self.trophy_img.get_width() / self.trophy_img.get_height()
            t_w = int(t_h * aspect)
            
            scaled_trophy = pygame.transform.scale(self.trophy_img, (t_w, t_h))
            
            # Apply alpha watermark effect by using a copy with transparency
            watermark = pygame.Surface((t_w, t_h), pygame.SRCALPHA)
            watermark.blit(scaled_trophy, (0, 0))
            watermark.set_alpha(35)  # Make it a faint watermark
            
            # Center watermark
            tx = (w - t_w) // 2
            ty = (h - t_h) // 2
            surface.blit(watermark, (tx, ty))

        # Create overlay surface for alpha graphics (spotlights & flashes)
        overlay_layer = pygame.Surface((w, h), pygame.SRCALPHA)

        # 3. Crowd flashes (twinkling star pixels) at bottom
        for flash in self.crowd_flashes:
            # Update flash alpha
            if self.animate:
                flash["alpha"] += flash["dir"]
                if flash["alpha"] >= 230:
                    flash["dir"] = -random.randint(5, 15)
                elif flash["alpha"] <= 30:
                    flash["dir"] = random.randint(5, 15)
                    # Randomize position when it fades out
                    flash["x"] = random.uniform(0.1, 0.9)
                    flash["y"] = random.uniform(0.7, 0.95)
            
            fx = int(flash["x"] * w)
            fy = int(flash["y"] * h)
            alpha = max(0, min(255, flash["alpha"]))
            
            # Draw flash star
            pygame.draw.circle(overlay_layer, (255, 255, 255, alpha), (fx, fy), 2)
            pygame.draw.circle(overlay_layer, (255, 255, 255, int(alpha/3)), (fx, fy), 5)

        # 4. Moving Spotlights
        for spot in self.spotlights:
            # Update angle
            if self.animate:
                spot["angle"] += spot["speed"]
            
            # Calculate beam lines using angle
            bx = int(spot["base"][0] * w)
            by = int(spot["base"][1] * h)
            
            # Compute current sweeping angle
            sweep_angle = spot["angle"]
            angle_rad = (math.pi / 2) + math.sin(sweep_angle) * (spot["range"][1] - spot["range"][0]) / 2
            
            beam_length = spot["len"] * h
            tx = bx + int(beam_length * math.cos(angle_rad))
            ty = by - int(beam_length * math.sin(angle_rad))
            
            # Draw cone shape
            spread = 60  # Width of spotlight head
            p1_x = tx + int(spread * math.cos(angle_rad + math.pi/2))
            p1_y = ty - int(spread * math.sin(angle_rad + math.pi/2))
            p2_x = tx + int(spread * math.cos(angle_rad - math.pi/2))
            p2_y = ty - int(spread * math.sin(angle_rad - math.pi/2))
            
            # Polygon vertices
            points = [(bx, by), (p1_x, p1_y), (p2_x, p2_y)]
            pygame.draw.polygon(overlay_layer, spot["color"], points)
            
            # Draw glowing source at base
            pygame.draw.circle(overlay_layer, (255, 255, 255, 100), (bx, by), 15)

        # 5. Floodlights (stadium towers at top corners)
        # Left Tower
        pygame.draw.circle(overlay_layer, (255, 255, 255, 60), (40, 60), 30)
        pygame.draw.line(overlay_layer, (255, 255, 255, 80), (40, 60), (40, 10), 3)
        # Right Tower
        pygame.draw.circle(overlay_layer, (255, 255, 255, 60), (w - 40, 60), 30)
        pygame.draw.line(overlay_layer, (255, 255, 255, 80), (w - 40, 60), (w - 40, 10), 3)

        # Draw Audio Controls in Top-Right
        mute_cx, mute_cy = w - 110, 35
        vdown_cx, vdown_cy = w - 70, 35
        vup_cx, vup_cy = w - 30, 35
        btn_radius = 16
        
        mute_color = (255, 0, 127) if self.is_muted else (0, 240, 255)
        vol_color = (0, 240, 255)
        
        # 1. Mute / Unmute Button
        pygame.draw.circle(overlay_layer, (10, 25, 49, 200), (mute_cx, mute_cy), btn_radius)
        pygame.draw.circle(overlay_layer, mute_color, (mute_cx, mute_cy), btn_radius, 2)
        pygame.draw.rect(overlay_layer, mute_color, (mute_cx - 7, mute_cy - 4, 5, 8))
        pygame.draw.polygon(overlay_layer, mute_color, [
            (mute_cx - 2, mute_cy - 4),
            (mute_cx + 3, mute_cy - 8),
            (mute_cx + 3, mute_cy + 8),
            (mute_cx - 2, mute_cy + 4)
        ])
        if self.is_muted:
            pygame.draw.line(overlay_layer, mute_color, (mute_cx + 5, mute_cy - 4), (mute_cx + 11, mute_cy + 4), 2)
            pygame.draw.line(overlay_layer, mute_color, (mute_cx + 11, mute_cy - 4), (mute_cx + 5, mute_cy + 4), 2)
        else:
            pygame.draw.arc(overlay_layer, mute_color, (mute_cx + 1, mute_cy - 5, 6, 10), -1.5, 1.5, 2)
            pygame.draw.arc(overlay_layer, mute_color, (mute_cx - 2, mute_cy - 8, 12, 16), -1.5, 1.5, 2)
            
        # 2. Volume Down (-) Button
        pygame.draw.circle(overlay_layer, (10, 25, 49, 200), (vdown_cx, vdown_cy), btn_radius)
        pygame.draw.circle(overlay_layer, vol_color, (vdown_cx, vdown_cy), btn_radius, 2)
        pygame.draw.line(overlay_layer, vol_color, (vdown_cx - 6, vdown_cy), (vdown_cx + 6, vdown_cy), 2)
        
        # 3. Volume Up (+) Button
        pygame.draw.circle(overlay_layer, (10, 25, 49, 200), (vup_cx, vup_cy), btn_radius)
        pygame.draw.circle(overlay_layer, vol_color, (vup_cx, vup_cy), btn_radius, 2)
        pygame.draw.line(overlay_layer, vol_color, (vup_cx - 6, vup_cy), (vup_cx + 6, vup_cy), 2)
        pygame.draw.line(overlay_layer, vol_color, (vup_cx, vup_cy - 6), (vup_cx, vup_cy + 6), 2)
        
        # Draw volume indicator bar below the buttons
        bar_x = w - 126
        bar_y = 58
        bar_w = 112
        bar_h = 4
        pygame.draw.rect(overlay_layer, (30, 41, 59), (bar_x, bar_y, bar_w, bar_h))
        active_w = int(bar_w * (0.0 if self.is_muted else self.volume))
        if active_w > 0:
            pygame.draw.rect(overlay_layer, (0, 240, 255), (bar_x, bar_y, active_w, bar_h))

        # Blit overlay layer onto base surface
        surface.blit(overlay_layer, (0, 0))

        # Convert Pygame surface to PIL Image
        raw_data = pygame.image.tobytes(surface, 'RGBA')
        pil_img = Image.frombytes('RGBA', (w, h), raw_data)
        
        # Display on Canvas
        self.photo_img = ImageTk.PhotoImage(pil_img)
        self.delete("all")
        self.create_image(0, 0, image=self.photo_img, anchor="nw")

    def on_canvas_click(self, event):
        x, y = event.x, event.y
        w = self.width
        
        def dist_sq(x1, y1, x2, y2):
            return (x1 - x2)**2 + (y1 - y2)**2
            
        r_sq = 16**2
        
        if dist_sq(x, y, w - 110, 35) <= r_sq:
            self.toggle_mute()
        elif dist_sq(x, y, w - 70, 35) <= r_sq:
            self.volume_down()
        elif dist_sq(x, y, w - 30, 35) <= r_sq:
            self.volume_up()

    def on_mouse_move(self, event):
        x, y = event.x, event.y
        w = self.width
        
        def dist_sq(x1, y1, x2, y2):
            return (x1 - x2)**2 + (y1 - y2)**2
            
        r_sq = 16**2
        
        is_over_button = (
            dist_sq(x, y, w - 110, 35) <= r_sq or
            dist_sq(x, y, w - 70, 35) <= r_sq or
            dist_sq(x, y, w - 30, 35) <= r_sq
        )
        
        if is_over_button:
            self.configure(cursor="hand2")
        else:
            self.configure(cursor="")

    def toggle_mute(self):
        self.is_muted = not self.is_muted
        try:
            if pygame.mixer.get_init():
                if self.is_muted:
                    pygame.mixer.music.pause()
                else:
                    pygame.mixer.music.unpause()
                    pygame.mixer.music.set_volume(self.volume)
        except Exception as e:
            print(f"Error toggling mute: {e}")
        self.draw_frame()

    def volume_up(self):
        if self.is_muted:
            self.toggle_mute()
        self.volume = min(1.0, self.volume + 0.1)
        try:
            if pygame.mixer.get_init():
                pygame.mixer.music.set_volume(self.volume)
        except Exception as e:
            print(f"Error setting volume: {e}")
        self.draw_frame()

    def volume_down(self):
        if self.is_muted:
            self.toggle_mute()
        self.volume = max(0.0, self.volume - 0.1)
        try:
            if pygame.mixer.get_init():
                pygame.mixer.music.set_volume(self.volume)
        except Exception as e:
            print(f"Error setting volume: {e}")
        self.draw_frame()

    def tick(self):
        if not self.animate:
            return
            
        self.draw_frame()
        self.time_tick += 1
        self.tick_after_id = self.after(33, self.tick) # ~30 FPS

    def destroy(self):
        self.animate = False
        if hasattr(self, "tick_after_id") and self.tick_after_id:
            try:
                self.after_cancel(self.tick_after_id)
            except Exception:
                pass
        # Stop background music when window is closed
        audio_manager.stop_background_music()
        super().destroy()
