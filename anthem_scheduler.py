"""
🇮🇩 Anthem Scheduler Pro - Kantor Imigrasi Karawang
A comprehensive, modern scheduler for official anthems.
"""

import os
import sys
import json
import time
import threading
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import winsound
from PIL import Image, ImageTk

# Try to import optional packages
try:
    import pygame
    pygame.mixer.init()
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False

try:
    import pystray
    from pystray import MenuItem as item
    PYSTRAY_AVAILABLE = True
except ImportError:
    PYSTRAY_AVAILABLE = False

# Configuration & Paths
if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).parent.absolute()
else:
    BASE_DIR = Path(__file__).parent.absolute()

AUDIO_DIR = BASE_DIR / "audio"
CONFIG_FILE = BASE_DIR / "config.json"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

# Colors - Modern Deep Theme
COLORS = {
    "bg_dark": "#0F172A",      # Slate 950
    "bg_card": "#1E293B",      # Slate 800
    "bg_hover": "#334155",     # Slate 700
    "accent": "#38BDF8",       # Sky 400
    "accent_hover": "#0EA5E9", # Sky 500
    "text_main": "#F8FAFC",    # Slate 50
    "text_dim": "#94A3B8",     # Slate 400
    "success": "#10B981",      # Emerald 500
    "danger": "#EF4444",       # Red 500
    "warning": "#F59E0B",      # Amber 500
    "highlight": "#A78BFA"     # Violet 400
}

class ModernButton(tk.Canvas):
    def __init__(self, parent, text, command, color=COLORS["accent"], hover_color=COLORS["accent_hover"], 
                 width=120, height=40, font=("Segoe UI", 10, "bold")):
        super().__init__(parent, width=width, height=height, highlightthickness=0, bg=parent["bg"])
        self.command = command
        self.color = color
        self.hover_color = hover_color
        self.text = text
        self.width = width
        self.height = height
        self.font = font
        
        self.draw(self.color)
        self.bind("<Enter>", lambda _: self.draw(self.hover_color))
        self.bind("<Leave>", lambda _: self.draw(self.color))
        self.bind("<Button-1>", lambda _: self.command())

    def draw(self, color):
        self.delete("all")
        r = 10
        w, h = self.width, self.height
        self.create_arc(0, 0, r*2, r*2, start=90, extent=90, fill=color, outline=color)
        self.create_arc(w-r*2, 0, w, r*2, start=0, extent=90, fill=color, outline=color)
        self.create_arc(0, h-r*2, r*2, h, start=180, extent=90, fill=color, outline=color)
        self.create_arc(w-r*2, h-r*2, w, h, start=270, extent=90, fill=color, outline=color)
        self.create_rectangle(r, 0, w-r, h, fill=color, outline=color)
        self.create_rectangle(0, r, w, h-r, fill=color, outline=color)
        self.create_text(w/2, h/2, text=self.text, fill="white", font=self.font)

class AnthemSchedulerApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Anthem Scheduler Pro")
        self.root.geometry("800x600")
        self.root.configure(bg=COLORS["bg_dark"])
        
        # Load Config
        self.load_config()
        
        # App Variables
        self.is_running = False
        self.scheduler_thread = None
        self.tray_icon = None
        self.current_playing = None
        
        # Build UI
        self.setup_styles()
        self.create_layout()
        
        # Initialize
        self.update_clock()
        self.check_files()
        
        # Startup behavior
        if self.settings.get("auto_start", False):
            self.start_scheduler()

    def load_config(self):
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE, 'r') as f:
                self.config_data = json.load(f)
        else:
            self.config_data = {
                "schedules": [
                    {"id": 1, "time": "10:00", "name": "Indonesia Raya", "file": "indonesia_raya.mp3", "enabled": True, "icon": "🇮🇩"},
                    {"id": 2, "time": "13:00", "name": "Mars Imigrasi", "file": "mars_imigrasi.mp3", "enabled": True, "icon": "🏛️"}
                ],
                "settings": {"auto_start": True, "minimize_to_tray": True, "volume": 1.0},
                "logs": []
            }
            self.save_config()
        
        self.schedules = self.config_data["schedules"]
        self.settings = self.config_data["settings"]
        self.logs = self.config_data.get("logs", [])

    def save_config(self):
        with open(CONFIG_FILE, 'w') as f:
            json.dump({
                "schedules": self.schedules,
                "settings": self.settings,
                "logs": self.logs[-50:] # Keep last 50 logs
            }, f, indent=4)

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('custom') if 'custom' in style.theme_names() else None
        style.configure("Treeview", 
                        background=COLORS["bg_card"], 
                        foreground=COLORS["text_main"],
                        fieldbackground=COLORS["bg_card"],
                        rowheight=35,
                        font=("Segoe UI", 10))
        style.map("Treeview", background=[('selected', COLORS["accent"])])

    def create_layout(self):
        # Sidebar
        self.sidebar = tk.Frame(self.root, bg="#111827", width=200)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        
        # Main Content Area
        self.content = tk.Frame(self.root, bg=COLORS["bg_dark"])
        self.content.pack(side="left", fill="both", expand=True)
        
        self.create_sidebar_content()
        self.show_dashboard()

    def create_sidebar_content(self):
        # Title
        tk.Label(self.sidebar, text="ANTHEM", font=("Segoe UI", 18, "bold"), 
                 bg="#111827", fg=COLORS["accent"]).pack(pady=(30, 0))
        tk.Label(self.sidebar, text="SCHEDULER PRO", font=("Segoe UI", 8), 
                 bg="#111827", fg=COLORS["text_dim"]).pack(pady=(0, 30))
        
        # Nav Buttons
        nav_items = [
            ("🏠 Dashboard", self.show_dashboard),
            ("📅 Schedule", self.show_schedule),
            ("📜 Logs", self.show_logs),
            ("⚙️ Settings", self.show_settings)
        ]
        
        for text, cmd in nav_items:
            btn = tk.Button(self.sidebar, text=text, font=("Segoe UI", 11), 
                            bg="#111827", fg=COLORS["text_main"], bd=0, 
                            activebackground=COLORS["bg_hover"], 
                            activeforeground="white", cursor="hand2", anchor="w",
                            padx=20, pady=10, command=cmd)
            btn.pack(fill="x")
            
        # Status at bottom
        self.status_panel = tk.Frame(self.sidebar, bg="#111827")
        self.status_panel.pack(side="bottom", fill="x", pady=20)
        
        self.status_dot = tk.Label(self.status_panel, text="●", font=("Segoe UI", 14), 
                                   bg="#111827", fg=COLORS["danger"])
        self.status_dot.pack(side="left", padx=(20, 5))
        
        self.status_text = tk.Label(self.status_panel, text="Stopped", font=("Segoe UI", 10), 
                                    bg="#111827", fg=COLORS["text_dim"])
        self.status_text.pack(side="left")

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def show_dashboard(self):
        self.clear_content()
        header = tk.Frame(self.content, bg=COLORS["bg_dark"])
        header.pack(fill="x", padx=40, pady=40)
        
        # Clock
        self.clock_lbl = tk.Label(header, text="00:00:00", font=("Segoe UI", 64, "bold"), 
                                  bg=COLORS["bg_dark"], fg=COLORS["text_main"])
        self.clock_lbl.pack(anchor="w")
        
        self.date_lbl = tk.Label(header, text="Thursday, 18 December 2025", font=("Segoe UI", 18), 
                                 bg=COLORS["bg_dark"], fg=COLORS["accent"])
        self.date_lbl.pack(anchor="w")
        
        # Control Buttons
        btn_frame = tk.Frame(self.content, bg=COLORS["bg_dark"])
        btn_frame.pack(fill="x", padx=40)
        
        self.toggle_btn = ModernButton(btn_frame, "START SCHEDULER", self.toggle_scheduler, 
                                      color=COLORS["success"], hover_color="#059669", width=180)
        self.toggle_btn.pack(side="left", padx=(0, 20))
        
        ModernButton(btn_frame, "⏹ STOP AUDIO", self.stop_all_audio, 
                    color="#475569", hover_color="#334155", width=140).pack(side="left")
        
        # Quick view of next anthem
        self.next_anthem_card = tk.Frame(self.content, bg=COLORS["bg_card"], bd=0)
        self.next_anthem_card.pack(fill="x", padx=40, pady=40, ipady=20)
        
        tk.Label(self.next_anthem_card, text="NEXT SCHEDULE", font=("Segoe UI", 10, "bold"), 
                 bg=COLORS["bg_card"], fg=COLORS["accent"]).pack(anchor="w", padx=30, pady=(20, 5))
        
        self.next_time_lbl = tk.Label(self.next_anthem_card, text="--:--", font=("Segoe UI", 36, "bold"), 
                                     bg=COLORS["bg_card"], fg="white")
        self.next_time_lbl.pack(anchor="w", padx=30)
        
        self.next_name_lbl = tk.Label(self.next_anthem_card, text="No active schedules", font=("Segoe UI", 14), 
                                     bg=COLORS["bg_card"], fg=COLORS["text_dim"])
        self.next_name_lbl.pack(anchor="w", padx=30)

    def show_schedule(self):
        self.clear_content()
        header = tk.Frame(self.content, bg=COLORS["bg_dark"])
        header.pack(fill="x", padx=40, pady=40)
        
        tk.Label(header, text="Schedule Management", font=("Segoe UI", 24, "bold"), 
                 bg=COLORS["bg_dark"], fg="white").pack(side="left")
        
        ModernButton(header, "+ Add New", self.add_schedule_dialog, width=120, height=35).pack(side="right")
        
        # Schedule List
        list_frame = tk.Frame(self.content, bg=COLORS["bg_dark"])
        list_frame.pack(fill="both", expand=True, padx=40)
        
        # Scrollable area for cards
        canvas = tk.Canvas(list_frame, bg=COLORS["bg_dark"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
        self.scroll_frame = tk.Frame(canvas, bg=COLORS["bg_dark"])
        
        self.scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw", width=680)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.refresh_schedule_list()

    def refresh_schedule_list(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
            
        for s in sorted(self.schedules, key=lambda x: x['time']):
            card = tk.Frame(self.scroll_frame, bg=COLORS["bg_card"], pady=15, padx=20)
            card.pack(fill="x", pady=5)
            
            # Left side: Time and Icon
            tk.Label(card, text=s['icon'], font=("Segoe UI Emoji", 24), bg=COLORS["bg_card"]).pack(side="left", padx=(0, 20))
            tk.Label(card, text=s['time'], font=("Segoe UI", 18, "bold"), bg=COLORS["bg_card"], fg=COLORS["accent"]).pack(side="left")
            
            # Middle: Name
            tk.Label(card, text=s['name'], font=("Segoe UI", 14), bg=COLORS["bg_card"], fg="white").pack(side="left", padx=30)
            
            # Right side: Actions
            actions = tk.Frame(card, bg=COLORS["bg_card"])
            actions.pack(side="right")
            
            # Check if file exists
            file_exists = self.find_audio_file(AUDIO_DIR / s['file']) is not None
            status_color = COLORS["success"] if file_exists else COLORS["warning"]
            file_icon = "✅" if file_exists else "⚠️"
            
            tk.Label(actions, text=file_icon, bg=COLORS["bg_card"], fg=status_color).pack(side="left", padx=10)
            
            tk.Button(actions, text="🔊 TEST", bg=COLORS["bg_hover"], fg="white", bd=0, padx=10, 
                      command=lambda file=s['file']: self.test_audio(file)).pack(side="left", padx=5)
            
            tk.Button(actions, text="🗑️", bg="#450a0a", fg="#f87171", bd=0, padx=10, 
                      command=lambda id=s['id']: self.delete_schedule(id)).pack(side="left", padx=5)

    def show_logs(self):
        self.clear_content()
        header = tk.Frame(self.content, bg=COLORS["bg_dark"])
        header.pack(fill="x", padx=40, pady=40)
        tk.Label(header, text="Playback History", font=("Segoe UI", 24, "bold"), 
                 bg=COLORS["bg_dark"], fg="white").pack(anchor="w")
        
        # Table
        tree_frame = tk.Frame(self.content, bg=COLORS["bg_dark"])
        tree_frame.pack(fill="both", expand=True, padx=40, pady=(0, 40))
        
        columns = ("timestamp", "event", "details")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        
        self.tree.heading("timestamp", text="Time")
        self.tree.heading("event", text="Event")
        self.tree.heading("details", text="Details")
        
        self.tree.column("timestamp", width=150)
        self.tree.column("event", width=150)
        self.tree.column("details", width=400)
        
        for log in reversed(self.logs):
            self.tree.insert("", "end", values=(log.get("time"), log.get("event"), log.get("details")))
            
        self.tree.pack(side="left", fill="both", expand=True)
        
        sb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        sb.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=sb.set)

    def show_settings(self):
        self.clear_content()
        header = tk.Frame(self.content, bg=COLORS["bg_dark"])
        header.pack(fill="x", padx=40, pady=40)
        tk.Label(header, text="Configuration", font=("Segoe UI", 24, "bold"), 
                 bg=COLORS["bg_dark"], fg="white").pack(anchor="w")
        
        settings_frame = tk.Frame(self.content, bg=COLORS["bg_dark"])
        settings_frame.pack(fill="both", expand=True, padx=40)
        
        # Auto Start
        self.auto_start_var = tk.BooleanVar(value=self.settings.get("auto_start", True))
        tk.Checkbutton(settings_frame, text="Auto-start scheduler on app launch", 
                       variable=self.auto_start_var, bg=COLORS["bg_dark"], fg="white", 
                       selectcolor=COLORS["bg_card"], activebackground=COLORS["bg_dark"],
                       activeforeground="white", command=self.save_settings).pack(anchor="w", pady=10)
        
        # Tray
        self.tray_var = tk.BooleanVar(value=self.settings.get("minimize_to_tray", True))
        tk.Checkbutton(settings_frame, text="Minimize to system tray on close", 
                       variable=self.tray_var, bg=COLORS["bg_dark"], fg="white", 
                       selectcolor=COLORS["bg_card"], activebackground=COLORS["bg_dark"],
                       activeforeground="white", command=self.save_settings).pack(anchor="w", pady=10)
        
        # Volume Slider
        tk.Label(settings_frame, text="Master Volume", bg=COLORS["bg_dark"], fg=COLORS["text_dim"]).pack(anchor="w", pady=(20, 5))
        self.volume_scale = ttk.Scale(settings_frame, from_=0, to=1, value=self.settings.get("volume", 1.0),
                                     command=lambda v: self.save_settings())
        self.volume_scale.pack(fill="x", pady=5)

    def save_settings(self):
        self.settings["auto_start"] = self.auto_start_var.get()
        self.settings["minimize_to_tray"] = self.tray_var.get()
        self.settings["volume"] = float(self.volume_scale.get())
        if PYGAME_AVAILABLE:
            pygame.mixer.music.set_volume(self.settings["volume"])
        self.save_config()

    def update_clock(self):
        now = datetime.now()
        if hasattr(self, 'clock_lbl'):
            self.clock_lbl.config(text=now.strftime("%H:%M:%S"))
            self.date_lbl.config(text=now.strftime("%A, %d %B %Y"))
        
        # Handle Tray Icon Update if exists
        self.root.after(1000, self.update_clock)
        self.update_next_anthem()

    def update_next_anthem(self):
        if not hasattr(self, 'next_time_lbl'): return
        
        now = datetime.now().strftime("%H:%M")
        enabled_schedules = [s for s in self.schedules if s.get('enabled', True)]
        if not enabled_schedules:
            self.next_time_lbl.config(text="--:--")
            self.next_name_lbl.config(text="No active schedules")
            return
            
        future_schedules = [s for s in enabled_schedules if s['time'] > now]
        if not future_schedules:
            # Wrap around to tomorrow's first schedule
            next_s = min(enabled_schedules, key=lambda x: x['time'])
        else:
            next_s = min(future_schedules, key=lambda x: x['time'])
            
        self.next_time_lbl.config(text=next_s['time'])
        self.next_name_lbl.config(text=next_s['name'])

    def toggle_scheduler(self):
        if self.is_running:
            self.stop_scheduler()
        else:
            self.start_scheduler()

    def start_scheduler(self):
        self.is_running = True
        self.status_dot.config(fg=COLORS["success"])
        self.status_text.config(text="Running", fg=COLORS["success"])
        if hasattr(self, 'toggle_btn'):
            self.toggle_btn.text = "STOP SCHEDULER"
            self.toggle_btn.color = COLORS["danger"]
            self.toggle_btn.hover_color = "#B91C1C"
            self.toggle_btn.draw(self.toggle_btn.color)
        
        self.scheduler_thread = threading.Thread(target=self.scheduler_loop, daemon=True)
        self.scheduler_thread.start()
        self.log_event("Started", "Scheduler service activated")

    def stop_scheduler(self):
        self.is_running = False
        self.status_dot.config(fg=COLORS["danger"])
        self.status_text.config(text="Stopped", fg=COLORS["text_dim"])
        if hasattr(self, 'toggle_btn'):
            self.toggle_btn.text = "START SCHEDULER"
            self.toggle_btn.color = COLORS["success"]
            self.toggle_btn.hover_color = "#059669"
            self.toggle_btn.draw(self.toggle_btn.color)
        
        if PYGAME_AVAILABLE:
            pygame.mixer.music.stop()
        self.log_event("Stopped", "Scheduler service deactivated")

    def scheduler_loop(self):
        played_today = set()
        last_minute = ""
        
        while self.is_running:
            now = datetime.now()
            current_minute = now.strftime("%H:%M")
            
            if current_minute != last_minute:
                # Reset at midnight
                if current_minute == "00:00":
                    played_today.clear()
                
                for s in self.schedules:
                    if s['enabled'] and s['time'] == current_minute and s['id'] not in played_today:
                        self.play_anthem(s)
                        played_today.add(s['id'])
                
                last_minute = current_minute
                
            time.sleep(10)

    def play_anthem(self, schedule_info):
        audio_file = self.find_audio_file(AUDIO_DIR / schedule_info['file'])
        if not audio_file:
            self.log_event("Error", f"File missing: {schedule_info['file']}")
            return
            
        self.log_event("Playback", f"Playing {schedule_info['name']}")
        
        if not PYGAME_AVAILABLE:
            threading.Thread(target=lambda: [winsound.Beep(1000, 500) for _ in range(3)], daemon=True).start()
            return
            
        try:
            pygame.mixer.music.load(str(audio_file))
            pygame.mixer.music.set_volume(self.settings.get("volume", 1.0))
            pygame.mixer.music.play()
        except Exception as e:
            self.log_event("Error", str(e))

    def test_audio(self, filename):
        audio_file = self.find_audio_file(AUDIO_DIR / filename)
        if audio_file and PYGAME_AVAILABLE:
            try:
                if pygame.mixer.music.get_busy():
                    pygame.mixer.music.stop()
                    self.log_event("Test", "Audio test stopped")
                    return
                
                pygame.mixer.music.load(str(audio_file))
                pygame.mixer.music.set_volume(self.settings.get("volume", 1.0))
                pygame.mixer.music.play()
                self.log_event("Test", f"Starting audio test: {filename}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Could not play audio: {e}")
        else:
            winsound.Beep(1000, 500)

    def stop_all_audio(self):
        if PYGAME_AVAILABLE:
            pygame.mixer.music.stop()
            self.log_event("Action", "All audio playback stopped manually")

    def find_audio_file(self, base_path):
        base_path = Path(base_path)
        for ext in ['.mp3', '.wav', '.ogg', '.MP3', '.WAV', '.OGG']:
            tp = base_path.with_suffix(ext)
            if tp.exists(): return tp
        return base_path if base_path.exists() else None

    def log_event(self, event, details):
        entry = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "event": event,
            "details": details
        }
        self.logs.append(entry)
        self.save_config()
        # Update UI if on logs page
        if hasattr(self, 'tree'):
            self.tree.insert("", 0, values=(entry['time'], entry['event'], entry['details']))

    def add_schedule_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Schedule")
        dialog.geometry("400x450")
        dialog.configure(bg=COLORS["bg_card"])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="Add New Schedule", font=("Segoe UI", 16, "bold"), bg=COLORS["bg_card"], fg="white").pack(pady=20)
        
        # Name
        tk.Label(dialog, text="Anthem Name", bg=COLORS["bg_card"], fg=COLORS["text_dim"]).pack(anchor="w", padx=40)
        name_ent = tk.Entry(dialog, bg=COLORS["bg_dark"], fg="white", insertbackground="white", bd=0)
        name_ent.pack(fill="x", padx=40, pady=5, ipady=8)
        
        # Time
        tk.Label(dialog, text="Time (HH:MM)", bg=COLORS["bg_card"], fg=COLORS["text_dim"]).pack(anchor="w", padx=40, pady=(10, 0))
        time_ent = tk.Entry(dialog, bg=COLORS["bg_dark"], fg="white", insertbackground="white", bd=0)
        time_ent.insert(0, "12:00")
        time_ent.pack(fill="x", padx=40, pady=5, ipady=8)
        
        # File
        tk.Label(dialog, text="Audio File", bg=COLORS["bg_card"], fg=COLORS["text_dim"]).pack(anchor="w", padx=40, pady=(10, 0))
        file_path_var = tk.StringVar()
        file_frame = tk.Frame(dialog, bg=COLORS["bg_card"])
        file_frame.pack(fill="x", padx=40, pady=5)
        
        tk.Entry(file_frame, textvariable=file_path_var, bg=COLORS["bg_dark"], fg="white", bd=0, state="readonly").pack(side="left", fill="x", expand=True, ipady=8)
        tk.Button(file_frame, text="Browse", command=lambda: file_path_var.set(filedialog.askopenfilename())).pack(side="left", padx=5)
        
        def save():
            name = name_ent.get()
            t_str = time_ent.get()
            f_path = file_path_var.get()
            
            if not name or not t_str or not f_path:
                messagebox.showerror("Error", "All fields are required")
                return
                
            try:
                datetime.strptime(t_str, "%H:%M")
            except:
                messagebox.showerror("Error", "Invalid time format (HH:MM)")
                return
                
            # Copy file to audio dir
            import shutil
            new_filename = f"{name.lower().replace(' ', '_')}{Path(f_path).suffix}"
            shutil.copy2(f_path, AUDIO_DIR / new_filename)
            
            new_id = max([s['id'] for s in self.schedules] + [0]) + 1
            self.schedules.append({
                "id": new_id,
                "time": t_str,
                "name": name,
                "file": new_filename,
                "enabled": True,
                "icon": "🎵"
            })
            self.save_config()
            self.refresh_schedule_list()
            dialog.destroy()
            
        ModernButton(dialog, "SAVE SCHEDULE", save, color=COLORS["accent"], width=200).pack(pady=30)

    def delete_schedule(self, s_id):
        if messagebox.askyesno("Confirm", "Delete this schedule?"):
            self.schedules = [s for s in self.schedules if s['id'] != s_id]
            self.save_config()
            self.refresh_schedule_list()

    def check_files(self):
        # Initial check can be used to set status indicators
        pass

    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.mainloop()

    def on_close(self):
        if self.settings.get("minimize_to_tray", True) and PYSTRAY_AVAILABLE:
            self.root.withdraw()
            self.show_tray()
        else:
            if self.is_running:
                if messagebox.askyesno("Exit", "Scheduler is running. Stop and exit?"):
                    self.stop_scheduler()
                    self.root.destroy()
            else:
                self.root.destroy()

    def show_tray(self):
        if self.tray_icon: return
        
        # Create a simple icon with a red circle (representing Indonesia flag red or anthem status)
        image = Image.new('RGB', (64, 64), color=COLORS["bg_dark"])
        from PIL import ImageDraw
        draw = ImageDraw.Draw(image)
        draw.ellipse([8, 8, 56, 56], fill=COLORS["accent"], outline="white", width=2)
        
        menu = (item('Open Dashboard', self.restore_from_tray), item('Exit App', self.exit_app))
        self.tray_icon = pystray.Icon("AnthemScheduler", image, "Anthem Scheduler Pro", menu)
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def restore_from_tray(self):
        if self.tray_icon:
            self.tray_icon.stop()
            self.tray_icon = None
        self.root.after(0, self.root.deiconify)

    def exit_app(self):
        if self.tray_icon:
            self.tray_icon.stop()
        self.root.after(0, self.root.destroy)
        sys.exit()

if __name__ == "__main__":
    app = AnthemSchedulerApp()
    app.run()
