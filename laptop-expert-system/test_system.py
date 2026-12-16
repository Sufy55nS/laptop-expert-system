"""
test_system.py
--------------
Automated test suite for the expert system.

Each test case simulates a user: it gives the answers that user would type,
and states the diagnosis an expert (the manufacturer support guides) would
expect. Any question not listed is answered "no".

    must_be_top : the diagnosis that should be ranked first
    must_not    : diagnoses that should NOT appear (wrong or misleading advice)

Usage:
    python test_system.py          # test the current knowledge base (v2)
    python test_system.py v1       # test the first draft (versions/knowledge_base_v1.py)
"""
import sys
import importlib
from inference_engine import InferenceEngine, ANSWER_CF

TEST_CASES = [
    {"id": "T1", "desc": "No power at all, charger light off",
     "problem": "problem_power", "answers": {"charger_led_on": "no"},
     "must_be_top": "faulty_charger"},
    {"id": "T2", "desc": "No power, charger light on, old battery",
     "problem": "problem_power", "answers": {"charger_led_on": "yes", "battery_old": "yes"},
     "must_be_top": "dead_battery"},
    {"id": "T3", "desc": "No power, charger light on, battery fine",
     "problem": "problem_power", "answers": {"charger_led_on": "yes"},
     "must_be_top": "power_reset_needed", "must_not": ["faulty_charger"]},
    {"id": "T4", "desc": "Lights on but nothing on screen",
     "problem": "problem_power", "answers": {"lights_on": "yes", "fan_spins": "yes"},
     "must_be_top": "no_post_fault"},
    {"id": "T5", "desc": "Won't turn on after liquid spill",
     "problem": "problem_power", "answers": {"liquid_or_drop": "yes"},
     "must_be_top": "physical_damage"},
    {"id": "T6", "desc": "Slow, disk almost full",
     "problem": "problem_slow", "answers": {"disk_almost_full": "yes"},
     "must_be_top": "low_disk_space"},
    {"id": "T7", "desc": "Slow, laptop hot and fan loud",
     "problem": "problem_slow", "answers": {"laptop_hot": "yes", "fan_loud": "yes"},
     "must_be_top": "thermal_throttling"},
    {"id": "T8", "desc": "Slow, old laptop but disk is full",
     "problem": "problem_slow", "answers": {"laptop_old": "yes", "disk_almost_full": "yes"},
     "must_be_top": "low_disk_space", "must_not": ["ageing_hardware"]},
    {"id": "T9", "desc": "Slow with pop-ups",
     "problem": "problem_slow", "answers": {"popups_or_unknown_programs": "yes"},
     "must_be_top": "malware"},
    {"id": "T10", "desc": "No Wi-Fi, airplane mode on",
     "problem": "problem_wifi", "answers": {"airplane_mode_on": "yes"},
     "must_be_top": "airplane_mode"},
    {"id": "T11", "desc": "Connected/no internet, other devices also offline",
     "problem": "problem_wifi", "answers": {"other_devices_cant_connect": "yes", "connected_no_internet": "yes"},
     "must_be_top": "router_or_isp", "must_not": ["ip_dns_config"]},
    {"id": "T12", "desc": "Wi-Fi list empty, others fine",
     "problem": "problem_wifi", "answers": {"wifi_networks_not_listed": "yes"},
     "must_be_top": "network_adapter_driver"},
    {"id": "T13", "desc": "Hot, loud fan, dusty vents",
     "problem": "problem_overheat", "answers": {"laptop_hot": "yes", "fan_loud": "yes", "vents_dusty": "yes"},
     "must_be_top": "dust_blocked_vents"},
    {"id": "T14", "desc": "Hot but fan silent",
     "problem": "problem_overheat", "answers": {"laptop_hot": "yes", "fan_not_spinning": "yes"},
     "must_be_top": "failed_fan"},
    {"id": "T15", "desc": "Hot, used on bed, user unsure about dust",
     "problem": "problem_overheat", "answers": {"laptop_hot": "yes", "fan_loud": "yes", "soft_surface": "yes", "vents_dusty": "unsure"},
     "must_be_top": "blocked_airflow_surface"},
    {"id": "T16", "desc": "No sound, muted",
     "problem": "problem_sound", "answers": {"volume_muted": "yes"},
     "must_be_top": "muted"},
    {"id": "T17", "desc": "No sound, headphones connected",
     "problem": "problem_sound", "answers": {"headphones_connected": "yes"},
     "must_be_top": "wrong_output_device"},
    {"id": "T18", "desc": "Muted AND headphones connected",
     "problem": "problem_sound", "answers": {"volume_muted": "yes", "headphones_connected": "yes"},
     "must_be_top": "muted", "must_not": ["wrong_output_device"]},
    {"id": "T19", "desc": "Flickering, external monitor fine",
     "problem": "problem_display", "answers": {"screen_flickering": "yes", "external_monitor_ok": "yes"},
     "must_be_top": "panel_or_cable", "must_not": ["graphics_driver"]},
    {"id": "T20", "desc": "Flickering on external monitor too",
     "problem": "problem_display", "answers": {"screen_flickering": "yes", "external_monitor_ok": "no"},
     "must_be_top": "graphics_driver"},
    {"id": "T21", "desc": "Flickers when lid is moved",
     "problem": "problem_display", "answers": {"screen_flickering": "yes", "flicker_when_lid_moved": "yes", "external_monitor_ok": "yes"},
     "must_be_top": "loose_display_cable"},
]


def run_case(kb, case):
    asked = []

    def scripted_answer(fact, question, engine):
        asked.append(fact)
        return ANSWER_CF[case["answers"].get(fact, "no")]

    engine = InferenceEngine(kb, scripted_answer)
    engine.add_fact(case["problem"], 1.0)
    results = engine.run()
    found = [r[0] for r in results]
    top = found[0] if found else None
    problems = []
    if top != case["must_be_top"]:
        problems.append(f"top was {top}")
    for bad in case.get("must_not", []):
        if bad in found:
            problems.append(f"{bad} also suggested")
    return results, asked, problems


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else "v2"
    if version == "v1":
        sys.path.insert(0, "versions")
        kb = importlib.import_module("knowledge_base_v1")
    else:
        kb = importlib.import_module("knowledge_base")

    print(f"\nTesting knowledge base {version}  ({len(kb.RULES)} rules, {len(kb.QUESTIONS)} questions)\n")
    print(f"{'Test':<5}{'Description':<50}{'Expected':<26}{'Actual (CF)':<34}{'Qs':<4}Result")
    print("-" * 130)
    passed = 0
    for case in TEST_CASES:
        results, asked, problems = run_case(kb, case)
        actual = ", ".join(f"{f} ({cf:.2f})" for f, cf in results[:2]) or "none"
        ok = not problems
        passed += ok
        print(f"{case['id']:<5}{case['desc']:<50}{case['must_be_top']:<26}{actual:<34}{len(asked):<4}"
              f"{'PASS' if ok else 'FAIL - ' + '; '.join(problems)}")
    print("-" * 130)
    print(f"Passed {passed}/{len(TEST_CASES)}  ({100 * passed / len(TEST_CASES):.0f}%)\n")


if __name__ == "__main__":
    main()
