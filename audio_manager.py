import os
import pygame

# Initialize pygame mixer safely
try:
    if not pygame.mixer.get_init():
        pygame.mixer.init()
except Exception as e:
    print(f"Failed to initialize pygame mixer: {e}")

def start_background_music():
    try:
        if pygame.mixer.get_init():
            if not pygame.mixer.music.get_busy():
                # Search for music file
                search_paths = [
                    "music/ipl_music.mp3",
                    "music/ipl_theme.mp3",
                    "Ipl-Analysis-project/music/ipl_music.mp3",
                    "Ipl-Analysis-project/music/ipl_theme.mp3"
                ]
                script_dir = os.path.dirname(os.path.abspath(__file__))
                music_path = None
                
                # Check direct path and parent path
                for p in search_paths:
                    full_path = os.path.join(script_dir, p)
                    if os.path.exists(full_path):
                        music_path = full_path
                        break
                    parent_path = os.path.join(os.path.dirname(script_dir), p)
                    if os.path.exists(parent_path):
                        music_path = parent_path
                        break
                    if os.path.exists(p):
                        music_path = os.path.abspath(p)
                        break
                
                if music_path:
                    pygame.mixer.music.load(music_path)
                    pygame.mixer.music.set_volume(0.5)  # Default volume
                    pygame.mixer.music.play(-1)
                    print(f"Playing background music from: {music_path}")
                else:
                    print("Background music file not found.")
    except Exception as e:
        print(f"Error starting background music: {e}")

def stop_background_music():
    try:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
    except Exception as e:
        print(f"Error stopping background music: {e}")
