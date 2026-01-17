import os
import time
import pyautogui

# Configuration
CAPTURE_SIZE = 60  # Size of the square box to capture around the mouse (pixels)
ASSETS_DIR = "automation_assets"

class AssetManager:
    """Handles storage and retrieval of image templates."""
    def __init__(self):
        if not os.path.exists(ASSETS_DIR):
            os.makedirs(ASSETS_DIR)

    def save_template(self, x, y):
        """Captures a region around (x,y) and saves it as an image."""
        timestamp = int(time.time() * 1000)
        filename = f"click_template_{timestamp}.png"
        filepath = os.path.join(ASSETS_DIR, filename)
        
        # Calculate region: (left, top, width, height)
        left = int(x - (CAPTURE_SIZE // 2))
        top = int(y - (CAPTURE_SIZE // 2))
        
        try:
            # region argument expects (left, top, width, height)
            pyautogui.screenshot(filepath, region=(left, top, CAPTURE_SIZE, CAPTURE_SIZE))
            return filename
        except Exception as e:
            print(f"[AssetManager] Failed to save template: {e}")
            return None

    def get_asset_path(self, filename):
        return os.path.join(ASSETS_DIR, filename)
