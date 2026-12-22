import json
from datetime import datetime

DATA_FILE = "ev_data.json"


class EVState:
    VEHICLE = "Vehicle Status & Safety"
    CLIMATE = "Climate Control"
    NAVIGATION = "Navigation & Range"
    ENERGY = "Energy & Charging"

    DAILY_RANGE_TARGET = 700  # 100% range in km

    def __init__(self, driver_name: str = "Alex"):
        self.driver_name = driver_name
        self.vehicle_model = "PAN BORNEO EV OS v1.2"

        # Vehicle Status & Safety
        self.tires = [34, 34, 33, 34]
        self.rain_mode = True
        self.blind_spot = True
        self.brake_health = 96
        self.auto_defog = True

        # Climate Control
        self.temp = 23.5
        self.fan_level = 4
        self.front_defog = True
        self.rear_defog = False
        self.max_ac = False
        self.auto_climate = False
        self.air_purifier = True
        self.aqi = 12

        # Navigation & Range
        self.origin = "KUCHING"
        self.destination = "MIRI"
        self.highway = "PAN BORNEO HWY"
        self.remaining_km = 182
        self.eta = "16:45 (2h 13m)"
        self.rain_advisory = True
        self.rest_area = "Serian Rest Area - 12 km"

        # Energy & Charging
        self.battery = 45
        self.est_range = 312
        self.battery_temp = 32
        self.battery_health = 98
        self.consumption = 16.4

        # Footer controls
        self.emergency_defog = False  # Bottom-left DEFOG / EMERGENCY toggle
        self.hazards = True           # ON = red
        self.audio_muted = False      # False = UNMUTE (dark), True = MUTE (white)

        self.load()

    @property
    def low_range_warning(self) -> bool:
        return self.battery <= 45

    @property
    def route_text(self) -> str:
        return f"{self.origin} -> {self.destination} | {self.highway}"

    def recalculate_range(self):
        self.est_range = int(self.battery / 100 * self.DAILY_RANGE_TARGET)

    def save(self):
        data = {
            "tires": self.tires,
            "rain_mode": self.rain_mode,
            "blind_spot": self.blind_spot,
            "brake_health": self.brake_health,
            "auto_defog": self.auto_defog,
            "temp": self.temp,
            "fan_level": self.fan_level,
            "front_defog": self.front_defog,
            "rear_defog": self.rear_defog,
            "max_ac": self.max_ac,
            "auto_climate": self.auto_climate,
            "air_purifier": self.air_purifier,
            "aqi": self.aqi,
            "remaining_km": self.remaining_km,
            "battery": self.battery,
            "est_range": self.est_range,
            "emergency_defog": self.emergency_defog,
            "hazards": self.hazards,
            "audio_muted": self.audio_muted,
            "updated_at": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        }
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except OSError:
            pass

    def load(self):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return False

        for attr in (
            "tires", "rain_mode", "blind_spot", "brake_health", "auto_defog",
            "temp", "fan_level", "front_defog", "rear_defog", "max_ac",
            "auto_climate", "air_purifier", "aqi", "remaining_km", "battery",
            "est_range", "emergency_defog", "hazards", "audio_muted"
        ):
            if attr in data:
                setattr(self, attr, data[attr])
        return True
