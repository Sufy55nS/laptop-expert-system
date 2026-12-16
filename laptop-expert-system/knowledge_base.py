"""
knowledge_base.py
-----------------
The KNOWLEDGE BASE for the Laptop Troubleshooting Expert System (version 2,
after testing and refinement).

It contains only domain knowledge, stored as data:
  * CATEGORIES  -- the six problem areas the system covers
  * QUESTIONS   -- facts the system may ask the user about
  * RULES       -- production rules: IF conditions THEN conclusion (with a CF)
  * CONCLUSIONS -- each diagnosis, the advice to give, and its source
  * SOURCES     -- where the knowledge came from (knowledge acquisition)

A condition is either a fact name, e.g. "fan_loud", or a negated fact,
e.g. ("not", "lights_on"). Conclusions that are not in CONCLUSIONS are
intermediate facts used by other rules (rule chaining).
"""

CATEGORIES = {
    "1": ("problem_power", "Laptop will not turn on / power problem"),
    "2": ("problem_slow", "Laptop is slow"),
    "3": ("problem_wifi", "Wi-Fi / internet not working"),
    "4": ("problem_overheat", "Laptop is overheating / fan noise"),
    "5": ("problem_sound", "No sound / audio problem"),
    "6": ("problem_display", "Screen / display problem"),
}

QUESTIONS = {
    # power
    "lights_on": "Do any lights come on (power button, keyboard, battery LED) when you press the power button?",
    "fan_spins": "Can you hear the fan or any noise when you press the power button?",
    "charger_led_on": "Is the light on the charger (or the charging light on the laptop) on when plugged in?",
    "battery_old": "Is the battery more than 3 years old, or was it holding charge poorly before this happened?",
    "screen_shows_anything": "Does anything at all appear on the screen (manufacturer logo, text)?",
    "liquid_or_drop": "Has the laptop recently been dropped or had liquid spilled on it?",
    # slow
    "disk_almost_full": "Is your main drive (C:) almost full (less than about 10% free)?",
    "slow_at_startup": "Is it especially slow just after you turn it on or log in?",
    "many_startup_apps": "Do lots of apps open automatically when you log in?",
    "popups_or_unknown_programs": "Have you noticed pop-ups, unknown programs or browser changes you didn't make?",
    "updates_pending": "Are Windows or driver updates waiting to install, or has it been months since you updated?",
    "laptop_old": "Is the laptop more than 5 years old?",
    # wifi
    "airplane_mode_on": "Is Airplane mode switched on?",
    "other_devices_cant_connect": "Are OTHER devices (phone, another laptop) also unable to get online on the same Wi-Fi?",
    "wifi_networks_not_listed": "When you open the Wi-Fi list, is it empty or is the Wi-Fi option missing?",
    "connected_no_internet": "Does it show as connected to Wi-Fi, but websites won't load ('No internet')?",
    # overheating (also used by 'slow')
    "laptop_hot": "Does the laptop feel very hot to touch (base or keyboard)?",
    "fan_loud": "Is the fan much louder than usual?",
    "vents_dusty": "Can you see dust in the air vents, or have they never been cleaned?",
    "soft_surface": "Do you often use it on a bed, sofa, cushion or your lap?",
    "heavy_apps": "Are you running demanding software (games, video editing, many browser tabs)?",
    "fan_not_spinning": "Is the laptop hot but the fan completely silent / not spinning?",
    # sound
    "volume_muted": "Is the volume muted or turned right down?",
    "headphones_connected": "Are headphones or a Bluetooth audio device connected (or recently connected)?",
    "sound_stopped_after_update": "Did the sound stop after a Windows update or driver change?",
    "sound_crackling": "Is there sound, but it is crackling or distorted?",
    # display
    "screen_flickering": "Is the screen flickering?",
    "external_monitor_ok": "If you connect an external monitor/TV, does that display look normal?",
    "screen_black": "Is the screen completely black even though the laptop seems to be on?",
    "flicker_when_lid_moved": "Does the picture change or flicker when you move the screen/lid?",
}

RULES = [
    # ======================= POWER =======================
    # Safety first: physical damage is checked before anything else.
    {"id": "R1", "if": ["problem_power", "liquid_or_drop"], "then": "physical_damage", "cf": 0.9,
     "note": "Damage must be ruled out first - continuing to power a wet/damaged laptop can make it worse."},
    # Intermediate fact: no sign of life at all (rule chaining).
    {"id": "R2", "if": ["problem_power", ("not", "lights_on"), ("not", "fan_spins")], "then": "no_power_signs", "cf": 0.9,
     "note": "Dell separates 'no power' (no lights, no fan) from 'no POST' (lights on, no picture)."},
    {"id": "R3", "if": ["no_power_signs", ("not", "charger_led_on")], "then": "faulty_charger", "cf": 0.8,
     "note": "If the adapter's own light is off, power isn't reaching the laptop."},
    {"id": "R4", "if": ["no_power_signs", "charger_led_on", "battery_old"], "then": "dead_battery", "cf": 0.75,
     "note": "Charger works, so an old/failing battery becomes the likely cause."},
    {"id": "R5", "if": ["no_power_signs", "charger_led_on", ("not", "battery_old")], "then": "power_reset_needed", "cf": 0.6,
     "note": "Charger and battery look fine, so a residual-power / RTC reset is the next step."},
    {"id": "R6", "if": ["problem_power", "lights_on", ("not", "screen_shows_anything")], "then": "no_post_fault", "cf": 0.6,
     "note": "Lights but no picture means it has power but isn't completing the power-on self-test."},

    # ======================= SLOW =======================
    {"id": "R7", "if": ["problem_slow", "disk_almost_full"], "then": "low_disk_space", "cf": 0.8,
     "note": "Low storage is one of Microsoft's main causes of slow performance."},
    {"id": "R8", "if": ["problem_slow", "slow_at_startup", "many_startup_apps"], "then": "too_many_startup_apps", "cf": 0.75,
     "note": "Startup apps slow boot time and run in the background."},
    {"id": "R9", "if": ["problem_slow", "popups_or_unknown_programs"], "then": "malware", "cf": 0.8,
     "note": "Malware consumes CPU and disk resources."},
    {"id": "R10", "if": ["problem_slow", "updates_pending"], "then": "outdated_software", "cf": 0.6,
     "note": "Updates often include performance fixes."},
    {"id": "R11", "if": ["problem_slow", "laptop_hot", "fan_loud"], "then": "overheating", "cf": 0.8,
     "note": "Heat plus a loud fan indicates the laptop is overheating."},
    {"id": "R12", "if": ["problem_slow", "overheating"], "then": "thermal_throttling", "cf": 0.85,
     "note": "An overheating CPU slows itself down to protect itself."},
    {"id": "R13", "if": ["problem_slow", "laptop_old", ("not", "disk_almost_full"),
                         ("not", "popups_or_unknown_programs"), ("not", "laptop_hot")],
     "then": "ageing_hardware", "cf": 0.6,
     "note": "Old hardware is only blamed once fixable causes have been ruled out."},

    # ======================= WI-FI =======================
    {"id": "R14", "if": ["problem_wifi", "airplane_mode_on"], "then": "airplane_mode", "cf": 0.95,
     "note": "Airplane mode disables all wireless connections."},
    {"id": "R15", "if": ["problem_wifi", "other_devices_cant_connect"], "then": "router_or_isp", "cf": 0.85,
     "note": "If other devices are also offline, the fault is the router/provider, not this laptop."},
    {"id": "R16", "if": ["problem_wifi", ("not", "airplane_mode_on"), ("not", "other_devices_cant_connect"),
                         "wifi_networks_not_listed"], "then": "network_adapter_driver", "cf": 0.75,
     "note": "No networks visible while other devices work points to this laptop's adapter/driver."},
    {"id": "R17", "if": ["problem_wifi", ("not", "other_devices_cant_connect"), "connected_no_internet"],
     "then": "ip_dns_config", "cf": 0.6,
     "note": "Connected but no internet on this laptop only suggests an IP/DNS problem."},

    # ======================= OVERHEATING =======================
    # Two rules support 'overheating' - their CFs are combined (MYCIN).
    {"id": "R18", "if": ["problem_overheat", "laptop_hot"], "then": "overheating", "cf": 0.9,
     "note": "Confirming the laptop is actually hot."},
    {"id": "R19", "if": ["problem_overheat", "fan_loud"], "then": "overheating", "cf": 0.6,
     "note": "HP: a fan louder than usual is a common sign of overheating."},
    {"id": "R20", "if": ["problem_overheat", "overheating", ("not", "fan_loud"), "fan_not_spinning"], "then": "failed_fan", "cf": 0.9,
     "note": "Hot with a silent fan is dangerous - checked first."},
    {"id": "R21", "if": ["problem_overheat", "overheating", "vents_dusty"], "then": "dust_blocked_vents", "cf": 0.85,
     "note": "HP lists clogged fans and blocked vents as common causes."},
    {"id": "R22", "if": ["problem_overheat", "overheating", "soft_surface"], "then": "blocked_airflow_surface", "cf": 0.75,
     "note": "Soft surfaces block the air intake underneath."},
    {"id": "R23", "if": ["problem_overheat", "overheating", "heavy_apps"], "then": "high_workload", "cf": 0.6,
     "note": "Demanding software makes the CPU/GPU produce more heat."},

    # ======================= SOUND =======================
    {"id": "R24", "if": ["problem_sound", "volume_muted"], "then": "muted", "cf": 0.95,
     "note": "Simplest cause checked first."},
    {"id": "R25", "if": ["problem_sound", ("not", "volume_muted"), "headphones_connected"],
     "then": "wrong_output_device", "cf": 0.8,
     "note": "Microsoft: speakers may not work while headphones are connected."},
    {"id": "R26", "if": ["problem_sound", ("not", "volume_muted"), "sound_stopped_after_update"],
     "then": "audio_driver", "cf": 0.75,
     "note": "Audio failing after an update points to the driver."},
    {"id": "R27", "if": ["problem_sound", "sound_crackling"], "then": "audio_enhancements", "cf": 0.6,
     "note": "Enhancements or the wrong format can distort sound."},

    # ======================= DISPLAY =======================
    {"id": "R28", "if": ["problem_display", "flicker_when_lid_moved"], "then": "loose_display_cable", "cf": 0.85,
     "note": "A fault that changes with lid position points to the hinge cable."},
    {"id": "R29", "if": ["problem_display", "screen_flickering", ("not", "external_monitor_ok")],
     "then": "graphics_driver", "cf": 0.7,
     "note": "If the external monitor also has problems, the graphics output (driver) is at fault."},
    {"id": "R30", "if": ["problem_display", "screen_flickering", "external_monitor_ok", ("not", "flicker_when_lid_moved")],
     "then": "panel_or_cable", "cf": 0.7,
     "note": "External monitor fine means the graphics work, so the laptop's own panel is suspect."},
    {"id": "R31", "if": ["problem_display", "screen_black"], "then": "brightness_or_display_mode", "cf": 0.5,
     "note": "A black screen on a running laptop is often brightness or projection mode."},
]

SOURCES = {
    "MS_WIFI": "Microsoft (n.d.) Fix Wi-Fi connection issues in Windows. https://support.microsoft.com/help/10741",
    "MS_PERF": "Microsoft (n.d.) Tips to improve PC performance in Windows. https://support.microsoft.com/help/4002019",
    "MS_AUDIO": "Microsoft (n.d.) Fix sound or audio problems in Windows. https://support.microsoft.com/help/4026994",
    "MS_CRACKLE": "Microsoft (n.d.) Fix distorted or crackling audio in Windows. https://support.microsoft.com/windows/fix-distorted-or-crackling-audio-in-windows-5304e452-38a6-4f3b-83cd-664beb3e68aa",
    "HP_HEAT": "HP (2024) How to fix overheating issues in HP laptops. https://www.hp.com/us-en/shop/tech-takes/how-to-fix-overheating-issues-in-hp-laptops",
    "HP_FAN": "HP (n.d.) HP PCs - Fan is noisy or spins constantly. https://support.hp.com/us-en/document/ish_7062788-7062842-16",
    "DELL_POWER": "Dell (n.d.) Computer won't turn on: troubleshoot power issues. https://www.dell.com/support/contents/en-us/article/product-support/self-support-knowledgebase/fix-common-issues/no-power",
    "DELL_ADV": "Dell (n.d.) How to troubleshoot power issues on a Dell laptop. https://www.dell.com/support/kbdoc/en-us/000124389/",
    "DELL_POST": "Dell (n.d.) How to troubleshoot a No POST or system startup issue on a Dell laptop. https://www.dell.com/support/article/SLN151805/en",
    "LENOVO_DISPLAY": "Lenovo (n.d.) Troubleshooting display or monitor issues. https://support.lenovo.com/solutions/ht510324",
}

CONCLUSIONS = {
    # ---------------- power
    "faulty_charger": {
        "name": "Faulty charger, cable or power outlet",
        "advice": ["Try a different wall socket.",
                   "Check the adapter, cable and laptop port for damage or fraying (stop using it if damaged).",
                   "Try a known-good charger of the correct type."],
        "source": "DELL_POWER"},
    "dead_battery": {
        "name": "Battery fully drained or failed",
        "advice": ["Leave it on charge for 30 minutes, then try again.",
                   "Try running on the charger with the battery removed (if removable).",
                   "If it only works on mains power, the battery needs replacing."],
        "source": "DELL_POWER"},
    "power_reset_needed": {
        "name": "Stuck state / residual charge - needs a power reset",
        "advice": ["Unplug the charger (and remove the battery if possible).",
                   "Hold the power button for 15-20 seconds to drain residual power.",
                   "Reconnect the charger and switch on."],
        "source": "DELL_ADV"},
    "no_post_fault": {
        "name": "Laptop powers on but does not start (No POST)",
        "advice": ["Remove all USB devices, docks and memory cards and try again.",
                   "Run the manufacturer's built-in hardware diagnostics.",
                   "If it still fails, contact the manufacturer for repair."],
        "source": "DELL_POST"},
    "physical_damage": {
        "name": "Physical or liquid damage",
        "advice": ["Unplug it immediately and do not keep trying to switch it on.",
                   "If liquid: turn it upside down to drain and leave to dry for at least 24-48 hours.",
                   "Take it to a qualified repair centre."],
        "source": "DELL_ADV"},
    # ---------------- slow
    "low_disk_space": {
        "name": "Low disk space",
        "advice": ["Run Storage Sense / Disk Clean-up.",
                   "Uninstall programs you don't use and move large files to cloud or external storage."],
        "source": "MS_PERF"},
    "too_many_startup_apps": {
        "name": "Too many startup apps",
        "advice": ["Open Task Manager (Ctrl+Shift+Esc) > Startup apps.",
                   "Disable apps you don't need at startup, then restart."],
        "source": "MS_PERF"},
    "malware": {
        "name": "Possible malware / virus infection",
        "advice": ["Run a full scan in Windows Security > Virus & threat protection.",
                   "Remove unknown programs and browser extensions."],
        "source": "MS_PERF"},
    "outdated_software": {
        "name": "Outdated Windows or drivers",
        "advice": ["Settings > Windows Update > Check for updates (include optional driver updates).",
                   "Restart after installing."],
        "source": "MS_PERF"},
    "ageing_hardware": {
        "name": "Ageing hardware struggling with modern software",
        "advice": ["Close unused apps and browser tabs; set visual effects to 'best performance'.",
                   "Consider upgrading RAM or replacing a hard drive with an SSD, or replacing the laptop."],
        "source": "MS_PERF"},
    "thermal_throttling": {
        "name": "Slow because it is overheating (thermal throttling)",
        "advice": ["The processor slows itself down when too hot - fix the overheating first.",
                   "Clean the vents and use the laptop on a hard, flat surface."],
        "source": "HP_HEAT"},
    # ---------------- wifi
    "airplane_mode": {
        "name": "Airplane mode is on",
        "advice": ["Settings > Network & internet > turn Airplane mode off."],
        "source": "MS_WIFI"},
    "router_or_isp": {
        "name": "Router or internet provider problem (not the laptop)",
        "advice": ["Unplug the router/modem, wait 30 seconds, plug back in and wait for the lights to settle.",
                   "If still down, check your provider's service status or contact them."],
        "source": "MS_WIFI"},
    "network_adapter_driver": {
        "name": "Wi-Fi adapter or driver problem",
        "advice": ["Make sure Wi-Fi is switched on (keyboard key or Settings).",
                   "Device Manager > Network adapters > update or uninstall the Wi-Fi driver, then restart.",
                   "Install the latest driver from the manufacturer's website."],
        "source": "MS_WIFI"},
    "ip_dns_config": {
        "name": "IP address / DNS configuration problem",
        "advice": ["Run Command Prompt as administrator and type: ipconfig /release, ipconfig /renew, ipconfig /flushdns.",
                   "Forget the network and reconnect; if that fails use Network reset."],
        "source": "MS_WIFI"},
    # ---------------- overheating
    "dust_blocked_vents": {
        "name": "Dust blocking the vents / fan",
        "advice": ["Switch off and unplug, then clean the vents with short bursts of compressed air.",
                   "Have the inside professionally cleaned if the problem continues."],
        "source": "HP_HEAT"},
    "blocked_airflow_surface": {
        "name": "Airflow blocked by soft surface",
        "advice": ["Use the laptop on a hard, flat surface.",
                   "Consider a laptop stand or cooling pad."],
        "source": "HP_HEAT"},
    "high_workload": {
        "name": "Heavy workload causing heat",
        "advice": ["Check Task Manager for apps using high CPU and close what you don't need.",
                   "Use a balanced power mode instead of best performance."],
        "source": "HP_HEAT"},
    "failed_fan": {
        "name": "Cooling fan has failed",
        "advice": ["Stop using the laptop - sustained high temperatures can damage components.",
                   "Run the manufacturer's hardware diagnostics and arrange a fan replacement."],
        "source": "HP_FAN"},
    # ---------------- sound
    "muted": {
        "name": "Sound is muted or volume is too low",
        "advice": ["Click the speaker icon on the taskbar and unmute / raise the volume.",
                   "Check the app's own volume in the Volume mixer."],
        "source": "MS_AUDIO"},
    "wrong_output_device": {
        "name": "Sound is going to the wrong output device",
        "advice": ["Settings > System > Sound > Output: choose the correct speakers/headphones.",
                   "Unplug or disconnect headphones / Bluetooth devices and test again."],
        "source": "MS_AUDIO"},
    "audio_driver": {
        "name": "Audio driver problem",
        "advice": ["Device Manager > Sound, video and game controllers > update the driver.",
                   "If the problem started after an update, roll back the driver, or uninstall it and restart."],
        "source": "MS_AUDIO"},
    "audio_enhancements": {
        "name": "Audio enhancements or format setting causing distortion",
        "advice": ["Settings > System > Sound > your device > turn off Audio enhancements.",
                   "Under Advanced, try a different default format."],
        "source": "MS_CRACKLE"},
    # ---------------- display
    "graphics_driver": {
        "name": "Graphics (display) driver problem",
        "advice": ["Update the graphics driver from Windows Update or the manufacturer's website.",
                   "If it started after an update, roll back the driver."],
        "source": "LENOVO_DISPLAY"},
    "panel_or_cable": {
        "name": "Laptop screen panel or internal display cable fault",
        "advice": ["The graphics card works (external monitor is fine), so the laptop's own screen hardware is suspect.",
                   "Arrange a hardware repair; use an external monitor in the meantime."],
        "source": "LENOVO_DISPLAY"},
    "brightness_or_display_mode": {
        "name": "Brightness or display mode setting",
        "advice": ["Raise the brightness with the keyboard keys.",
                   "Press Windows+P and choose 'PC screen only'.",
                   "Press Windows+Ctrl+Shift+B to restart the graphics driver."],
        "source": "LENOVO_DISPLAY"},
    "loose_display_cable": {
        "name": "Loose or damaged display cable in the hinge",
        "advice": ["The fault changes with the lid position, which points to the hinge cable.",
                   "Needs a hardware repair - avoid repeatedly opening/closing the lid."],
        "source": "LENOVO_DISPLAY"},
}
