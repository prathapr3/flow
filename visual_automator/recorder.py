import time
from pynput import mouse, keyboard
from utils import AssetManager

class ActionRecorder:
    def __init__(self):
        self.events = []
        self.start_time = None
        self.running = False
        self.mouse_listener = None
        self.key_listener = None
        self.asset_manager = AssetManager()

    def start(self):
        self.events = []
        self.start_time = time.time()
        self.running = True
        
        # Setup listeners
        self.mouse_listener = mouse.Listener(
            on_click=self._on_click,
            on_scroll=self._on_scroll)
        
        self.key_listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release)

        self.mouse_listener.start()
        self.key_listener.start()
        print("[Recorder] Started...")

    def stop(self):
        self.running = False
        if self.mouse_listener:
            self.mouse_listener.stop()
        if self.key_listener:
            self.key_listener.stop()
        print(f"[Recorder] Stopped. Captured {len(self.events)} events.")
        return self.events

    def _get_elapsed(self):
        return time.time() - self.start_time

    def _on_click(self, x, y, button, pressed):
        if not self.running: return

        image_file = None
        # Only capture image on press, not release
        if pressed:
            image_file = self.asset_manager.save_template(x, y)
            
        self.events.append({
            "type": "mouse_click",
            "time": self._get_elapsed(),
            "x": x, "y": y,
            "button": str(button),
            "pressed": pressed,
            "image": image_file
        })

    def _on_scroll(self, x, y, dx, dy):
        if self.running:
            self.events.append({
                "type": "mouse_scroll",
                "time": self._get_elapsed(),
                "x": x, "y": y,
                "dx": dx, "dy": dy
            })

    def _on_press(self, key):
        if self.running:
            try: k = key.char
            except AttributeError: k = str(key)
            self.events.append({"type": "key_press", "time": self._get_elapsed(), "key": k})

    def _on_release(self, key):
        if self.running:
            if key == keyboard.Key.esc:
                self.stop()
                return False
            try: k = key.char
            except AttributeError: k = str(key)
            self.events.append({"type": "key_release", "time": self._get_elapsed(), "key": k})
