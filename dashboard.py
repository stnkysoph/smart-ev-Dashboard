import importlib
import tkinter as tk
from tkinter import messagebox
from ev_state import EVState

# Theme
BG = "#0E1013"
HEADER_BG = "#14171C"
CARD_BG = "#181B20"
INNER_BG = "#101216"
YELLOW = "#F5C518"
YELLOW_HOVER = "#FFE066"
WHITE = "#FFFFFF"
BLACK = "#000000"
MUTED = "#CBD5E1"
ORANGE = "#B45309"
RED_BG = "#3B1212"
RED_LIT = "#EF4444"
RED_BORDER = "#EF4444"
RED_FG = "#F87171"
DARK_BTN = "#1F242B"


class EVDashboardApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pan Borneo EV OS v1.2 — Dashboard")
        self.geometry("1020x760")
        self.minsize(960, 720)
        self.configure(bg=BG)

        # Shared state
        self.state = EVState("Alex")

        self.state.hazards = True
        self.state.audio_muted = False
        self.state.emergency_defog = False

        # Teammate module mapping
        self.module_config = {
            EVState.VEHICLE: ("vehicle_log", "VehicleLogPage"),
            EVState.CLIMATE: ("climate_log", "ClimateLogPage"),
            EVState.NAVIGATION: ("navigation_log", "NavigationLogPage"),
            EVState.ENERGY: ("energy_log", "EnergyLogPage"),
        }

        # Widget references
        self.current_frame = None
        self.defog_emergency_btn = None
        self.hazard_btn = None
        self.mute_btn = None
        self.energy_canvas = None

        self.container = tk.Frame(self, bg=BG)
        self.container.pack(fill="both", expand=True)

        self.show_main_dashboard()

    # ------------------------------------------------------
    # PAGE SWITCHING
    # ------------------------------------------------------
    def _swap_frame(self, new_frame):
        if self.current_frame is not None:
            self.current_frame.pack_forget()
            self.current_frame.destroy()
        self.current_frame = new_frame
        self.current_frame.pack(fill="both", expand=True)

    def show_main_dashboard(self):
        self.state.recalculate_range()
        frame = self._build_main_dashboard()
        self._swap_frame(frame)
        self.refresh_main_ui()

    def open_log_module(self, module_name: str):
        module_file, class_name = self.module_config[module_name]

        try:
            mod = importlib.import_module(module_file)
            target = getattr(mod, class_name, None) or getattr(
                mod, module_file.title().replace("_", "") + "App", None
            )
        except Exception as err:
            messagebox.showerror(
                "Module Loading Error",
                f"Could not load {module_file}.py:\n{err}",
            )

        if target is None:
            self._swap_frame(self._build_blank_log_page(module_name))
            return

        if isinstance(target, type) and issubclass(target, tk.Toplevel):
            win = target(self, self.state)
            self.wait_window(win)
            self.state.save()
            self.show_main_dashboard()
            return

        page_container = tk.Frame(self.container, bg=BG)
        self._build_home_top_bar(page_container, module_name)

        body = tk.Frame(page_container, bg=BG)
        body.pack(fill="both", expand=True)

        try:
            teammate_frame = target(body, self.state)
            teammate_frame.pack(fill="both", expand=True)
            self._swap_frame(page_container)
        except Exception as err:
            page_container.destroy()
            messagebox.showerror(
                module_name,
                f"Failed to load {module_file}.py:\n{err}",
            )

    # ------------------------------------------------------
    # HOME BUTTON (TOP-LEFT)
    # ------------------------------------------------------
    def _create_home_button(self, parent):
        canvas = tk.Canvas(parent, width=38, height=34, bg=BG, highlightthickness=0, cursor="hand2")
        canvas.create_polygon(19, 4, 4, 17, 34, 17, fill=WHITE, outline=WHITE)
        canvas.create_rectangle(8, 16, 30, 30, fill=WHITE, outline=WHITE)
        canvas.create_rectangle(16, 20, 22, 30, fill=BG, outline=BG)
        canvas.bind("<Button-1>", lambda e: self.show_main_dashboard())
        return canvas

    def _build_home_top_bar(self, parent, title_text=""):
        top = tk.Frame(parent, bg=BG)
        top.pack(fill="x", padx=18, pady=(8, 4))

        self._create_home_button(top).pack(side="left")

        if title_text:
            tk.Label(
                top, text=title_text, font=("Segoe UI", 13, "bold"), bg=BG, fg=YELLOW
            ).pack(side="left", padx=14)

        tk.Label(
            top,
            text="14:32 PM  |  23.5 °C  |  🔋  |  👤",
            font=("Segoe UI", 11, "bold"),
            bg=BG,
            fg=WHITE,
        ).pack(side="right")

    # ------------------------------------------------------
    # BLANK LOG PAGE
    # ------------------------------------------------------
    def _build_blank_log_page(self, title_text: str):
        page = tk.Frame(self.container, bg=BG)
        self._build_home_top_bar(page, title_text)

        blank = tk.Frame(page, bg=CARD_BG, highlightbackground=YELLOW, highlightthickness=1)
        blank.pack(fill="both", expand=True, padx=18, pady=(8, 18))
        return page

    # ------------------------------------------------------
    # MAIN DASHBOARD PAGE
    # ------------------------------------------------------
    def _build_main_dashboard(self):
        page = tk.Frame(self.container, bg=BG)

        # --- Top bar with Home icon ---
        top_bar = tk.Frame(page, bg=BG)
        top_bar.pack(fill="x", padx=18, pady=(8, 4))
        self._create_home_button(top_bar).pack(side="left")

        tk.Label(
            top_bar,
            text="14:32 PM  |  23.5 °C  |  🔋  |  👤",
            font=("Segoe UI", 11, "bold"),
            bg=BG,
            fg=WHITE,
        ).pack(side="right")

        # --- OS Header ---
        header = tk.Frame(page, bg=HEADER_BG, highlightbackground="#4B5563", highlightthickness=1)
        header.pack(fill="x", padx=18, pady=(2, 8))

        tk.Label(
            header, text="PAN BORNEO\nEV OS v1.2", font=("Segoe UI", 12, "bold"),
            bg=HEADER_BG, fg=WHITE, justify="left"
        ).pack(side="left", padx=14, pady=8)

        center = tk.Frame(header, bg=HEADER_BG)
        center.pack(side="left", expand=True)
        self.header_route_lbl = tk.Label(
            center, text="KUCHING  →  MIRI | PAN BORNEO HWY",
            font=("Segoe UI", 18, "bold"), bg=HEADER_BG, fg=WHITE
        )
        self.header_route_lbl.pack()
        self.header_sub_lbl = tk.Label(
            center, text="182 km to destination",
            font=("Segoe UI", 11), bg=HEADER_BG, fg=MUTED
        )
        self.header_sub_lbl.pack()

        right = tk.Frame(header, bg=HEADER_BG)
        right.pack(side="right", padx=14)
        tk.Label(
            right, text="14:32\n23.5°C", font=("Segoe UI", 11, "bold"),
            bg=HEADER_BG, fg=WHITE, justify="center"
        ).pack(side="left", padx=10)
        self.header_bat_lbl = tk.Label(
            right, text="45% - 312km\n5G / GPS / Bat Status",
            font=("Segoe UI", 11, "bold"), bg=HEADER_BG, fg=WHITE, justify="center"
        )
        self.header_bat_lbl.pack(side="left", padx=10)

        # --- 2x2 Grid ---
        grid = tk.Frame(page, bg=BG)
        grid.pack(fill="both", expand=True, padx=18, pady=(0, 6))
        grid.columnconfigure((0, 1), weight=1, uniform="cards")
        grid.rowconfigure((0, 1), weight=1, uniform="rows")

        c_vehicle = tk.Frame(grid, bg=CARD_BG, highlightbackground=YELLOW, highlightthickness=2)
        c_vehicle.grid(row=0, column=0, padx=6, pady=6, sticky="nsew")
        self._fill_vehicle_card(c_vehicle)

        c_climate = tk.Frame(grid, bg=CARD_BG, highlightbackground=YELLOW, highlightthickness=2)
        c_climate.grid(row=0, column=1, padx=6, pady=6, sticky="nsew")
        self._fill_climate_card(c_climate)

        c_nav = tk.Frame(grid, bg=CARD_BG, highlightbackground=YELLOW, highlightthickness=2)
        c_nav.grid(row=1, column=0, padx=6, pady=6, sticky="nsew")
        self._fill_navigation_card(c_nav)

        c_energy = tk.Frame(grid, bg=CARD_BG, highlightbackground=YELLOW, highlightthickness=2)
        c_energy.grid(row=1, column=1, padx=6, pady=6, sticky="nsew")
        self._fill_energy_card(c_energy)

        # --- Footer ---
        footer = tk.Frame(page, bg=BG)
        footer.pack(fill="x", padx=18, pady=(2, 10))

        # DEFOG / EMERGENCY TOGGLE BUTTON (Bottom Left)
        self.defog_emergency_btn = tk.Button(
            footer,
            text="DEFOG / EMERGENCY",
            font=("Segoe UI", 10, "bold"),
            bg="#2A2612",
            fg=YELLOW,
            activebackground=YELLOW,
            activeforeground=BLACK,
            relief="solid",
            bd=1,
            highlightthickness=0,
            padx=14,
            pady=6,
            cursor="hand2",
            command=self.toggle_defog_emergency,
        )
        self.defog_emergency_btn.pack(side="left")

        # AUDIO MUTE / UNMUTE BUTTON
        self.mute_btn = tk.Button(
            footer,
            text="🔊 UNMUTE",
            font=("Segoe UI", 10, "bold"),
            bg=DARK_BTN,
            fg=WHITE,
            activebackground="#374151",
            activeforeground=WHITE,
            relief="solid",
            bd=2,
            highlightthickness=0,
            padx=14,
            pady=6,
            cursor="hand2",
            command=self.toggle_mute,
        )
        self.mute_btn.pack(side="right", padx=6)

        # HAZARDS BUTTON
        self.hazard_btn = tk.Button(
            footer,
            text="⚠ ON",
            font=("Segoe UI", 10, "bold"),
            bg=RED_LIT,
            fg=WHITE,
            activebackground="#F87171",
            activeforeground=WHITE,
            relief="raised",
            bd=3,
            highlightthickness=0,
            padx=14,
            pady=6,
            cursor="hand2",
            command=self.toggle_hazards,
        )
        self.hazard_btn.pack(side="right", padx=6)

        return page

    # ------------------------------------------------------
    # CARD HEADERS WITH ">" BUTTON
    # ------------------------------------------------------
    def _make_card_header(self, card, title, on_click):
        hdr = tk.Frame(card, bg=CARD_BG)
        hdr.pack(fill="x", padx=14, pady=(10, 4))

        tk.Label(
            hdr, text=title, font=("Segoe UI", 13, "bold"), bg=CARD_BG, fg=WHITE
        ).pack(side="left")

        btn = tk.Canvas(hdr, width=28, height=28, bg=CARD_BG, highlightthickness=0, cursor="hand2")
        btn.create_oval(2, 2, 26, 26, outline=YELLOW, width=2, fill=CARD_BG)
        btn.create_text(14, 13, text=">", fill=YELLOW, font=("Segoe UI", 12, "bold"))
        btn.bind("<Button-1>", lambda e: on_click())
        btn.pack(side="right")

    def _fill_vehicle_card(self, card):
        self._make_card_header(
            card, "🚗 VEHICLE STATUS & SAFETY",
            lambda: self.open_log_module(EVState.VEHICLE)
        )
        body = tk.Frame(card, bg=CARD_BG)
        body.pack(fill="both", expand=True, padx=14, pady=4)

        radar = tk.Canvas(body, width=170, height=130, bg=INNER_BG, highlightthickness=0)
        radar.pack(side="left", padx=(0, 10))
        radar.create_oval(15, 15, 155, 115, outline="#334155", dash=(3, 2))
        radar.create_oval(35, 30, 135, 100, outline="#334155", dash=(3, 2))
        radar.create_arc(20, 10, 130, 110, start=135, extent=65, fill="#14532D", outline="")
        radar.create_oval(68, 45, 102, 85, fill="#E2E8F0", outline=WHITE, width=2)

        right = tk.Frame(body, bg=CARD_BG)
        right.pack(side="left", fill="both", expand=True)

        self.veh_labels = {}
        for key in ("tires", "rain", "bsm", "brake", "defog"):
            lbl = tk.Label(right, text="", font=("Segoe UI", 10, "bold"), bg=CARD_BG, fg=MUTED, anchor="w")
            lbl.pack(fill="x", pady=1)
            self.veh_labels[key] = lbl

        self.safety_pill = tk.Label(
            right, text="SAFETY CHECK & ALERTS: ALL SYSTEM NORMAL",
            font=("Segoe UI", 9, "bold"), bg=YELLOW, fg=BLACK, padx=6, pady=4
        )
        self.safety_pill.pack(fill="x", pady=(6, 0))

    def _fill_climate_card(self, card):
        self._make_card_header(
            card, "❄ CLIMATE CONTROL",
            lambda: self.open_log_module(EVState.CLIMATE)
        )
        body = tk.Frame(card, bg=CARD_BG)
        body.pack(fill="both", expand=True, padx=14, pady=4)

        left = tk.Frame(body, bg=CARD_BG)
        left.pack(side="left", fill="both", expand=True)
        self.climate_temp_lbl = tk.Label(left, text="23.5°C", font=("Segoe UI", 22, "bold"), bg=CARD_BG, fg=WHITE)
        self.climate_temp_lbl.pack(anchor="w")
        self.climate_fan_lbl = tk.Label(left, text="LEVEL 4 / 6", font=("Segoe UI", 11, "bold"), bg=INNER_BG, fg=YELLOW, padx=10, pady=5)
        self.climate_fan_lbl.pack(fill="x", pady=6)
        self.climate_purifier_lbl = tk.Label(left, text="AIR PURIFIER: ACTIVE (AQI: 12)", font=("Segoe UI", 9, "bold"), bg=INNER_BG, fg=YELLOW, padx=6, pady=4)
        self.climate_purifier_lbl.pack(fill="x", pady=4)

        right = tk.Frame(body, bg=CARD_BG)
        right.pack(side="right", padx=(8, 0))
        self.climate_btns = {}
        for i, (k, text) in enumerate([("front", "FRONT DEFOG"), ("rear", "REAR DEFOG"), ("max", "MAX AC"), ("auto", "AUTO CLIMATE")]):
            b = tk.Label(right, text=text, width=15, height=2, font=("Segoe UI", 8, "bold"), bg="#22262C", fg=WHITE)
            b.grid(row=i // 2, column=i % 2, padx=2, pady=2)
            self.climate_btns[k] = b

    def _fill_navigation_card(self, card):
        self._make_card_header(
            card, "▲ NAVIGATION & RANGE",
            lambda: self.open_log_module(EVState.NAVIGATION)
        )
        body = tk.Frame(card, bg=CARD_BG)
        body.pack(fill="both", expand=True, padx=14, pady=4)

        mp = tk.Canvas(body, width=180, height=130, bg=INNER_BG, highlightthickness=0)
        mp.pack(side="left", padx=(0, 10))
        for x in range(20, 180, 32):
            mp.create_line(x, 0, x - 18, 130, fill="#334155")
        for y in range(18, 130, 26):
            mp.create_line(0, y, 180, y + 8, fill="#334155")
        mp.create_line(10, 110, 105, 50, 170, 18, fill=YELLOW, width=3)
        for px, py in [(45, 82), (100, 48), (155, 25)]:
            mp.create_oval(px - 4, py - 8, px + 4, py, fill=YELLOW, outline="")

        right = tk.Frame(body, bg=CARD_BG)
        right.pack(side="left", fill="both", expand=True)
        self.nav_km_lbl = tk.Label(right, text="182 km", font=("Segoe UI", 20, "bold"), bg=CARD_BG, fg=WHITE, anchor="w")
        self.nav_km_lbl.pack(fill="x")
        tk.Label(right, text="REMAINING", font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=MUTED, anchor="w").pack(fill="x")
        self.nav_eta_lbl = tk.Label(right, text="ETA: 16:45 (2h 13m)", font=("Segoe UI", 10, "bold"), bg=CARD_BG, fg=WHITE, anchor="w")
        self.nav_eta_lbl.pack(fill="x", pady=(4, 0))
        self.nav_advisory_lbl = tk.Label(right, text="Weather Adjust Route: Heavy Rain Advisory", font=("Segoe UI", 8), bg=CARD_BG, fg=YELLOW, anchor="w")
        self.nav_advisory_lbl.pack(fill="x")
        self.nav_rest_lbl = tk.Label(right, text="Serian Rest Area - 12 km", font=("Segoe UI", 10, "bold"), bg=CARD_BG, fg=WHITE, anchor="w")
        self.nav_rest_lbl.pack(fill="x", pady=(4, 4))
        tk.Label(right, text="SEARCH DESTINATION", font=("Segoe UI", 9, "bold"), bg=INNER_BG, fg=WHITE, relief="solid", bd=1, pady=3).pack(fill="x")

    def _fill_energy_card(self, card):
        self._make_card_header(
            card, "⚡ ENERGY & CHARGING",
            lambda: self.open_log_module(EVState.ENERGY)
        )
        body = tk.Frame(card, bg=CARD_BG)
        body.pack(fill="both", expand=True, padx=14, pady=4)

        ring = tk.Canvas(body, width=125, height=125, bg=CARD_BG, highlightthickness=0)
        ring.pack(side="left", padx=(0, 10))
        ring.create_oval(12, 12, 113, 113, outline="#374151", width=10)

        self.energy_canvas = ring
        self.energy_ring_arc = ring.create_arc(12, 12, 113, 113, start=90, extent=-162, style="arc", outline=YELLOW, width=10)
        self.energy_ring_pct = ring.create_text(62, 54, text="45%", fill=WHITE, font=("Segoe UI", 14, "bold"))
        ring.create_text(62, 72, text="BATTERY", fill=MUTED, font=("Segoe UI", 7, "bold"))
        self.energy_ring_km = ring.create_text(62, 90, text="312 km", fill=WHITE, font=("Segoe UI", 9, "bold"))

        right = tk.Frame(body, bg=CARD_BG)
        right.pack(side="left", fill="both", expand=True)
        self.energy_info_lbl = tk.Label(right, text="TEMP: 32°C • HEALTH: 98%", font=("Segoe UI", 10, "bold"), bg=CARD_BG, fg=WHITE, anchor="w")
        self.energy_info_lbl.pack(fill="x")
        self.energy_warn_lbl = tk.Label(right, text="LOW RANGE WARNING:\nCHARGE RECOMMENDED IN 45KM", font=("Segoe UI", 9, "bold"), bg=ORANGE, fg=WHITE, padx=6, pady=5)
        self.energy_warn_lbl.pack(fill="x", pady=4)
        tk.Label(right, text="FIND CHARGING STATIONS\nShell • Tesla • JomCharge • Gentari", font=("Segoe UI", 9, "bold"), bg=YELLOW, fg=BLACK, padx=6, pady=6).pack(fill="x")
        tk.Label(right, text="Consumption: 16.4 kWh/100km", font=("Segoe UI", 8), bg=CARD_BG, fg=MUTED, anchor="w").pack(fill="x", pady=(4, 0))

    # ------------------------------------------------------
    # TOGGLE HANDLERS
    # ------------------------------------------------------
    def toggle_defog_emergency(self):
        self.state.emergency_defog = not self.state.emergency_defog
        self.state.save()
        self.refresh_main_ui()

    def toggle_hazards(self):
        self.state.hazards = not self.state.hazards
        self.state.save()
        self.refresh_main_ui()

    def toggle_mute(self):
        self.state.audio_muted = not self.state.audio_muted
        self.state.save()
        self.refresh_main_ui()

    # ------------------------------------------------------
    # REFRESH UI
    # ------------------------------------------------------
    def refresh_main_ui(self):
        s = self.state
        if not self.winfo_exists() or self.energy_canvas is None:
            return

        self.header_route_lbl.config(text=s.route_text)
        self.header_sub_lbl.config(text=f"{s.remaining_km} km to destination")
        self.header_bat_lbl.config(text=f"{s.battery}% - {s.est_range}km\n5G / GPS / Bat Status")

        tires = " / ".join(str(x) for x in s.tires)
        self.veh_labels["tires"].config(text=f"🛞  {tires} PSI")
        self.veh_labels["rain"].config(text=f"🌧  RAIN MODE: EXTRA TRACTION ({'ON' if s.rain_mode else 'OFF'})")
        self.veh_labels["bsm"].config(text=f"👁  BLIND SPOT MONITOR: {'ACTIVE' if s.blind_spot else 'OFF'}")
        self.veh_labels["brake"].config(text=f"💛  BRAKE HEALTH: {s.brake_health}%")
        self.veh_labels["defog"].config(text=f"❄  AUTO DEFOG: {'ON' if s.auto_defog else 'OFF'}")

        self.climate_temp_lbl.config(text=f"{s.temp:.1f}°C")
        self.climate_fan_lbl.config(text=f"LEVEL {s.fan_level} / 6")
        self.climate_purifier_lbl.config(text=f"AIR PURIFIER: {'ACTIVE' if s.air_purifier else 'OFF'} (AQI: {s.aqi})")
        for k, active in [("front", s.front_defog), ("rear", s.rear_defog), ("max", s.max_ac), ("auto", s.auto_climate)]:
            self.climate_btns[k].config(bg=YELLOW if active else "#22262C", fg=BLACK if active else WHITE)

        self.nav_km_lbl.config(text=f"{s.remaining_km} km")
        self.nav_eta_lbl.config(text=f"ETA: {s.eta}")
        self.nav_advisory_lbl.config(text=f"Weather Adjust Route: {'Heavy Rain Advisory' if s.rain_advisory else 'Clear'}")
        self.nav_rest_lbl.config(text=s.rest_area)

        self.energy_canvas.itemconfig(self.energy_ring_pct, text=f"{s.battery}%")
        self.energy_canvas.itemconfig(self.energy_ring_km, text=f"{s.est_range} km")
        self.energy_canvas.itemconfig(self.energy_ring_arc, extent=-int(3.6 * s.battery))

        self.energy_info_lbl.config(text=f"TEMP: {s.battery_temp}°C • HEALTH: {s.battery_health}%")
        if s.low_range_warning:
            self.energy_warn_lbl.config(text="LOW RANGE WARNING:\nCHARGE RECOMMENDED IN 45KM", bg=ORANGE, fg=WHITE)
        else:
            self.energy_warn_lbl.config(text="BATTERY RANGE: NOMINAL", bg="#14532D", fg="#86EFAC")

        # --- DEFOG / EMERGENCY BUTTON (Bottom Left) ---
        # ON  -> Light up YELLOW + "UNDEFOG / EMERGENCY"
        # OFF -> Dark + "DEFOG / EMERGENCY" (like picture)
        if s.emergency_defog:
            self.defog_emergency_btn.config(
                text="UNDEFOG / EMERGENCY",
                bg=YELLOW,
                fg=BLACK,
                activebackground=YELLOW_HOVER,
                activeforeground=BLACK,
                relief="raised",
                bd=3,
            )
        else:
            self.defog_emergency_btn.config(
                text="DEFOG / EMERGENCY",
                bg="#2A2612",
                fg=YELLOW,
                activebackground=YELLOW,
                activeforeground=BLACK,
                relief="solid",
                bd=1,
            )

        # --- HAZARDS BUTTON (Bottom Right) ---
        # ON  -> Light up RED
        # OFF -> Light up WHITE
        if s.hazards:
            self.hazard_btn.config(
                text="⚠ ON", bg=RED_LIT, fg=WHITE,
                activebackground="#FCA5A5", activeforeground=BLACK,
                relief="raised", bd=3,
            )
        else:
            self.hazard_btn.config(
                text="⚠ OFF", bg=WHITE, fg=BLACK,
                activebackground="#E2E8F0", activeforeground=BLACK,
                relief="solid", bd=2,
            )

        # --- AUDIO BUTTON (Bottom Right) ---
        # MUTE   -> Light up WHITE
        # UNMUTE -> Dark / off like picture
        if s.audio_muted:
            self.mute_btn.config(
                text="🔇 MUTE", bg=WHITE, fg=BLACK,
                activebackground="#E2E8F0", activeforeground=BLACK,
                relief="raised", bd=3,
            )
        else:
            self.mute_btn.config(
                text="🔊 UNMUTE", bg=DARK_BTN, fg=WHITE,
                activebackground="#374151", activeforeground=WHITE,
                relief="solid", bd=2,
            )


if __name__ == "__main__":
    app = EVDashboardApp()
    app.mainloop()
