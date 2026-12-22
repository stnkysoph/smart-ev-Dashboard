import tkinter as tk
from tkinter import messagebox
from ev_state import EVState

# Shared theme with dashboard.py
BG = "#0E1013"
CARD_BG = "#181B20"
INNER_BG = "#101216"
YELLOW = "#F5C518"
YELLOW_HOVER = "#FFE066"
WHITE = "#FFFFFF"
BLACK = "#000000"
MUTED = "#CBD5E1"
LIGHT_BTN = "#F2F2F2"


class EnergyLogPage(tk.Frame):
    def __init__(self, parent, state: EVState):
        super().__init__(parent, bg=BG)
        self.state = state
        self._charge_after_id = None

        # Failsafe: ensure new attributes exist even if ev_state.py is old
        if not hasattr(self.state, "charge_limit"):
            self.state.charge_limit = 75
        if not hasattr(self.state, "drive_mode"):
            self.state.drive_mode = "Eco"
        if not hasattr(self.state, "is_charging"):
            self.state.is_charging = False
        if not hasattr(self.state, "charger_name"):
            self.state.charger_name = "Serian DC Fast Charger"
        if not hasattr(self.state, "charger_dist"):
            self.state.charger_dist = 18
        if not hasattr(self.state, "charger_power"):
            self.state.charger_power = 150

        self.state.recalculate_range()

        self._build_ui()
        self.refresh_ui()

    # ------------------------------------------------------
    # UI BUILD
    # ------------------------------------------------------
    def _build_ui(self):
        wrapper = tk.Frame(self, bg=BG)
        wrapper.pack(fill="both", expand=True, padx=18, pady=(4, 16))

        tk.Label(
            wrapper,
            text="Energy & charging",
            font=("Segoe UI", 13, "bold"),
            bg=BG,
            fg=MUTED,
            anchor="w",
        ).pack(fill="x", pady=(0, 8))

        main = tk.Frame(wrapper, bg=BG)
        main.pack(fill="both", expand=True)
        main.columnconfigure(0, weight=58, uniform="cols")
        main.columnconfigure(1, weight=42, uniform="cols")
        main.rowconfigure(0, weight=1)

        # ---------------- LEFT CARD ----------------
        left_card = tk.Frame(
            main,
            bg=CARD_BG,
            highlightbackground=YELLOW,
            highlightthickness=2,
        )
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self._build_left_card(left_card)

        # ---------------- RIGHT COLUMN ----------------
        right_col = tk.Frame(main, bg=BG)
        right_col.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right_col.columnconfigure(0, weight=1)
        right_col.rowconfigure(0, weight=44, uniform="right_rows")
        right_col.rowconfigure(1, weight=56, uniform="right_rows")

        # Top-right: Battery + Simulate Charge
        top_right = tk.Frame(
            right_col,
            bg=CARD_BG,
            highlightbackground=YELLOW,
            highlightthickness=2,
        )
        top_right.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        self._build_battery_card(top_right)

        # Bottom-right: Nearest DC Charger
        bottom_right = tk.Frame(
            right_col,
            bg=CARD_BG,
            highlightbackground=YELLOW,
            highlightthickness=2,
        )
        bottom_right.grid(row=1, column=0, sticky="nsew", pady=(10, 0))
        self._build_charger_card(bottom_right)

    def _build_left_card(self, card):
        inner = tk.Frame(card, bg=CARD_BG)
        inner.pack(fill="both", expand=True, padx=24, pady=20)

        # Title
        tk.Label(
            inner,
            text="Energy & Charging",
            font=("Segoe UI", 20, "bold"),
            bg=CARD_BG,
            fg=WHITE,
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            inner,
            text="Pan Borneo EV Dashboard",
            font=("Segoe UI", 10),
            bg=CARD_BG,
            fg=MUTED,
            anchor="w",
        ).pack(fill="x", pady=(2, 0))

        # Metrics Row
        metrics = tk.Frame(inner, bg=CARD_BG)
        metrics.pack(fill="x", pady=(28, 18))

        left_m = tk.Frame(metrics, bg=CARD_BG)
        left_m.pack(side="left", anchor="w")
        tk.Label(
            left_m,
            text="ESTIMATED RANGE",
            font=("Segoe UI", 10, "bold"),
            bg=CARD_BG,
            fg=MUTED,
            anchor="w",
        ).pack(anchor="w")
        range_row = tk.Frame(left_m, bg=CARD_BG)
        range_row.pack(anchor="w", pady=(4, 0))
        self.range_lbl = tk.Label(
            range_row,
            text="342",
            font=("Segoe UI", 34, "bold"),
            bg=CARD_BG,
            fg=WHITE,
        )
        self.range_lbl.pack(side="left")
        tk.Label(
            range_row,
            text="km",
            font=("Segoe UI", 18, "bold"),
            bg=CARD_BG,
            fg=YELLOW,
        ).pack(side="left", padx=(6, 0), pady=(12, 0))

        right_m = tk.Frame(metrics, bg=CARD_BG)
        right_m.pack(side="right", anchor="w")
        tk.Label(
            right_m,
            text="BATTERY LEVEL",
            font=("Segoe UI", 10, "bold"),
            bg=CARD_BG,
            fg=MUTED,
            anchor="w",
        ).pack(anchor="w")
        self.bat_pct_left = tk.Label(
            right_m,
            text="78 %",
            font=("Segoe UI", 26, "bold"),
            bg=CARD_BG,
            fg=YELLOW,
        )
        self.bat_pct_left.pack(anchor="w", pady=(4, 0))

        # Charge Limit Target
        slider_header = tk.Frame(inner, bg=CARD_BG)
        slider_header.pack(fill="x", pady=(8, 6))
        tk.Label(
            slider_header,
            text="Charge Limit Target",
            font=("Segoe UI", 11, "bold"),
            bg=CARD_BG,
            fg=WHITE,
        ).pack(side="left")
        self.limit_lbl = tk.Label(
            slider_header,
            text="75%",
            font=("Segoe UI", 11, "bold"),
            bg=CARD_BG,
            fg=YELLOW,
        )
        self.limit_lbl.pack(side="right")

        # Custom Slider Canvas
        self.slider_canvas = tk.Canvas(
            inner,
            height=34,
            bg=CARD_BG,
            highlightthickness=0,
            cursor="hand2",
        )
        self.slider_canvas.pack(fill="x")
        self.slider_canvas.bind("<Button-1>", self._on_slider_click)
        self.slider_canvas.bind("<B1-Motion>", self._on_slider_click)
        self.slider_canvas.bind("<Configure>", lambda e: self._draw_slider())

        labels_row = tk.Frame(inner, bg=CARD_BG)
        labels_row.pack(fill="x", pady=(2, 18))
        tk.Label(labels_row, text="50%", font=("Segoe UI", 8, "bold"), bg=CARD_BG, fg=MUTED).pack(side="left")
        tk.Label(labels_row, text="80% Daily", font=("Segoe UI", 8, "bold"), bg=CARD_BG, fg=MUTED).pack()
        tk.Label(labels_row, text="100%", font=("Segoe UI", 8, "bold"), bg=CARD_BG, fg=MUTED).pack(side="right")

        # Drive Mode Buttons
        modes = tk.Frame(inner, bg=CARD_BG)
        modes.pack(fill="x", side="bottom")

        self.mode_btns = {}
        for mode in ("Eco", "Normal", "Regen"):
            btn = tk.Button(
                modes,
                text=mode,
                font=("Segoe UI", 11, "bold"),
                relief="flat",
                bd=0,
                pady=10,
                cursor="hand2",
                command=lambda m=mode: self._set_mode(m),
            )
            btn.pack(side="left", fill="x", expand=True, padx=4)
            self.mode_btns[mode] = btn

    def _build_battery_card(self, card):
        inner = tk.Frame(card, bg=CARD_BG)
        inner.pack(fill="both", expand=True, padx=22, pady=16)

        # Vertical Battery Canvas
        self.battery_canvas = tk.Canvas(
            inner, width=64, height=120, bg=CARD_BG, highlightthickness=0
        )
        self.battery_canvas.pack(side="left", padx=(0, 22))

        # Right info
        info = tk.Frame(inner, bg=CARD_BG)
        info.pack(side="left", fill="both", expand=True)

        self.bat_pct_right = tk.Label(
            info,
            text="78%",
            font=("Segoe UI", 30, "bold"),
            bg=CARD_BG,
            fg=WHITE,
            anchor="w",
        )
        self.bat_pct_right.pack(anchor="w")

        self.bat_status_lbl = tk.Label(
            info,
            text="Ready",
            font=("Segoe UI", 10, "bold"),
            bg=CARD_BG,
            fg=MUTED,
            anchor="w",
        )
        self.bat_status_lbl.pack(anchor="w", pady=(2, 10))

        self.sim_btn = tk.Button(
            info,
            text="Simulate Charge",
            font=("Segoe UI", 10, "bold"),
            bg=INNER_BG,
            fg=YELLOW,
            activebackground=YELLOW,
            activeforeground=BLACK,
            relief="solid",
            bd=2,
            highlightbackground=YELLOW,
            padx=14,
            pady=6,
            cursor="hand2",
            command=self._toggle_charge,
        )
        self.sim_btn.pack(anchor="w")

    def _build_charger_card(self, card):
        inner = tk.Frame(card, bg=CARD_BG)
        inner.pack(fill="both", expand=True, padx=22, pady=16)

        tk.Label(
            inner,
            text="NEAREST HIGH-SPEED DC CHARGER",
            font=("Segoe UI", 9, "bold"),
            bg=CARD_BG,
            fg=YELLOW,
            anchor="w",
        ).pack(fill="x")

        self.charger_name_lbl = tk.Label(
            inner,
            text="Serian DC Fast\nCharger",
            font=("Segoe UI", 18, "bold"),
            bg=CARD_BG,
            fg=WHITE,
            justify="left",
            anchor="w",
        )
        self.charger_name_lbl.pack(fill="x", pady=(8, 4))

        self.charger_meta_lbl = tk.Label(
            inner,
            text="18 km  •  150 kW",
            font=("Segoe UI", 10, "bold"),
            bg=CARD_BG,
            fg=MUTED,
            anchor="w",
        )
        self.charger_meta_lbl.pack(fill="x")

        self.nav_btn = tk.Button(
            inner,
            text="Navigate",
            font=("Segoe UI", 11, "bold"),
            bg=YELLOW,
            fg=BLACK,
            activebackground=YELLOW_HOVER,
            activeforeground=BLACK,
            relief="flat",
            bd=0,
            pady=10,
            cursor="hand2",
            command=self._on_navigate,
        )
        self.nav_btn.pack(fill="x", side="bottom", pady=(12, 0))

    # ------------------------------------------------------
    # SLIDER
    # ------------------------------------------------------
    def _draw_slider(self):
        c = self.slider_canvas
        c.delete("all")
        w = max(c.winfo_width(), 200)
        h = 34
        track_y = h // 2
        pad = 12

        # Track
        c.create_line(pad, track_y, w - pad, track_y, fill="#3F3F46", width=6, capstyle="round")

        # Thumb position (50..100)
        limit = max(50, min(100, self.state.charge_limit))
        ratio = (limit - 50) / 50.0
        thumb_x = pad + ratio * (w - 2 * pad)

        # Active track fill (optional subtle gold)
        c.create_line(pad, track_y, thumb_x, track_y, fill=YELLOW, width=6, capstyle="round")

        # Thumb
        r = 11
        c.create_oval(
            thumb_x - r, track_y - r, thumb_x + r, track_y + r,
            fill=YELLOW, outline="#1A1A1A", width=2
        )

    def _on_slider_click(self, event):
        w = max(self.slider_canvas.winfo_width(), 200)
        pad = 12
        ratio = (event.x - pad) / max(1, (w - 2 * pad))
        ratio = max(0.0, min(1.0, ratio))
        val = 50 + round(ratio * 50 / 5) * 5
        self.state.charge_limit = int(val)
        self.state.save()
        self.refresh_ui()

    # ------------------------------------------------------
    # ACTIONS
    # ------------------------------------------------------
    def _set_mode(self, mode):
        self.state.drive_mode = mode
        self.state.recalculate_range()
        self.state.save()
        self.refresh_ui()

    def _toggle_charge(self):
        self.state.is_charging = not self.state.is_charging
        self.state.save()
        self.refresh_ui()
        if self.state.is_charging:
            self._charge_tick()

    def _charge_tick(self):
        if not self.winfo_exists():
            return
        if not self.state.is_charging:
            return
        if self.state.battery >= 100:
            self.state.battery = 100
            self.state.is_charging = False
            self.state.recalculate_range()
            self.state.save()
            self.refresh_ui()
            return

        self.state.battery = min(100, self.state.battery + 2)
        self.state.recalculate_range()
        self.state.save()
        self.refresh_ui()
        self._charge_after_id = self.after(350, self._charge_tick)

    def _on_navigate(self):
        self.state.destination = "SERIAN DC FAST CHARGER"
        self.state.remaining_km = self.state.charger_dist
        self.state.rest_area = f"{self.state.charger_name} - {self.state.charger_dist} km"
        self.state.save()
        messagebox.showinfo(
            "Navigation",
            f"Routing to {self.state.charger_name}\n"
            f"{self.state.charger_dist} km • {self.state.charger_power} kW DC Fast"
        )

    # ------------------------------------------------------
    # REFRESH UI
    # ------------------------------------------------------
    def _draw_battery_icon(self, pct: int):
        c = self.battery_canvas
        c.delete("all")

        # Cap
        c.create_rectangle(22, 4, 42, 14, fill="#E5E7EB", outline="")
        # Shell
        c.create_rectangle(10, 14, 54, 116, outline="#E5E7EB", width=3, fill="#0D0E10")

        # Fill
        inner_top = 22
        inner_bottom = 108
        inner_height = inner_bottom - inner_top
        fill_h = int(inner_height * (pct / 100.0))
        y0 = inner_bottom - fill_h
        if fill_h > 0:
            c.create_rectangle(16, y0, 48, inner_bottom, fill=YELLOW, outline="")

    def refresh_ui(self):
        s = self.state
        s.recalculate_range()

        # Left metrics
        self.range_lbl.config(text=str(s.est_range))
        self.bat_pct_left.config(text=f"{s.battery} %")
        self.limit_lbl.config(text=f"{s.charge_limit}%")
        self._draw_slider()

        # Drive modes
        for mode, btn in self.mode_btns.items():
            if s.drive_mode == mode:
                btn.config(bg=YELLOW, fg=BLACK)
            else:
                btn.config(bg=LIGHT_BTN, fg="#1F2937")

        # Top right battery
        self.bat_pct_right.config(text=f"{s.battery}%")
        if s.battery >= 100:
            status = "Fully Charged"
        elif s.is_charging:
            status = "Charging..."
        else:
            status = "Ready"
        self.bat_status_lbl.config(text=status)
        self._draw_battery_icon(s.battery)

        if s.is_charging:
            self.sim_btn.config(text="Stop Charging", bg=YELLOW, fg=BLACK)
        else:
            self.sim_btn.config(text="Simulate Charge", bg=INNER_BG, fg=YELLOW)

        # Bottom right charger
        self.charger_name_lbl.config(text=s.charger_name.replace("Serian DC Fast Charger", "Serian DC Fast\nCharger"))
        self.charger_meta_lbl.config(text=f"{s.charger_dist} km  •  {s.charger_power} kW")

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Energy & Charging — Preview")
    root.geometry("1020x760")
    root.configure(bg=BG)

    state = EVState("Alex")
    page = EnergyLogPage(root, state)
    page.pack(fill="both", expand=True)

    root.mainloop()
