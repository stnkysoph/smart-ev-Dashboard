import tkinter as tk
from PIL import Image, ImageTk
import os
from tkinter import messagebox

BG = "#000000"
CARD = "#1D1C18"
YELLOW = "#F5D34F"
WHITE = "#FFFFFF"
GREEN = "#42D98A"
MUTED = "#A6A6A6"


class VehicleLogPage(tk.Frame):

    def __init__(self, parent, state):
        super().__init__(parent, bg=BG)
        self.state = state
        self.configure(padx=18, pady=12)

        self.build_header()
        self.build_cards()

    def build_header(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", pady=(0, 12))

        tk.Label(
            header,
            text="Vehicle Status & Safety",
            font=("Segoe UI", 18, "bold"),
            bg=BG,
            fg=WHITE
        ).pack(side="left", padx=10)

        tk.Button(
            header,
            text="Refresh",
            bg=BG,
            fg=YELLOW,
            command=self.refresh
        ).pack(side="right")

    def build_cards(self):
        grid = tk.Frame(self, bg=BG)
        grid.pack(fill="both", expand=True)

        grid.columnconfigure((0, 1), weight=1)
        grid.rowconfigure((0, 1), weight=1)

        self.tyre_card = self.create_card(
            grid, "TYRE PRESSURE", 0, 0
        )
        self.door_card = self.create_card(
            grid, "DOOR STATUS", 0, 1
        )
        self.safety_card = self.create_card(
            grid, "SAFETY CHECK & ALERTS", 1, 0
        )
        self.seat_card = self.create_card(
            grid, "SEATBELT STATUS", 1, 1
        )

        self.build_tyres()
        self.build_doors()
        self.build_safety()
        self.build_seatbelts()

    def create_card(self, parent, title, row, column):
        card = tk.Frame(
            parent,
            bg=CARD,
            highlightbackground=YELLOW,
            highlightthickness=2
        )

        card.grid(
            row=row,
            column=column,
            padx=8,
            pady=8,
            sticky="nsew"
        )

        tk.Label(
            card,
            text=title,
            font=("Segoe UI", 13, "bold"),
            bg=CARD,
            fg=WHITE
        ).pack(anchor="w", padx=15, pady=10)

        return card

    def build_tyres(self):
        self.tyre_pressures = {
            "Front Left": self.state.tires[0],
            "Front Right": self.state.tires[1],
            "Rear Left": self.state.tires[2],
            "Rear Right": self.state.tires[3]
        }

        image_path = os.path.join(
            os.path.dirname(__file__),
            "assets",
            "tyre_car.png"
        )

        image = Image.open(image_path)
        image = image.resize((130, 130))
        self.tyre_image = ImageTk.PhotoImage(image)

        tk.Label(
            self.tyre_card,
            image=self.tyre_image,
            bg=CARD
        ).pack(pady=3)

        self.tyre_labels = {}

        for tyre, pressure in self.tyre_pressures.items():
            row = tk.Frame(self.tyre_card, bg=CARD)
            row.pack(fill="x", padx=12, pady=3)

            tk.Label(
                row,
                text=tyre,
                font=("Segoe UI", 10, "bold"),
                bg=CARD,
                fg=WHITE
            ).pack(side="left")

            status = tk.Label(
                row,
                text=f"{pressure} PSI",
                font=("Segoe UI", 10, "bold"),
                bg=CARD,
                fg=GREEN
            )
            status.pack(side="left", padx=8)

            self.tyre_labels[tyre] = status

            tk.Button(
                row,
                text="-",
                width=3,
                command=lambda t=tyre: self.change_pressure(t, -1)
            ).pack(side="right", padx=2)

            tk.Button(
                row,
                text="+",
                width=3,
                command=lambda t=tyre: self.change_pressure(t, 1)
            ).pack(side="right", padx=2)

    def change_pressure(self, tyre, amount):
        self.tyre_pressures[tyre] += amount
        pressure = self.tyre_pressures[tyre]

        tyre_positions = {
            "Front Left": 0,
            "Front Right": 1,
            "Rear Left": 2,
            "Rear Right": 3
        }

        self.state.tires[tyre_positions[tyre]] = pressure
        self.state.save()

        if pressure < 30:
            colour = "#FF5555"
            status = "LOW PRESSURE"
        elif pressure < 32:
            colour = "#F5D34F"
            status = "CHECK PRESSURE"
        else:
            colour = GREEN
            status = "NORMAL"

        self.tyre_labels[tyre].config(
            text=f"{pressure} PSI | {status}",
            fg=colour
        )

    def build_doors(self):
        image_path = os.path.join(
            os.path.dirname(__file__),
            "assets",
            "door_car.png"
        )

        image = Image.open(image_path)
        image = image.resize((130, 130))
        self.door_image = ImageTk.PhotoImage(image)

        tk.Label(
            self.door_card,
            image=self.door_image,
            bg=CARD
        ).pack(pady=3)

        self.door_states = {
            "Driver": False,
            "Passenger": False,
            "Rear Left": False,
            "Rear Right": False
        }

        self.door_labels = {}

        for door in self.door_states:
            row = tk.Frame(self.door_card, bg=CARD)
            row.pack(fill="x", padx=15, pady=3)

            tk.Label(
                row,
                text=door,
                font=("Segoe UI", 10),
                bg=CARD,
                fg=WHITE
            ).pack(side="left")

            status = tk.Label(
                row,
                text="● CLOSED",
                font=("Segoe UI", 9, "bold"),
                bg=CARD,
                fg=GREEN
            )
            status.pack(side="right")

            self.door_labels[door] = status

            tk.Button(
                row,
                text="Toggle",
                font=("Segoe UI", 9),
                bg="#333333",
                fg=WHITE,
                activebackground=YELLOW,
                command=lambda d=door: self.toggle_door(d)
            ).pack(side="right", padx=8)

    def toggle_door(self, door):
        self.door_states[door] = not self.door_states[door]

        if self.door_states[door]:
            self.door_labels[door].config(
                text="● OPEN",
                fg="#FF5555"
            )
        else:
            self.door_labels[door].config(
                text="● CLOSED",
                fg=GREEN
            )

    def build_safety(self):
        self.blind_spot_active = True
        self.auto_ecall_active = True
        self.brake_health = 96

        self.safety_labels = {}

        # Blind Spot Monitor
        row1 = tk.Frame(self.safety_card, bg=CARD)
        row1.pack(fill="x", padx=15, pady=5)

        tk.Label(
            row1,
            text="Blind Spot Monitor",
            bg=CARD,
            fg=WHITE
        ).pack(side="left")

        self.safety_labels["blind"] = tk.Label(
            row1,
            text="ACTIVE",
            bg=CARD,
            fg=GREEN
        )
        self.safety_labels["blind"].pack(side="left", padx=8)

        tk.Button(
            row1,
            text="Toggle",
            command=self.toggle_blind_spot
        ).pack(side="right")

        # Brake Health
        row2 = tk.Frame(self.safety_card, bg=CARD)
        row2.pack(fill="x", padx=15, pady=5)

        tk.Label(
            row2,
            text="Brake Health",
            bg=CARD,
            fg=WHITE
        ).pack(side="left")

        self.safety_labels["brake"] = tk.Label(
            row2,
            text="96%",
            bg=CARD,
            fg=GREEN
        )
        self.safety_labels["brake"].pack(side="left", padx=8)

        tk.Button(
            row2,
            text="-",
            command=lambda: self.change_brake(-1)
        ).pack(side="right")

        # Auto E-Call
        row3 = tk.Frame(self.safety_card, bg=CARD)
        row3.pack(fill="x", padx=15, pady=5)

        tk.Label(
            row3,
            text="Auto E-Call",
            bg=CARD,
            fg=WHITE
        ).pack(side="left")

        self.safety_labels["ecall"] = tk.Label(
            row3,
            text="ON",
            bg=CARD,
            fg=GREEN
        )
        self.safety_labels["ecall"].pack(side="left", padx=8)

        tk.Button(
            row3,
            text="Toggle",
            command=self.toggle_ecall
        ).pack(side="right")

        self.safety_warning = tk.Label(
            self.safety_card,
            text="ALL SYSTEMS NORMAL",
            bg=CARD,
            fg=GREEN,
            font=("Segoe UI", 9, "bold")
        )
        self.safety_warning.pack(pady=8)

    def toggle_blind_spot(self):
        self.blind_spot_active = not self.blind_spot_active

        if self.blind_spot_active:
            self.safety_labels["blind"].config(
                text="ACTIVE", fg=GREEN
            )
        else:
            self.safety_labels["blind"].config(
                text="INACTIVE", fg="#FF5555"
            )

        self.update_safety_warning()

    def toggle_ecall(self):
        self.auto_ecall_active = not self.auto_ecall_active

        if self.auto_ecall_active:
            self.safety_labels["ecall"].config(
                text="ON", fg=GREEN
            )
        else:
            self.safety_labels["ecall"].config(
                text="OFF", fg="#FF5555"
            )

        self.update_safety_warning()

    def change_brake(self, amount):
        self.brake_health = max(
            0, min(100, self.brake_health + amount)
        )

        colour = GREEN if self.brake_health >= 80 else "#FF5555"

        self.safety_labels["brake"].config(
            text=f"{self.brake_health}%",
            fg=colour
        )

        self.update_safety_warning()

    def update_safety_warning(self):
        if not self.blind_spot_active or not self.auto_ecall_active:
            message = "WARNING: SAFETY SYSTEM INACTIVE"
            colour = "#FF5555"
        elif self.brake_health < 80:
            message = "WARNING: BRAKE HEALTH LOW"
            colour = "#FF5555"
        else:
            message = "ALL SYSTEMS NORMAL"
            colour = GREEN

        self.safety_warning.config(
            text=message,
            fg=colour
        )

    def build_seatbelts(self):
        self.seatbelt_states = {
            "Driver": True,
            "Passenger": True
        }

        self.seatbelt_labels = {}

        for person in self.seatbelt_states:
            row = tk.Frame(self.seat_card, bg=CARD)
            row.pack(fill="x", padx=15, pady=7)

            tk.Label(
                row,
                text=person,
                font=("Segoe UI", 12),
                bg=CARD,
                fg=WHITE
            ).pack(side="left")

            status = tk.Label(
                row,
                text="FASTENED",
                font=("Segoe UI", 10, "bold"),
                bg=CARD,
                fg=GREEN
            )
            status.pack(side="left", padx=8)

            self.seatbelt_labels[person] = status

            tk.Button(
                row,
                text="Toggle",
                command=lambda p=person: self.toggle_seatbelt(p)
            ).pack(side="right")

        self.seatbelt_warning = tk.Label(
            self.seat_card,
            text="ALL SEATBELTS FASTENED",
            font=("Segoe UI", 9, "bold"),
            bg=CARD,
            fg=GREEN
        )
        self.seatbelt_warning.pack(pady=10)

        tk.Label(
            self.seat_card,
            text="NEXT SERVICE: 1,200 km",
            font=("Segoe UI", 12, "bold"),
            bg=CARD,
            fg=YELLOW
        ).pack(pady=8)

    def toggle_seatbelt(self, person):
        self.seatbelt_states[person] = not self.seatbelt_states[person]

        if self.seatbelt_states[person]:
            self.seatbelt_labels[person].config(
                text="FASTENED",
                fg=GREEN
            )
        else:
            self.seatbelt_labels[person].config(
                text="UNFASTENED",
                fg="#FF5555"
            )

        self.update_seatbelt_warning()

    def update_seatbelt_warning(self):
        if all(self.seatbelt_states.values()):
            message = "ALL SEATBELTS FASTENED"
            colour = GREEN
        else:
            message = "WARNING: SEATBELT UNFASTENED"
            colour = "#FF5555"

        self.seatbelt_warning.config(
            text=message,
            fg=colour
          )

    def refresh(self):
        pass