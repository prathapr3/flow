import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import json
import time
from recorder import ActionRecorder
from player import ActionPlayer
from utils import ASSETS_DIR

class AutomationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Visual Automation Tool")
        self.root.geometry("450x350")

        self.recorder = ActionRecorder()
        self.player = ActionPlayer()
        self.current_trajectory = []

        # UI Layout
        tk.Label(root, text="Visual Desktop Automator", font=("Arial", 14, "bold")).pack(pady=10)
        tk.Label(root, text=f"Assets saved to: ./{ASSETS_DIR}/", font=("Arial", 8)).pack(pady=0)

        self.status_var = tk.StringVar()
        self.status_var.set("Status: Ready")
        tk.Label(root, textvariable=self.status_var, fg="blue").pack(pady=10)

        # Buttons
        self.btn_record = tk.Button(root, text="Start Recording (ESC to stop)", 
                                  command=self.toggle_record, bg="#ffcccc", height=2)
        self.btn_record.pack(pady=5, fill='x', padx=50)

        self.btn_save = tk.Button(root, text="Save Trajectory JSON", 
                                command=self.save_trajectory, state="disabled")
        self.btn_save.pack(pady=5, fill='x', padx=50)

        self.btn_load = tk.Button(root, text="Load Trajectory JSON", 
                                command=self.load_trajectory)
        self.btn_load.pack(pady=5, fill='x', padx=50)

        self.btn_play = tk.Button(root, text="Replay with Vision", 
                                command=self.start_replay, bg="#ccffcc", state="disabled", height=2)
        self.btn_play.pack(pady=5, fill='x', padx=50)

    def toggle_record(self):
        if not self.recorder.running:
            self.status_var.set("Recording... (Press ESC to stop)")
            self.btn_record.config(text="Stop Recording")
            self.btn_play.config(state="disabled")
            self.btn_save.config(state="disabled")
            
            # Run in thread to prevent GUI freeze
            threading.Thread(target=self.recorder.start, daemon=True).start()
            self.root.after(100, self.check_recording_status)
        else:
            self.stop_recording()

    def stop_recording(self):
        self.current_trajectory = self.recorder.stop()
        self.status_var.set(f"Recorded {len(self.current_trajectory)} events")
        self.btn_record.config(text="Start Recording")
        self.btn_save.config(state="normal")
        self.btn_play.config(state="normal")

    def check_recording_status(self):
        if not self.recorder.running:
            self.stop_recording()
        else:
            self.root.after(100, self.check_recording_status)

    def save_trajectory(self):
        filepath = filedialog.asksaveasfilename(defaultextension=".json", 
                                              filetypes=[("JSON Files", "*.json")])
        if filepath:
            with open(filepath, 'w') as f:
                json.dump(self.current_trajectory, f, indent=2)
            messagebox.showinfo("Success", "Trajectory saved!")

    def load_trajectory(self):
        filepath = filedialog.askopenfilename(filetypes=[("JSON Files", "*.json")])
        if filepath:
            with open(filepath, 'r') as f:
                self.current_trajectory = json.load(f)
            self.status_var.set(f"Loaded {len(self.current_trajectory)} events")
            self.btn_play.config(state="normal")

    def start_replay(self):
        if not self.current_trajectory: return
        self.status_var.set("Replaying...")
        threading.Thread(target=self._run_replay, daemon=True).start()

    def _run_replay(self):
        # Small delay to let user release mouse
        time.sleep(1)
        self.player.play(self.current_trajectory)
        # Update UI needs to happen on main thread usually, but setting StringVar is thread-safe in Tkinter
        self.status_var.set("Replay Complete")

if __name__ == "__main__":
    root = tk.Tk()
    app = AutomationApp(root)
    root.mainloop()
