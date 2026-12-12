import json
import os
import random
import subprocess
import sys
import threading
import uuid
import shutil
import zipfile
import time
import customtkinter as ctk
import minecraft_launcher_lib as mclib
import winsound

# ИСПРАВЛЕНИЕ РАЗМЫТИЯ (Windows DPI)
if sys.platform.startswith("win"):
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass

ctk.set_appearance_mode("dark")

class NexusLauncher(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("NEXUS LAUNCHER // v3.2 MULTI-MUSIC")
        self.geometry("1100x700")
        self.minsize(950, 650)
        self.resizable(True, True)
        self.configure(fg_color="#090D16")

        self.base_dir = r"C:\cheat2.02"
        self.mc_dir = os.path.join(self.base_dir, "client_game")
        self.cfg_path = os.path.join(self.base_dir, "nexus_config.json")

        # Папки с музыкой
        self.menu_music_dir = os.path.join(self.base_dir, "music")
        self.battle_music_dir = os.path.join(self.base_dir, "battle")
        
        self.available_versions = [
            "1.21.11", "1.21.10", "1.21.9", "1.21.8", "1.21.7", "1.21.6", "1.21.5",
            "1.21.4", "1.21.3", "1.21.2", "1.21.1", "1.21",
            "1.20.6", "1.20.5"
        ]
        
        self.cfg = {
            "username": "Player1337",
            "ram": 4,
            "potato": True,
            "full": False,
            "version": "1.21.1",
            "music": True
        }

        if os.path.exists(self.cfg_path):
            try:
                with open(self.cfg_path, encoding="utf-8") as f:
                    self.cfg.update(json.load(f))
            except Exception:
                pass

        # ================= МУЗЫКА =================
        self.music_playing = self.cfg.get("music", True)
        self.current_track = "menu" # "menu" или "battle"
        self.music_thread = None
        self.stop_music_flag = False
        self.combat_timer = 0 
        self.in_combat = False
        self.current_file = None
        
        # Создаем папки, если их нет
        os.makedirs(self.menu_music_dir, exist_ok=True)
        os.makedirs(self.battle_music_dir, exist_ok=True)
        
        self.start_music_thread()
        # ==========================================

        self.ui()
        self.set_icon()
        self.show_tab("play")

    def get_random_track(self, folder):
        if not os.path.exists(folder): return None
        tracks = [f for f in os.listdir(folder) if f.endswith(".wav")]
        if not tracks: return None
        return os.path.join(folder, random.choice(tracks))

    def start_music_thread(self):
        self.stop_music_flag = False
        self.music_thread = threading.Thread(target=self._music_loop, daemon=True)
        self.music_thread.start()

    def _music_loop(self):
        while not self.stop_music_flag:
            if not self.music_playing:
                winsound.PlaySound(None, winsound.SND_PURGE)
                self.current_file = None
                time.sleep(1)
                continue

            target_track = "battle" if self.combat_timer > 0 else "menu"

            # Если сменился режим (или музыка не играет) - включаем новый трек
            if self.current_track != target_track or self.current_file is None:
                self.current_track = target_track
                folder = self.battle_music_dir if target_track == "battle" else self.menu_music_dir
                track_file = self.get_random_track(folder)
                
                if track_file:
                    self.current_file = track_file
                    winsound.PlaySound(track_file, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)
                else:
                    # Если папка пуста - тишина
                    winsound.PlaySound(None, winsound.SND_PURGE)

            time.sleep(1)

    def toggle_music(self):
        self.music_playing = not self.music_playing
        if self.music_playing:
            self.music_btn.configure(text="🔊  Музыка ВКЛ")
            self.current_file = None
            self.start_music_thread()
        else:
            self.music_btn.configure(text="🔇  Музыка ВЫКЛ")
            winsound.PlaySound(None, winsound.SND_PURGE)
            self.stop_music_flag = True
            
        self.cfg["music"] = self.music_playing
        with open(self.cfg_path, "w", encoding="utf-8") as f:
            json.dump(self.cfg, f)

    def set_icon(self):
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")
        if sys.platform.startswith("win") and os.path.exists(icon_path):
            try:
                self.iconbitmap(icon_path)
            except Exception:
                pass

    def ui(self):
        # ================= SIDEBAR =================
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color="#0D1322")
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(self.sidebar, text="NEXUS", font=("Segoe UI", 32, "bold"), text_color="#38BDF8").pack(pady=(40, 0), padx=20, anchor="w")
        ctk.CTkLabel(self.sidebar, text="LAUNCHER v3.2", font=("Segoe UI", 12, "bold"), text_color="#64748B").pack(pady=(0, 40), padx=20, anchor="w")

        self.nav_play = self.create_nav_btn(self.sidebar, "  Играть", "▶", lambda: self.show_tab("play"))
        self.nav_mods = self.create_nav_btn(self.sidebar, "  Моды", "📁", lambda: self.show_tab("mods"))
        self.nav_settings = self.create_nav_btn(self.sidebar, "  Настройки", "⚙", lambda: self.show_tab("settings"))
        self.nav_logs = self.create_nav_btn(self.sidebar, "  Логи", "📄", lambda: self.show_tab("logs"))

        bottom_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        bottom_frame.pack(side="bottom", fill="x", padx=12, pady=20)

        self.music_btn = ctk.CTkButton(
            bottom_frame, text="🔊  Музыка ВКЛ" if self.music_playing else "🔇  Музыка ВЫКЛ",
            height=40, fg_color="#1E293B", hover_color="#334155", anchor="w",
            font=("Segoe UI", 12, "bold"), command=self.toggle_music
        )
        self.music_btn.pack(fill="x", pady=(0, 10))

        acc_frame = ctk.CTkFrame(bottom_frame, fg_color="#111827", corner_radius=12)
        acc_frame.pack(fill="x")
        ctk.CTkLabel(acc_frame, text="АККАУНТ", font=("Segoe UI", 10, "bold"), text_color="#64748B").pack(anchor="w", padx=15, pady=(10, 0))
        self.acc_label = ctk.CTkLabel(acc_frame, text=self.cfg["username"], font=("Segoe UI", 15, "bold"), text_color="#E2E8F0")
        self.acc_label.pack(anchor="w", padx=15, pady=(0, 12))

        # ================= MAIN =================
        self.main = ctk.CTkFrame(self, fg_color="#090D16")
        self.main.pack(side="right", fill="both", expand=True, padx=35, pady=35)

        self.tab_play = ctk.CTkFrame(self.main, fg_color="transparent")
        self.tab_mods = ctk.CTkFrame(self.main, fg_color="transparent")
        self.tab_settings = ctk.CTkFrame(self.main, fg_color="transparent")
        self.tab_logs = ctk.CTkFrame(self.main, fg_color="transparent")

        self.build_play_tab()
        self.build_mods_tab()
        self.build_settings_tab()
        self.build_logs_tab()

    def create_nav_btn(self, parent, text, icon_char, command):
        btn = ctk.CTkButton(
            parent, text=f"{icon_char}  {text}", 
            height=48, corner_radius=10, fg_color="transparent", hover_color="#1E293B", anchor="w",
            font=("Segoe UI Symbol", 16, "bold"), text_color="#94A3B8", command=command
        )
        btn.pack(fill="x", padx=12, pady=4)
        return btn

    def show_tab(self, tab):
        for t in [self.tab_play, self.tab_mods, self.tab_settings, self.tab_logs]:
            t.pack_forget()
        
        for btn in [self.nav_play, self.nav_mods, self.nav_settings, self.nav_logs]:
            btn.configure(fg_color="transparent", text_color="#94A3B8", font=("Segoe UI Symbol", 16, "normal"))

        if tab == "play":
            self.tab_play.pack(fill="both", expand=True)
            self.nav_play.configure(fg_color="#2563EB", text_color="#FFFFFF", font=("Segoe UI Symbol", 16, "bold"))
        elif tab == "mods":
            self.tab_mods.pack(fill="both", expand=True)
            self.nav_mods.configure(fg_color="#2563EB", text_color="#FFFFFF", font=("Segoe UI Symbol", 16, "bold"))
            self.refresh_mods_list()
        elif tab == "settings":
            self.tab_settings.pack(fill="both", expand=True)
            self.nav_settings.configure(fg_color="#2563EB", text_color="#FFFFFF", font=("Segoe UI Symbol", 16, "bold"))
        elif tab == "logs":
            self.tab_logs.pack(fill="both", expand=True)
            self.nav_logs.configure(fg_color="#2563EB", text_color="#FFFFFF", font=("Segoe UI Symbol", 16, "bold"))

    def build_play_tab(self):
        ctk.CTkLabel(self.tab_play, text="ГЛАВНОЕ МЕНЮ", font=("Segoe UI", 24, "bold"), text_color="#FFFFFF").pack(anchor="w", pady=(0, 25))

        prof_frame = self.create_card(self.tab_play, "ПРОФИЛЬ")
        row = ctk.CTkFrame(prof_frame, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=(0, 20))
        self.nick = ctk.CTkEntry(row, height=45, fg_color="#090D16", border_color="#1E293B", font=("Segoe UI", 14))
        self.nick.insert(0, self.cfg["username"])
        self.nick.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.nick.bind("<KeyRelease>", lambda e: self.update_acc_label())
        ctk.CTkButton(row, text="Рандом", width=110, height=45, fg_color="#1E293B", hover_color="#334155", font=("Segoe UI", 13, "bold"), command=self.random_nick).pack(side="right")

        ver_frame = self.create_card(self.tab_play, "ВЕРСИЯ")
        self.version_menu = ctk.CTkOptionMenu(
            ver_frame, values=self.available_versions, height=45,
            fg_color="#090D16", button_color="#1E293B", button_hover_color="#334155",
            dropdown_fg_color="#1E293B", font=("Segoe UI", 14)
        )
        self.version_menu.set(self.cfg["version"])
        self.version_menu.pack(fill="x", padx=20, pady=(0, 20))

        opt_frame = self.create_card(self.tab_play, "ОПТИМИЗАЦИЯ")
        
        ram_row = ctk.CTkFrame(opt_frame, fg_color="transparent")
        ram_row.pack(fill="x", padx=20, pady=(0, 5))
        ctk.CTkLabel(ram_row, text="Выделение памяти", font=("Segoe UI", 13)).pack(side="left")
        self.ram_lbl = ctk.CTkLabel(ram_row, text=f"{int(self.cfg['ram'])} ГБ", font=("Segoe UI", 13, "bold"), text_color="#38BDF8")
        self.ram_lbl.pack(side="right")

        self.ram = ctk.CTkSlider(opt_frame, from_=1, to=16, number_of_steps=15, button_color="#38BDF8", progress_color="#2563EB", command=lambda v: self.ram_lbl.configure(text=f"{int(v)} ГБ"))
        self.ram.set(self.cfg["ram"])
        self.ram.pack(fill="x", padx=20, pady=(0, 15))

        self.potato = ctk.CTkSwitch(opt_frame, text="Режим «Микроволновка» (FPS Boost)", progress_color="#2563EB", font=("Segoe UI", 13))
        if self.cfg["potato"]: self.potato.select()
        self.potato.pack(anchor="w", padx=20, pady=5)

        self.full = ctk.CTkSwitch(opt_frame, text="Запуск на весь экран", progress_color="#2563EB", font=("Segoe UI", 13))
        if self.cfg["full"]: self.full.select()
        self.full.pack(anchor="w", padx=20, pady=(5, 20))

        self.btn = ctk.CTkButton(
            self.tab_play, text="ЗАПУСТИТЬ ИГРУ", height=65, corner_radius=15,
            fg_color="#2563EB", hover_color="#1D4ED8", font=("Segoe UI", 22, "bold"), command=self.start
        )
        self.btn.pack(fill="x", pady=(10, 15))

        status_frame = ctk.CTkFrame(self.tab_play, fg_color="transparent")
        status_frame.pack(fill="x", side="bottom")
        self.prog = ctk.CTkProgressBar(status_frame, height=8, fg_color="#1E293B", progress_color="#38BDF8", corner_radius=4)
        self.prog.set(0)
        self.prog.pack(fill="x", pady=(0, 8))
        self.stat = ctk.CTkLabel(status_frame, text="Готов к запуску", font=("Segoe UI", 12), text_color="#94A3B8")
        self.stat.pack(anchor="w")

    def create_card(self, parent, title):
        frame = ctk.CTkFrame(parent, fg_color="#111827", corner_radius=15, border_width=1, border_color="#1E293B")
        frame.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(frame, text=title, font=("Segoe UI", 11, "bold"), text_color="#38BDF8").pack(anchor="w", padx=20, pady=(15, 10))
        return frame

    def build_mods_tab(self):
        header = ctk.CTkFrame(self.tab_mods, fg_color="transparent")
        header.pack(fill="x", pady=(0, 20))
        ctk.CTkLabel(header, text="УПРАВЛЕНИЕ МОДАМИ", font=("Segoe UI", 24, "bold"), text_color="#FFFFFF").pack(side="left")
        ctk.CTkButton(header, text="Обновить", width=120, height=35, fg_color="#1E293B", hover_color="#334155", font=("Segoe UI", 12, "bold"), command=self.refresh_mods_list).pack(side="right")

        btn_frame = ctk.CTkFrame(self.tab_mods, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(0, 15))
        ctk.CTkButton(btn_frame, text="📁 Открыть mods", height=45, fg_color="#1E293B", hover_color="#334155", font=("Segoe UI", 13), command=lambda: self.open_folder("mods")).pack(side="left", expand=True, fill="x", padx=(0, 5))
        ctk.CTkButton(btn_frame, text="🚫 Открыть nosovmod", height=45, fg_color="#1E293B", hover_color="#334155", font=("Segoe UI", 13), command=lambda: self.open_folder("nosovmod")).pack(side="left", expand=True, fill="x", padx=(5, 5))
        ctk.CTkButton(btn_frame, text="🧹 Очистить логи", height=45, fg_color="#1E293B", hover_color="#334155", font=("Segoe UI", 13), command=self.clean_logs).pack(side="right", expand=True, fill="x", padx=(5, 0))

        self.mods_scroll = ctk.CTkScrollableFrame(self.tab_mods, fg_color="#111827", corner_radius=10)
        self.mods_scroll.pack(fill="both", expand=True)

    def refresh_mods_list(self):
        for widget in self.mods_scroll.winfo_children():
            widget.destroy()
            
        mods_dir = os.path.join(self.mc_dir, "mods")
        nosov_dir = os.path.join(self.mc_dir, "nosovmod")
        os.makedirs(mods_dir, exist_ok=True)
        os.makedirs(nosov_dir, exist_ok=True)

        all_mods = []
        for f in os.listdir(mods_dir):
            if f.endswith(".jar"): all_mods.append((f, "mods", os.path.getsize(os.path.join(mods_dir, f))))
        for f in os.listdir(nosov_dir):
            if f.endswith(".jar"): all_mods.append((f, "nosovmod", os.path.getsize(os.path.join(nosov_dir, f))))

        if not all_mods:
            ctk.CTkLabel(self.mods_scroll, text="Модов не найдено", text_color="#64748B", font=("Segoe UI", 14)).pack(pady=30)
            return

        for fname, location, size in sorted(all_mods):
            row = ctk.CTkFrame(self.mods_scroll, fg_color="#1E293B", corner_radius=8)
            row.pack(fill="x", pady=3, padx=5)
            
            color = "#10B981" if location == "mods" else "#EF4444"
            ctk.CTkLabel(row, text="●", font=("Segoe UI", 20), text_color=color, width=30).pack(side="left", padx=(10, 5), pady=10)
            
            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(info, text=fname, font=("Segoe UI", 12, "bold"), text_color="#E2E8F0", anchor="w").pack(anchor="w")
            ctk.CTkLabel(info, text=f"{size / 1024:.1f} KB | {location.upper()}", font=("Segoe UI", 10), text_color="#64748B", anchor="w").pack(anchor="w")
            
            is_active = (location == "mods")
            ctk.CTkButton(
                row, text="ВКЛ" if is_active else "ВЫКЛ", width=70, height=32,
                fg_color="#10B981" if is_active else "#EF4444",
                hover_color="#059669" if is_active else "#DC2626",
                font=("Segoe UI", 11, "bold"),
                command=lambda f=fname, loc=location: self.toggle_mod(f, loc)
            ).pack(side="right", padx=10)

    def toggle_mod(self, fname, current_loc):
        mods_dir = os.path.join(self.mc_dir, "mods")
        nosov_dir = os.path.join(self.mc_dir, "nosovmod")
        src = os.path.join(mods_dir if current_loc == "mods" else nosov_dir, fname)
        dst = os.path.join(nosov_dir if current_loc == "mods" else mods_dir, fname)
        try:
            shutil.move(src, dst)
            self.refresh_mods_list()
        except Exception as e:
            print(f"Ошибка: {e}")

    def build_settings_tab(self):
        ctk.CTkLabel(self.tab_settings, text="НАСТРОЙКИ", font=("Segoe UI", 24, "bold"), text_color="#FFFFFF").pack(anchor="w", pady=(0, 20))
        ctk.CTkLabel(self.tab_settings, text="Здесь будут настройки лаунчера", font=("Segoe UI", 14), text_color="#64748B").pack(anchor="w")

    def build_logs_tab(self):
        ctk.CTkLabel(self.tab_logs, text="ЛОГИ", font=("Segoe UI", 24, "bold"), text_color="#FFFFFF").pack(anchor="w", pady=(0, 20))
        self.log_box = ctk.CTkTextbox(self.tab_logs, fg_color="#111827", border_width=1, border_color="#1E293B", font=("Consolas", 13))
        self.log_box.pack(fill="both", expand=True)
        self.log_box.insert("0.0", "Логи появятся здесь...")
        self.log_box.configure(state="disabled")

    def update_acc_label(self):
        u = self.nick.get().strip() or "Player"
        self.acc_label.configure(text=u)

    def random_nick(self):
        self.nick.delete(0, "end")
        r = f"Nexus_{random.randint(1000, 9999)}"
        self.nick.insert(0, r)
        self.update_acc_label()

    def open_folder(self, folder_name):
        p = os.path.join(self.mc_dir, folder_name)
        os.makedirs(p, exist_ok=True)
        os.startfile(p)

    def clean_logs(self):
        lp = os.path.join(self.mc_dir, "logs")
        n = 0
        if os.path.exists(lp):
            for f in os.listdir(lp):
                try:
                    os.remove(os.path.join(lp, f))
                    n += 1
                except Exception:
                    pass
        self.stat.configure(text=f"Удалено логов: {n}")

    def apply_potato(self):
        op = os.path.join(self.mc_dir, "options.txt")
        data = {}
        if os.path.exists(op):
            for line in open(op, encoding="utf-8", errors="ignore"):
                if ":" in line:
                    k, v = line.strip().split(":", 1)
                    data[k] = v
        data.update({
            "renderDistance": "4", "simulationDistance": "5", "graphicsMode": "0", "ao": "false",
            "particles": "2", "renderClouds": "false", "entityShadows": "false", "biomeBlendRadius": "0",
            "mipmapLevels": "0", "enableVsync": "false", "maxFps": "260", "prioritizeChunkUpdates": "0",
            "entityDistanceScaling": "0.5"
        })
        with open(op, "w", encoding="utf-8") as f:
            for k, v in data.items():
                f.write(f"{k}:{v}\n")

    def get_mod_version_range(self, jar_path):
        try:
            with zipfile.ZipFile(jar_path, 'r') as z:
                if 'fabric.mod.json' in z.namelist():
                    with z.open('fabric.mod.json') as f:
                        data = json.load(f)
                        depends = data.get("depends", {})
                        return depends.get("minecraft", "*")
        except Exception:
            pass
        return "*"

    def is_compatible(self, mc_version, version_range):
        if version_range == "*": return True
        parts = version_range.replace(" ", "").split(",")
        for part in parts:
            if part.startswith(">="):
                if mc_version < part[2:]: return False
            elif part.startswith(">"):
                if mc_version <= part[1:]: return False
            elif part.startswith("<="):
                if mc_version > part[2:]: return False
            elif part.startswith("<"):
                if mc_version >= part[1:]: return False
            elif part.startswith("~") or part.startswith("^"):
                if not mc_version.startswith(part[1:5]): return False
            elif part.endswith(".x"):
                prefix = part[:-1]
                if not mc_version.startswith(prefix): return False
            else:
                if mc_version != part: return False
        return True

    def manage_mods(self, selected_version):
        mods_dir = os.path.join(self.mc_dir, "mods")
        nosov_dir = os.path.join(self.mc_dir, "nosovmod")
        os.makedirs(mods_dir, exist_ok=True)
        os.makedirs(nosov_dir, exist_ok=True)

        for fname in os.listdir(mods_dir):
            if fname.endswith(".jar"):
                fpath = os.path.join(mods_dir, fname)
                req = self.get_mod_version_range(fpath)
                if not self.is_compatible(selected_version, req):
                    shutil.move(fpath, os.path.join(nosov_dir, fname))

        for fname in os.listdir(nosov_dir):
            if fname.endswith(".jar"):
                fpath = os.path.join(nosov_dir, fname)
                req = self.get_mod_version_range(fpath)
                if self.is_compatible(selected_version, req):
                    shutil.move(fpath, os.path.join(mods_dir, fname))

    def start(self):
        self.btn.configure(state="disabled", text="ЗАГРУЗКА...")
        threading.Thread(target=self.run, daemon=True).start()
        self.start_log_watcher()

    def start_log_watcher(self):
        def watcher():
            log_file = os.path.join(self.mc_dir, "logs", "latest.log")
            for _ in range(30):
                if os.path.exists(log_file): break
                time.sleep(1)
            
            if not os.path.exists(log_file): return

            try:
                with open(log_file, "r", encoding="utf-8", errors="ignore") as f:
                    f.seek(0, 2) 
                    while True:
                        line = f.readline()
                        if not line:
                            time.sleep(0.1)
                            continue
                        
                        if ("[CHAT]" in line and ("убит" in line or "slain" in line)) or \
                           ("[CHAT]" in line and "damage" in line) or \
                           ("[CHAT]" in line and "health" in line) or \
                           ("[Server thread/INFO]" in line and "joined the game" in line):
                            self.combat_timer = 10
                        
                        if self.combat_timer > 0:
                            self.combat_timer -= 1
            except Exception:
                pass

        threading.Thread(target=watcher, daemon=True).start()

    def run(self):
        mv = [100]
        try:
            u = self.nick.get().strip() or "Player1337"
            r = int(self.ram.get())
            pot = bool(self.potato.get())
            fl = bool(self.full.get())
            selected_version = self.version_menu.get()

            os.makedirs(self.base_dir, exist_ok=True)
            os.makedirs(self.mc_dir, exist_ok=True)

            with open(self.cfg_path, "w", encoding="utf-8") as f:
                json.dump({"username": u, "ram": r, "potato": pot, "full": fl, "version": selected_version, "music": self.music_playing}, f)

            self.after(0, lambda: self.stat.configure(text="Проверка модов..."))
            self.manage_mods(selected_version)

            if pot:
                self.apply_potato()

            build_libs = os.path.join(self.base_dir, "cheat-template-1.21", "build", "libs")
            mods_dir = os.path.join(self.mc_dir, "mods")
            if os.path.isdir(build_libs):
                for fname in os.listdir(build_libs):
                    if fname.endswith(".jar") and "-sources" not in fname and "-dev" not in fname:
                        req = self.get_mod_version_range(os.path.join(build_libs, fname))
                        if self.is_compatible(selected_version, req):
                            shutil.copy(os.path.join(build_libs, fname), os.path.join(mods_dir, fname))
                        break

            cb = {
                "setStatus": lambda t: self.after(0, lambda: self.stat.configure(text=t[:42])),
                "setProgress": lambda p: self.after(0, lambda: self.prog.set(min(1.0, p / max(1, mv[0])))),
                "setMax": lambda m: mv.__setitem__(0, m)
            }

            versions_dir = os.path.join(self.mc_dir, "versions")
            os.makedirs(versions_dir, exist_ok=True)

            def find_installed_fabric(target_version):
                installed = os.listdir(versions_dir)
                for version_name in installed:
                    if version_name.startswith("fabric-loader-") and version_name.endswith("-" + target_version):
                        version_json = os.path.join(versions_dir, version_name, version_name + ".json")
                        if not os.path.isfile(version_json): continue
                        try:
                            with open(version_json, "r", encoding="utf-8") as vf:
                                version_data = json.load(vf)
                            if version_data.get("inheritsFrom") == target_version:
                                return version_name
                        except (OSError, json.JSONDecodeError):
                            continue
                return None

            fid = find_installed_fabric(selected_version)

            if fid is None:
                self.after(0, lambda: self.stat.configure(text=f"Установка Fabric {selected_version}..."))
                mclib.fabric.install_fabric(selected_version, self.mc_dir, callback=cb)
                fid = find_installed_fabric(selected_version)

            if fid is None:
                raise RuntimeError(f"Fabric {selected_version} не найден")

            jvm_args = [
                f"-Xmx{r}G", f"-Xms{min(1, r)}G", "-XX:+UseG1GC",
                "-XX:+ParallelRefProcEnabled", "-XX:MaxGCPauseMillis=50",
                "-XX:+DisableExplicitGC", "-XX:+AlwaysPreTouch",
                "-XX:+UnlockExperimentalVMOptions", "-XX:G1NewSizePercent=20",
                "-XX:G1ReservePercent=20", "-XX:G1HeapRegionSize=32M"
            ]

            opts = {
                "username": u,
                "uuid": str(uuid.uuid3(uuid.NAMESPACE_DNS, f"OfflinePlayer:{u}")),
                "token": "0",
                "jvmArguments": jvm_args
            }

            if fl:
                opts.update({"customResolution": True, "resolutionWidth": "1920", "resolutionHeight": "1080"})

            self.after(0, lambda: (self.prog.set(1.0), self.stat.configure(text=f"Запуск {selected_version}...")))

            subprocess.Popen(mclib.command.get_minecraft_command(fid, self.mc_dir, opts), cwd=self.mc_dir)
            self.after(0, lambda: self.stat.configure(text=f"Игра запущена!"))

        except Exception as e:
            error = str(e)[:100]
            self.after(0, lambda: self.stat.configure(text=f"Ошибка: {error}"))
        finally:
            self.after(0, lambda: self.btn.configure(state="normal", text="ЗАПУСТИТЬ ИГРУ"))

if __name__ == "__main__":
    NexusLauncher().mainloop()