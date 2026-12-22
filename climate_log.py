import tkinter as tk
from ev_state import EVState

# ==========================================
# SMART EV DASHBOARD - CLIMATE CONTROL PAGE
# ==========================================

BG = "#06111B"
PANEL = "#07131F"
YELLOW = "#FFC400"
WHITE = "#F2F2F2"
GREY = "#89939E"
DARK = "#34414E"
RED = "#E94B45"
BLUE = "#416FAE"


class ClimateLogPage(tk.Frame):
    def __init__(self, parent, state: EVState):
        super().__init__(parent, bg=BG)
        self.state = state

        # Local UI state seeded from shared EVState
        self.temperature = int(round(state.temp))
        self.fan_speed = max(1, min(5, state.fan_level))
        self.fan_auto = False
        self.ac_on = True
        self.recirculation_on = True
        self.sync_on = True
        self.airflow = "Face"
        self.front_defogger_on = state.front_defog
        self.rear_defogger_on = state.rear_defog
        self.auto_climate_on = state.auto_climate

        self._build_ui()
        self._sync_widgets_from_state()

    # ==========================================
    # UI BUILD
    # ==========================================
    def _build_ui(self):
        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True, padx=20, pady=15)

        main.grid_columnconfigure(0, weight=3)
        main.grid_columnconfigure(1, weight=7)
        main.grid_rowconfigure(0, weight=1)

        # ---------- LEFT PANEL ----------
        left = tk.Frame(main, bg=PANEL, highlightbackground=YELLOW, highlightthickness=2)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.temp_label = tk.Label(left, text=f"{self.temperature}°",
                                   font=("Arial", 65), fg=WHITE, bg=PANEL)
        self.temp_label.pack(pady=(35, 0))

        auto_sync = tk.Frame(left, bg=PANEL)
        auto_sync.pack()

        self._make_button(auto_sync, "AUTO", self.auto_climate,
                          fg=YELLOW, size=12).pack(side="left")
        self.sync_button = self._make_button(auto_sync, "SYNC ON", self.toggle_sync,
                                             fg=YELLOW, size=12)
        self.sync_button.pack(side="left")

        temp_controls = tk.Frame(left, bg=PANEL)
        temp_controls.pack(fill="x", padx=25, pady=15)

        self._make_button(temp_controls, "−", self.decrease_temperature,
                          size=30).pack(side="left", expand=True)
        tk.Label(temp_controls, text="│", fg=DARK, bg=PANEL).pack(side="left")
        self._make_button(temp_controls, "+", self.increase_temperature,
                          size=30).pack(side="right", expand=True)

        tk.Frame(left, bg=DARK, height=2).pack(fill="x", padx=25, pady=10)

        tk.Label(left, text="FAN SPEED", font=("Arial", 14),
                 fg=WHITE, bg=PANEL).pack(anchor="w", padx=25)

        fan_select = tk.Frame(left, bg=PANEL)
        fan_select.pack(fill="x", padx=10, pady=10)

        self._make_button(fan_select, "AUTO", self.select_auto_fan,
                          fg=YELLOW).pack(side="left", expand=True)
        tk.Label(fan_select, text="✿", font=("Arial", 17),
                 fg=WHITE, bg=PANEL).pack(side="left")

        self.fan_buttons = []
        for i in range(1, 6):
            btn = self._make_button(fan_select, str(i),
                                    lambda x=i: self.select_fan(x))
            btn.pack(side="left", expand=True)
            self.fan_buttons.append(btn)

        fan_display = tk.Canvas(left, width=230, height=220,
                                bg=PANEL, highlightthickness=0)
        fan_display.pack(pady=15)
        fan_display.create_arc(10, 10, 220, 220, start=125, extent=110,
                               style="arc", outline=RED, width=9)
        fan_display.create_arc(10, 10, 220, 220, start=305, extent=110,
                               style="arc", outline=BLUE, width=9)
        fan_display.create_oval(38, 38, 192, 192, fill=WHITE, outline=WHITE)
        fan_display.create_text(115, 115, text="✿",
                                font=("Arial", 55), fill=BG)

        self.fan_status = tk.Label(left, text="MEDIUM",
                                   font=("Arial", 15, "bold"),
                                   fg=YELLOW, bg=PANEL)
        self.fan_status.pack(pady=5)

        # ---------- RIGHT SIDE ----------
        right = tk.Frame(main, bg=BG)
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)

        top_panel = tk.Frame(right, bg=PANEL,
                             highlightbackground=YELLOW, highlightthickness=2)
        top_panel.grid(row=0, column=0, sticky="nsew", pady=(0, 10))

        # Airflow
        airflow_frame = tk.Frame(top_panel, bg=PANEL)
        airflow_frame.pack(side="left", fill="both", expand=True, padx=15, pady=20)

        tk.Label(airflow_frame, text="AIRFLOW DIRECTION",
                 font=("Arial", 14), fg=WHITE, bg=PANEL).pack(anchor="w", pady=15)

        airflow_row = tk.Frame(airflow_frame, bg=PANEL)
        airflow_row.pack(fill="x", expand=True)

        airflow_options = [
            ("➜", "Face"), ("↓", "Feet"),
            ("↕", "Face + Feet"), ("♧", "Windshield"),
        ]
        self.airflow_buttons = {}
        for symbol, name in airflow_options:
            option = tk.Frame(airflow_row, bg=PANEL)
            option.pack(side="left", expand=True)
            btn = self._make_button(option, symbol,
                                    lambda n=name: self.select_airflow(n),
                                    fg=YELLOW if name == "Face" else WHITE,
                                    size=25)
            btn.pack()
            tk.Label(option, text=name, font=("Arial", 10),
                     fg=WHITE, bg=PANEL).pack(pady=10)
            self.airflow_buttons[name] = btn

        tk.Frame(top_panel, bg=DARK, width=2).pack(side="left", fill="y", pady=25)

        # Fan bars & switches
        control_frame = tk.Frame(top_panel, bg=PANEL)
        control_frame.pack(side="left", fill="both", expand=True, padx=20, pady=20)

        tk.Label(control_frame, text="FAN SPEED", font=("Arial", 14),
                 fg=WHITE, bg=PANEL).pack(anchor="w")

        bar_frame = tk.Frame(control_frame, bg=PANEL)
        bar_frame.pack(fill="x", pady=15)
        self.fan_bars = []
        for height in [25, 40, 55, 70, 85]:
            bar = tk.Frame(bar_frame, width=25, height=height, bg=DARK)
            bar.pack(side="left", expand=True, anchor="s")
            bar.pack_propagate(False)
            self.fan_bars.append(bar)

        ac_row = tk.Frame(control_frame, bg=PANEL)
        ac_row.pack(fill="x", pady=12)
        tk.Label(ac_row, text="❄  A/C", font=("Arial", 13),
                 fg=WHITE, bg=PANEL).pack(side="left")
        self.ac_button = tk.Button(ac_row, text="ON", command=self.toggle_ac,
                                   font=("Arial", 11, "bold"), fg=BG, bg=YELLOW,
                                   width=7, bd=0, cursor="hand2")
        self.ac_button.pack(side="right")

        recirc_row = tk.Frame(control_frame, bg=PANEL)
        recirc_row.pack(fill="x", pady=12)
        tk.Label(recirc_row, text="RECIRCULATION", font=("Arial", 11),
                 fg=WHITE, bg=PANEL).pack(side="left")
        self.recirc_button = tk.Button(recirc_row, text="ON",
                                       command=self.toggle_recirculation,
                                       font=("Arial", 11, "bold"), fg=BG, bg=YELLOW,
                                       width=7, bd=0, cursor="hand2")
        self.recirc_button.pack(side="right")

        # Presets
        preset_panel = tk.Frame(right, bg=PANEL,
                                highlightbackground=YELLOW, highlightthickness=2)
        preset_panel.grid(row=1, column=0, sticky="nsew")

        tk.Label(preset_panel, text="QUICK CLIMATE PRESETS",
                 font=("Arial", 14), fg=WHITE, bg=PANEL).pack(anchor="w", padx=20, pady=15)

        preset_container = tk.Frame(preset_panel, bg=PANEL)
        preset_container.pack(fill="both", expand=True, padx=10, pady=5)

        self.front_button = self._make_button(
            preset_container,
            "♧\n\nFRONT DEFOGGER\n\nClear windshield",
            self.front_defogger, size=11)
        self.front_button.pack(side="left", fill="both", expand=True, padx=5)

        self.rear_button = self._make_button(
            preset_container,
            "♧\n\nREAR DEFOGGER\n\nClear rear window",
            self.rear_defogger, size=11)
        self.rear_button.pack(side="left", fill="both", expand=True, padx=5)

        self.auto_button = self._make_button(
            preset_container,
            "A\n\nAUTO\n\nAutomatic climate",
            self.auto_climate, size=11)
        self.auto_button.pack(side="left", fill="both", expand=True, padx=5)

        self.max_button = self._make_button(
            preset_container,
            "❄\n\nMAX A/C\n\nCool the cabin",
            self.max_ac, fg=BLUE, size=11)
        self.max_button.pack(side="left", fill="both", expand=True, padx=5)

        self.status_label = tk.Label(self, text="Climate control ready",
                                     font=("Arial", 10), fg=GREY, bg=BG)
        self.status_label.pack(pady=5)

    # ==========================================
    # HELPERS
    # ==========================================
    def _make_button(self, parent, text, command, fg=WHITE, bg=PANEL, size=12):
        return tk.Button(parent, text=text, command=command,
                         fg=fg, bg=bg, activeforeground=YELLOW,
                         activebackground=DARK, font=("Arial", size),
                         bd=0, cursor="hand2")

    def show_status(self, message):
        self.status_label.config(text=message)

    def _sync_widgets_from_state(self):
        self.temperature = int(round(self.state.temp))
        self.fan_speed = max(1, min(5, self.state.fan_level))
        self.front_defogger_on = self.state.front_defog
        self.rear_defogger_on = self.state.rear_defog
        self.auto_climate_on = self.state.auto_climate

        self._update_temperature()
        self._update_fan()
        self._refresh_toggle_buttons()

    def _refresh_toggle_buttons(self):
        if self.ac_on:
            self.ac_button.config(text="ON", bg=YELLOW, fg=BG)
        else:
            self.ac_button.config(text="OFF", bg=DARK, fg=WHITE)

        if self.recirculation_on:
            self.recirc_button.config(text="ON", bg=YELLOW, fg=BG)
        else:
            self.recirc_button.config(text="OFF", bg=DARK, fg=WHITE)

        self.front_button.config(fg=YELLOW if self.front_defogger_on else WHITE)
        self.rear_button.config(fg=YELLOW if self.rear_defogger_on else WHITE)
        self.auto_button.config(fg=YELLOW if self.auto_climate_on else WHITE)

        if self.sync_on:
            self.sync_button.config(text="SYNC ON", fg=YELLOW)
        else:
            self.sync_button.config(text="SYNC OFF", fg=GREY)

    def _commit_to_state(self):
        self.state.temp = float(self.temperature)
        self.state.fan_level = int(self.fan_speed)
        self.state.front_defog = self.front_defogger_on
        self.state.rear_defog = self.rear_defogger_on
        self.state.auto_climate = self.auto_climate_on
        self.state.save()

    # ==========================================
    # TEMPERATURE
    # ==========================================
    def _update_temperature(self):
        self.temp_label.config(text=f"{self.temperature}°")

    def increase_temperature(self):
        if self.temperature < 30:
            self.temperature += 1
            self._update_temperature()
            self._commit_to_state()
            self.show_status(f"Temperature increased to {self.temperature} degrees")
        else:
            self.show_status("Maximum temperature reached")

    def decrease_temperature(self):
        if self.temperature > 16:
            self.temperature -= 1
            self._update_temperature()
            self._commit_to_state()
            self.show_status(f"Temperature decreased to {self.temperature} degrees")
        else:
            self.show_status("Minimum temperature reached")

    # ==========================================
    # FAN SPEED
    # ==========================================
    def _update_fan(self):
        for i, bar in enumerate(self.fan_bars):
            bar.config(bg=YELLOW if i < self.fan_speed else DARK)
        for i, button in enumerate(self.fan_buttons):
            if not self.fan_auto and i + 1 == self.fan_speed:
                button.config(fg=YELLOW)
            else:
                button.config(fg=WHITE)
        if self.fan_auto:
            self.fan_status.config(text="AUTO")
        else:
            labels = ["LOW", "LOW-MEDIUM", "MEDIUM", "HIGH", "MAXIMUM"]
            self.fan_status.config(text=labels[self.fan_speed - 1])

    def select_fan(self, speed):
        self.fan_speed = speed
        self.fan_auto = False
        self._update_fan()
        self._commit_to_state()
        self.show_status(f"Fan speed set to level {speed}")

    def select_auto_fan(self):
        self.fan_auto = True
        self._update_fan()
        self.show_status("Automatic fan speed activated")

    # ==========================================
    # AIRFLOW
    # ==========================================
    def select_airflow(self, mode):
        self.airflow = mode
        for name, button in self.airflow_buttons.items():
            button.config(fg=YELLOW if name == mode else WHITE)
        self.show_status(f"Airflow direction: {mode}")

    # ==========================================
    # TOGGLES
    # ==========================================
    def toggle_ac(self):
        self.ac_on = not self.ac_on
        self._refresh_toggle_buttons()
        self.show_status("Air conditioning switched " + ("ON" if self.ac_on else "OFF"))

    def toggle_recirculation(self):
        self.recirculation_on = not self.recirculation_on
        self._refresh_toggle_buttons()
        self.show_status("Air recirculation switched " + ("ON" if self.recirculation_on else "OFF"))

    def toggle_sync(self):
        self.sync_on = not self.sync_on
        self._refresh_toggle_buttons()
        self.show_status("Temperature synchronization " + ("ON" if self.sync_on else "OFF"))

    # ==========================================
    # DEFOGGERS
    # ==========================================
    def front_defogger(self):
        self.front_defogger_on = not self.front_defogger_on
        if self.front_defogger_on:
            self.rear_defogger_on = False
            self.select_airflow("Windshield")
            self.select_fan(5)
        self._refresh_toggle_buttons()
        self._commit_to_state()
        self.show_status("Front defogger " + ("activated" if self.front_defogger_on else "deactivated"))

    def rear_defogger(self):
        self.rear_defogger_on = not self.rear_defogger_on
        self._refresh_toggle_buttons()
        self._commit_to_state()
        self.show_status("Rear defogger " + ("activated" if self.rear_defogger_on else "deactivated"))

    # ==========================================
    # PRESETS
    # ==========================================
    def auto_climate(self):
        self.auto_climate_on = not self.auto_climate_on
        if self.auto_climate_on:
            self.temperature = 21
            self._update_temperature()
            self.select_auto_fan()
            self.select_airflow("Face")
        self._refresh_toggle_buttons()
        self._commit_to_state()
        self.show_status("Automatic climate control " + ("activated" if self.auto_climate_on else "deactivated"))

    def max_ac(self):
        self.temperature = 16
        self._update_temperature()
        if not self.ac_on:
            self.toggle_ac()
        self.select_fan(5)
        self.state.max_ac = True
        self._commit_to_state()
        self.show_status("Maximum A/C activated")
