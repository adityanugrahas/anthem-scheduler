"""
🇮🇩 Anthem Scheduler - Kantor Imigrasi Karawang
Beautiful GUI for Windows 11
"""

import os
import sys
import time
import threading
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import winsound

# Try to import pygame for audio
try:
    import pygame
    pygame.mixer.init()
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False

# Configuration
if getattr(sys, 'frozen', False):
    SCRIPT_DIR = Path(sys.executable).parent.absolute()
else:
    SCRIPT_DIR = Path(__file__).parent.absolute()
AUDIO_DIR = SCRIPT_DIR / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

# Schedule configuration
SCHEDULE = {
    "10:00": {"name": "Indonesia Raya", "file": "indonesia_raya.mp3", "icon": "🇮🇩"},
    "13:00": {"name": "Mars Imigrasi", "file": "mars_imigrasi.mp3", "icon": "🏛️"}
}


class ModernButton(tk.Canvas):
    """Custom modern rounded button"""
    def __init__(self, parent, text, command, bg_color="#3B82F6", hover_color="#2563EB", 
                 fg_color="white", width=140, height=40, **kwargs):
        super().__init__(parent, width=width, height=height, 
                        highlightthickness=0, bg=parent["bg"], **kwargs)
        self.command = command
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.fg_color = fg_color
        self.text = text
        self.width = width
        self.height = height
        
        self.draw_button(self.bg_color)
        self.bind("<Enter>", lambda e: self.draw_button(self.hover_color))
        self.bind("<Leave>", lambda e: self.draw_button(self.bg_color))
        self.bind("<Button-1>", lambda e: self.command())
    
    def draw_button(self, color):
        self.delete("all")
        r = 10  # radius
        self.create_arc(0, 0, r*2, r*2, start=90, extent=90, fill=color, outline=color)
        self.create_arc(self.width-r*2, 0, self.width, r*2, start=0, extent=90, fill=color, outline=color)
        self.create_arc(0, self.height-r*2, r*2, self.height, start=180, extent=90, fill=color, outline=color)
        self.create_arc(self.width-r*2, self.height-r*2, self.width, self.height, start=270, extent=90, fill=color, outline=color)
        self.create_rectangle(r, 0, self.width-r, self.height, fill=color, outline=color)
        self.create_rectangle(0, r, self.width, self.height-r, fill=color, outline=color)
        self.create_text(self.width/2, self.height/2, text=self.text, fill=self.fg_color, 
                        font=("Segoe UI", 10, "bold"))


class AnthemSchedulerApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🇮🇩 Anthem Scheduler - Imigrasi Karawang")
        self.root.geometry("500x650")
        self.root.resizable(False, False)
        self.root.configure(bg="#0F172A")
        
        # Center window
        self.center_window()
        
        # Variables
        self.is_running = False
        self.scheduler_thread = None
        self.current_playing = None
        
        # Build UI
        self.create_ui()
        self.update_clock()
        self.check_audio_files()
        
    def center_window(self):
        self.root.update_idletasks()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (250)
        y = (self.root.winfo_screenheight() // 2) - (325)
        self.root.geometry(f"500x650+{x}+{y}")
    
    def create_ui(self):
        # Main container with gradient effect
        main_frame = tk.Frame(self.root, bg="#0F172A")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        self.create_header(main_frame)
        
        # Clock display
        self.create_clock(main_frame)
        
        # Schedule cards
        self.create_schedule_cards(main_frame)
        
        # Status indicator
        self.create_status(main_frame)
        
        # Control buttons
        self.create_controls(main_frame)
        
        # Footer
        self.create_footer(main_frame)
    
    def create_header(self, parent):
        header_frame = tk.Frame(parent, bg="#0F172A")
        header_frame.pack(fill="x", pady=(0, 20))
        
        # Logo/Icon
        icon_label = tk.Label(header_frame, text="🇮🇩", font=("Segoe UI Emoji", 36), 
                             bg="#0F172A", fg="white")
        icon_label.pack()
        
        # Title
        title = tk.Label(header_frame, text="Anthem Scheduler", 
                        font=("Segoe UI", 24, "bold"), bg="#0F172A", fg="white")
        title.pack()
        
        # Subtitle
        subtitle = tk.Label(header_frame, text="Kantor Imigrasi Kelas I Non TPI Karawang",
                           font=("Segoe UI", 10), bg="#0F172A", fg="#94A3B8")
        subtitle.pack()
    
    def create_clock(self, parent):
        clock_frame = tk.Frame(parent, bg="#1E293B", highlightbackground="#334155", 
                              highlightthickness=1)
        clock_frame.pack(fill="x", pady=15, ipady=15)
        
        # Time display
        self.time_label = tk.Label(clock_frame, text="00:00:00", 
                                   font=("Segoe UI", 48, "bold"), bg="#1E293B", fg="#38BDF8")
        self.time_label.pack()
        
        # Date display
        self.date_label = tk.Label(clock_frame, text="", 
                                   font=("Segoe UI", 12), bg="#1E293B", fg="#94A3B8")
        self.date_label.pack()
    
    def create_schedule_cards(self, parent):
        schedule_frame = tk.Frame(parent, bg="#0F172A")
        schedule_frame.pack(fill="x", pady=10)
        
        tk.Label(schedule_frame, text="📋 JADWAL ANTHEM", font=("Segoe UI", 12, "bold"),
                bg="#0F172A", fg="#E2E8F0").pack(anchor="w", pady=(0, 10))
        
        self.schedule_cards = {}
        
        for time_slot, info in SCHEDULE.items():
            card = self.create_card(schedule_frame, time_slot, info)
            self.schedule_cards[time_slot] = card
    
    def create_card(self, parent, time_slot, info):
        # Card container
        card = tk.Frame(parent, bg="#1E293B", highlightbackground="#334155", 
                       highlightthickness=1)
        card.pack(fill="x", pady=5, ipady=10, ipadx=15)
        
        # Left side - time and icon
        left = tk.Frame(card, bg="#1E293B")
        left.pack(side="left", padx=10)
        
        icon = tk.Label(left, text=info["icon"], font=("Segoe UI Emoji", 24), 
                       bg="#1E293B")
        icon.pack()
        
        time_lbl = tk.Label(left, text=time_slot, font=("Segoe UI", 16, "bold"), 
                           bg="#1E293B", fg="#38BDF8")
        time_lbl.pack()
        
        # Right side - info
        right = tk.Frame(card, bg="#1E293B")
        right.pack(side="left", fill="x", expand=True, padx=10)
        
        name_lbl = tk.Label(right, text=info["name"], font=("Segoe UI", 14, "bold"), 
                           bg="#1E293B", fg="white", anchor="w")
        name_lbl.pack(anchor="w")
        
        # File status
        audio_file = AUDIO_DIR / info["file"]
        file_exists = self.find_audio_file(audio_file) is not None
        
        status_text = "✅ File ready" if file_exists else "⚠️ File missing"
        status_color = "#10B981" if file_exists else "#F59E0B"
        
        status_lbl = tk.Label(right, text=status_text, font=("Segoe UI", 9), 
                             bg="#1E293B", fg=status_color, anchor="w")
        status_lbl.pack(anchor="w")
        
        # Browse button
        browse_btn = tk.Label(right, text="📁 Browse", font=("Segoe UI", 9), 
                             bg="#1E293B", fg="#60A5FA", cursor="hand2")
        browse_btn.pack(anchor="w")
        browse_btn.bind("<Button-1>", lambda e, t=time_slot: self.browse_file(t))
        
        return {"card": card, "status_lbl": status_lbl, "info": info}
    
    def create_status(self, parent):
        status_frame = tk.Frame(parent, bg="#0F172A")
        status_frame.pack(fill="x", pady=15)
        
        # Status indicator
        self.status_dot = tk.Label(status_frame, text="●", font=("Segoe UI", 16), 
                                   bg="#0F172A", fg="#EF4444")
        self.status_dot.pack(side="left")
        
        self.status_text = tk.Label(status_frame, text="Scheduler Stopped", 
                                    font=("Segoe UI", 11), bg="#0F172A", fg="#94A3B8")
        self.status_text.pack(side="left", padx=5)
        
        # Now playing
        self.playing_label = tk.Label(status_frame, text="", font=("Segoe UI", 10, "italic"),
                                      bg="#0F172A", fg="#A78BFA")
        self.playing_label.pack(side="right")
    
    def create_controls(self, parent):
        control_frame = tk.Frame(parent, bg="#0F172A")
        control_frame.pack(fill="x", pady=15)
        
        # Start/Stop button
        self.start_btn = ModernButton(control_frame, "▶  Start Scheduler", 
                                      self.toggle_scheduler, bg_color="#10B981", 
                                      hover_color="#059669", width=180, height=45)
        self.start_btn.pack(side="left", padx=5)
        
        # Test button
        self.test_btn = ModernButton(control_frame, "🔊 Test Audio", 
                                     self.test_audio, bg_color="#6366F1", 
                                     hover_color="#4F46E5", width=140, height=45)
        self.test_btn.pack(side="left", padx=5)
        
        # Minimize button
        self.min_btn = ModernButton(control_frame, "➖ Minimize", 
                                    self.minimize_to_tray, bg_color="#64748B", 
                                    hover_color="#475569", width=120, height=45)
        self.min_btn.pack(side="left", padx=5)
    
    def create_footer(self, parent):
        footer = tk.Frame(parent, bg="#0F172A")
        footer.pack(side="bottom", fill="x", pady=10)
        
        pygame_status = "✅ pygame" if PYGAME_AVAILABLE else "⚠️ pygame not installed"
        
        tk.Label(footer, text=f"Audio: {pygame_status}", font=("Segoe UI", 9),
                bg="#0F172A", fg="#64748B").pack()
        
        tk.Label(footer, text=f"📁 Audio folder: {AUDIO_DIR}", font=("Segoe UI", 8),
                bg="#0F172A", fg="#475569").pack()
    
    def update_clock(self):
        now = datetime.now()
        self.time_label.config(text=now.strftime("%H:%M:%S"))
        self.date_label.config(text=now.strftime("%A, %d %B %Y"))
        
        # Highlight current schedule if active
        current_time = now.strftime("%H:%M")
        for time_slot, card_info in self.schedule_cards.items():
            if time_slot == current_time and self.is_running:
                card_info["card"].config(highlightbackground="#38BDF8", highlightthickness=2)
            else:
                card_info["card"].config(highlightbackground="#334155", highlightthickness=1)
        
        self.root.after(1000, self.update_clock)
    
    def find_audio_file(self, base_path):
        """Find audio file with any supported extension"""
        base_path = Path(base_path)
        for ext in ['.mp3', '.wav', '.ogg', '.MP3', '.WAV', '.OGG']:
            test_path = base_path.with_suffix(ext)
            if test_path.exists():
                return test_path
        # Also check if original path exists
        if base_path.exists():
            return base_path
        return None
    
    def check_audio_files(self):
        """Update status of audio files"""
        for time_slot, card_info in self.schedule_cards.items():
            audio_file = AUDIO_DIR / card_info["info"]["file"]
            found = self.find_audio_file(audio_file)
            
            if found:
                card_info["status_lbl"].config(text="✅ File ready", fg="#10B981")
            else:
                card_info["status_lbl"].config(text="⚠️ File missing", fg="#F59E0B")
    
    def browse_file(self, time_slot):
        """Browse for audio file"""
        file_path = filedialog.askopenfilename(
            title=f"Select audio for {time_slot}",
            filetypes=[("Audio Files", "*.mp3 *.wav *.ogg"), ("All Files", "*.*")]
        )
        
        if file_path:
            # Copy to audio folder with expected name
            import shutil
            dest_name = SCHEDULE[time_slot]["file"]
            dest_ext = Path(file_path).suffix
            dest_path = AUDIO_DIR / Path(dest_name).with_suffix(dest_ext)
            
            try:
                shutil.copy2(file_path, dest_path)
                messagebox.showinfo("Success", f"Audio file saved to:\n{dest_path}")
                self.check_audio_files()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to copy file:\n{e}")
    
    def toggle_scheduler(self):
        if self.is_running:
            self.stop_scheduler()
        else:
            self.start_scheduler()
    
    def start_scheduler(self):
        self.is_running = True
        self.status_dot.config(fg="#10B981")
        self.status_text.config(text="Scheduler Running", fg="#10B981")
        self.start_btn.text = "⏹  Stop Scheduler"
        self.start_btn.bg_color = "#EF4444"
        self.start_btn.hover_color = "#DC2626"
        self.start_btn.draw_button(self.start_btn.bg_color)
        
        # Start scheduler thread
        self.scheduler_thread = threading.Thread(target=self.scheduler_loop, daemon=True)
        self.scheduler_thread.start()
    
    def stop_scheduler(self):
        self.is_running = False
        self.status_dot.config(fg="#EF4444")
        self.status_text.config(text="Scheduler Stopped", fg="#94A3B8")
        self.start_btn.text = "▶  Start Scheduler"
        self.start_btn.bg_color = "#10B981"
        self.start_btn.hover_color = "#059669"
        self.start_btn.draw_button(self.start_btn.bg_color)
        
        if PYGAME_AVAILABLE and pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()
        self.playing_label.config(text="")
    
    def scheduler_loop(self):
        last_played = None
        
        while self.is_running:
            current_time = datetime.now().strftime("%H:%M")
            
            if current_time in SCHEDULE and current_time != last_played:
                info = SCHEDULE[current_time]
                audio_file = self.find_audio_file(AUDIO_DIR / info["file"])
                
                if audio_file:
                    self.root.after(0, lambda n=info["name"]: 
                                   self.playing_label.config(text=f"🎵 Now playing: {n}"))
                    self.play_audio(audio_file)
                    self.root.after(0, lambda: self.playing_label.config(text=""))
                
                last_played = current_time
            
            time.sleep(5)
    
    def play_audio(self, file_path):
        """Play audio file"""
        if not PYGAME_AVAILABLE:
            # Fallback to beep
            for _ in range(3):
                winsound.Beep(800, 500)
                time.sleep(0.2)
            return
        
        try:
            pygame.mixer.music.load(str(file_path))
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy() and self.is_running:
                time.sleep(0.5)
        except Exception as e:
            print(f"Error playing audio: {e}")
    
    def test_audio(self):
        """Test audio playback"""
        if PYGAME_AVAILABLE:
            # Find any available audio file
            for time_slot, info in SCHEDULE.items():
                audio_file = self.find_audio_file(AUDIO_DIR / info["file"])
                if audio_file:
                    self.playing_label.config(text=f"🔊 Testing: {info['name']}")
                    threading.Thread(target=self._play_test, args=(audio_file,), daemon=True).start()
                    return
        
        # No audio files, play beep
        self.playing_label.config(text="🔊 Playing test beep...")
        winsound.Beep(1000, 500)
        self.root.after(1000, lambda: self.playing_label.config(text=""))
    
    def _play_test(self, file_path):
        try:
            pygame.mixer.music.load(str(file_path))
            pygame.mixer.music.play()
            time.sleep(5)  # Play for 5 seconds
            pygame.mixer.music.stop()
        except:
            pass
        self.root.after(0, lambda: self.playing_label.config(text=""))
    
    def minimize_to_tray(self):
        """Minimize window"""
        self.root.iconify()
    
    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.mainloop()
    
    def on_close(self):
        if self.is_running:
            if messagebox.askyesno("Confirm", "Scheduler is running. Stop and exit?"):
                self.stop_scheduler()
                self.root.destroy()
        else:
            self.root.destroy()


if __name__ == "__main__":
    app = AnthemSchedulerApp()
    app.run()
