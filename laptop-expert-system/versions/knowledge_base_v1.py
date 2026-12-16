"""
knowledge_base_v1.py  --  FIRST DRAFT (before testing)
Kept for the testing-and-refinement evidence. The live version is ../knowledge_base.py
"""

CATEGORIES = {
    "1": ("problem_power", "Laptop will not turn on / power problem"),
    "2": ("problem_slow", "Laptop is slow"),
    "3": ("problem_wifi", "Wi-Fi / internet not working"),
    "4": ("problem_overheat", "Laptop is overheating"),
    "5": ("problem_sound", "No sound / audio problem"),
    "6": ("problem_display", "Screen / display problem"),
}

QUESTIONS = {
    "lights_on": "Do any lights come on (power button, keyboard, battery LED) when you press the power button?",
    "fan_spins": "Can you hear the fan or any noise when you press the power button?",
    "charger_led_on": "Is the light on the charger (or charging light on the laptop) on when plugged in?",
    "battery_old": "Is the battery more than 3 years old, or did it hold charge poorly before this happened?",
    "screen_shows_anything": "Does anything at all appear on the screen (logo, text)?",
    "liquid_or_drop": "Has the laptop recently been dropped or had liquid spilled on it?",
    "disk_almost_full": "Is your main drive (C:) almost full (less than ~10% free)?",
    "slow_at_startup": "Is it especially slow just after you turn it on / log in?",
    "many_startup_apps": "Do lots of apps open automatically when you log in?",
    "popups_or_unknown_programs": "Have you noticed pop-ups, unknown programs or browser changes you didn't make?",
    "updates_pending": "Are there Windows or driver updates waiting to install, or has it been months since you updated?",
    "laptop_old": "Is the laptop more than 5 years old?",
    "airplane_mode_on": "Is Airplane mode switched on?",
    "other_devices_cant_connect": "Are OTHER devices (phone, another laptop) also unable to get online on the same Wi-Fi?",
    "wifi_networks_not_listed": "When you open the Wi-Fi list, is it empty or is the Wi-Fi option missing?",
    "connected_no_internet": "Does it say 'Connected' / 'No internet' - connected to Wi-Fi but websites won't load?",
    "laptop_hot": "Does the laptop feel very hot to touch (base or keyboard)?",
    "fan_loud": "Is the fan much louder than usual?",
    "vents_dusty": "Can you see dust in the air vents, or have they never been cleaned?",
    "soft_surface": "Do you often use it on a bed, sofa, cushion or your lap?",
    "heavy_apps": "Are you running demanding software (games, video editing, many browser tabs)?",
    "fan_not_spinning": "Is the laptop hot but the fan completely silent / not spinning?",
    "volume_muted": "Is the volume muted or turned right down?",
    "headphones_connected": "Are headphones or a Bluetooth audio device connected (or recently connected)?",
    "sound_stopped_after_update": "Did the sound stop after a Windows update or driver change?",
    "sound_crackling": "Is there sound, but it is crackling or distorted?",
    "screen_flickering": "Is the screen flickering?",
    "external_monitor_ok": "If you connect an external monitor/TV, does that display look normal?",
    "screen_black": "Is the screen completely black even though the laptop seems to be on?",
    "flicker_when_lid_moved": "Does the picture change or flicker when you move the screen/lid?",
}

RULES = [
    # Power
    {"id": "R1", "if": ["problem_power", ("not", "lights_on")], "then": "faulty_charger", "cf": 0.7},
    {"id": "R2", "if": ["problem_power", "battery_old"], "then": "dead_battery", "cf": 0.7},
    {"id": "R3", "if": ["problem_power", "lights_on", ("not", "screen_shows_anything")], "then": "no_post_fault", "cf": 0.6},
    {"id": "R4", "if": ["problem_power", "liquid_or_drop"], "then": "physical_damage", "cf": 0.85},
    # Slow
    {"id": "R5", "if": ["problem_slow", "disk_almost_full"], "then": "low_disk_space", "cf": 0.8},
    {"id": "R6", "if": ["problem_slow", "many_startup_apps"], "then": "too_many_startup_apps", "cf": 0.75},
    {"id": "R7", "if": ["problem_slow", "popups_or_unknown_programs"], "then": "malware", "cf": 0.8},
    {"id": "R8", "if": ["problem_slow", "updates_pending"], "then": "outdated_software", "cf": 0.6},
    {"id": "R9", "if": ["problem_slow", "laptop_old"], "then": "ageing_hardware", "cf": 0.5},
    # Wi-Fi
    {"id": "R10", "if": ["problem_wifi", "airplane_mode_on"], "then": "airplane_mode", "cf": 0.95},
    {"id": "R11", "if": ["problem_wifi", "other_devices_cant_connect"], "then": "router_or_isp", "cf": 0.85},
    {"id": "R12", "if": ["problem_wifi", "wifi_networks_not_listed"], "then": "network_adapter_driver", "cf": 0.75},
    {"id": "R13", "if": ["problem_wifi", "connected_no_internet"], "then": "ip_dns_config", "cf": 0.6},
    # Overheating
    {"id": "R14", "if": ["problem_overheat", "vents_dusty"], "then": "dust_blocked_vents", "cf": 0.85},
    {"id": "R15", "if": ["problem_overheat", "soft_surface"], "then": "blocked_airflow_surface", "cf": 0.75},
    {"id": "R16", "if": ["problem_overheat", "heavy_apps"], "then": "high_workload", "cf": 0.6},
    {"id": "R17", "if": ["problem_overheat", "fan_not_spinning"], "then": "failed_fan", "cf": 0.85},
    # Sound
    {"id": "R18", "if": ["problem_sound", "volume_muted"], "then": "muted", "cf": 0.95},
    {"id": "R19", "if": ["problem_sound", "headphones_connected"], "then": "wrong_output_device", "cf": 0.8},
    {"id": "R20", "if": ["problem_sound", "sound_stopped_after_update"], "then": "audio_driver", "cf": 0.75},
    {"id": "R21", "if": ["problem_sound", "sound_crackling"], "then": "audio_enhancements", "cf": 0.6},
    # Display
    {"id": "R22", "if": ["problem_display", "screen_flickering"], "then": "graphics_driver", "cf": 0.7},
    {"id": "R23", "if": ["problem_display", "screen_black"], "then": "brightness_or_display_mode", "cf": 0.5},
    {"id": "R24", "if": ["problem_display", "flicker_when_lid_moved"], "then": "loose_display_cable", "cf": 0.8},
]

# Conclusions are identical in v1 and v2, so v1 reuses them.
from knowledge_base import CONCLUSIONS  # noqa: E402
