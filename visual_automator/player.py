import time
import os
import pyautogui
from pynput import mouse, keyboard
from utils import AssetManager

class ActionPlayer:
    def __init__(self):
        self.mouse_controller = mouse.Controller()
        self.key_controller = keyboard.Controller()
        self.asset_manager = AssetManager()
        self.playing = False

    def play(self, events, speed_factor=1.0):
        self.playing = True
        start_playback_time = time.time()
        
        # Sort events by time to ensure correct order
        events.sort(key=lambda x: x['time'])

        for event in events:
            if not self.playing:
                break

            # Timing logic
            target_time = event['time'] / speed_factor
            current_elapsed = time.time() - start_playback_time
            wait_time = target_time - current_elapsed
            
            if wait_time > 0:
                time.sleep(wait_time)

            self._execute_event(event)

        self.playing = False
        print("[Player] Playback finished.")

    def _execute_event(self, event):
        try:
            if event['type'] == 'mouse_click':
                self._handle_click(event)
            
            elif event['type'] == 'mouse_scroll':
                self.mouse_controller.scroll(event['dx'], event['dy'])
            
            elif event['type'] in ['key_press', 'key_release']:
                self._handle_key(event)
                
        except Exception as e:
            print(f"[Player] Error executing event: {e}")

    def _handle_click(self, event):
        target_x, target_y = event['x'], event['y']
        
        # --- COMPUTER VISION LOGIC ---
        # If this is a 'press' event and we have a saved image, look for it.
        if event['pressed'] and event.get('image'):
            image_path = self.asset_manager.get_asset_path(event['image'])
            
            if os.path.exists(image_path):
                try:
                    # confidence=0.8 allows for slight rendering differences
                    # grayscale=True is faster
                    location = pyautogui.locateCenterOnScreen(image_path, confidence=0.8, grayscale=True)
                    
                    if location:
                        print(f"[CV] Found match for {event['image']} at {location}")
                        target_x, target_y = location
                    else:
                        print(f"[CV] No match found for {event['image']}. Using original coordinates.")
                except Exception as cv_err:
                    print(f"[CV] Error during search: {cv_err}")
            else:
                print(f"[CV] Image file missing: {event['image']}")

        # Move and Click
        self.mouse_controller.position = (target_x, target_y)
        btn = getattr(mouse.Button, event['button'].split('.')[-1], mouse.Button.left)
        
        if event['pressed']:
            self.mouse_controller.press(btn)
        else:
            self.mouse_controller.release(btn)

    def _handle_key(self, event):
        key_str = event['key']
        if key_str.startswith('Key.'):
            key_obj = getattr(keyboard.Key, key_str.split('.')[-1], None)
        else:
            key_obj = key_str
        
        if key_obj:
            if event['type'] == 'key_press':
                self.key_controller.press(key_obj)
            else:
                self.key_controller.release(key_obj)
