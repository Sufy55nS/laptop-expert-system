# Testing and Refinement Log

## Method
21 test cases were written in `test_system.py`. Each one simulates a user's answers. The expected diagnosis comes from the manufacturer support guides (Microsoft, Dell, HP, Lenovo), not from the rules, so the tests check the rules independently. A test fails if the wrong diagnosis is ranked first, or if a misleading diagnosis is also suggested.

## Round 1: first draft (v1, 24 rules), 14/21 passed (67%)
Full output: `test_results/round1_v1.txt`

| Test | Problem found | Cause in the rules |
|---|---|---|
| T2 | Old battery + working charger, but "faulty charger" tied for first | R1 blamed the charger whenever there were no lights, without checking the charger's LED |
| T3 | Charger and battery fine, so no correct conclusion available | Knowledge gap: no rule for a power/RTC reset (Dell's next step) |
| T7 | Slow + hot + loud fan gave **no diagnosis** | Knowledge gap: the "slow" and "overheating" knowledge were not linked |
| T8 | "Ageing hardware" suggested even though a fixable cause (full disk) was found | R9 fired on age alone, with no check that other causes were ruled out |
| T11 | Router fault correctly found, but "IP/DNS problem" also suggested | R13 did not check whether other devices were offline |
| T18 | Muted laptop also told to "change output device" | R19 did not exclude the simpler explanation |
| T19 | External monitor fine, but "graphics driver" suggested | Knowledge gap: if the external display works, the graphics are fine and the laptop panel is the suspect |

## Refinements made (v2)
1. **Added an intermediate fact `no_power_signs`** (R2) and split power faults by the charger LED (R3–R5), following Dell's no-power vs no-POST distinction. *Fixes T2, T3.*
2. **New conclusion `power_reset_needed`** (R5). *Fixes T3.*
3. **Linked slow performance to overheating**: R11 derives `overheating` and R12 concludes `thermal_throttling` (rule chaining across categories). *Fixes T7.*
4. **"Ageing hardware" is now a last resort**: R13 requires that full disk, malware and heat have all been ruled out. *Fixes T8.*
5. **Added negated conditions** so specific rules exclude alternatives: R16/R17 (Wi-Fi), R25/R26 (sound), R29/R30 (display). *Fixes T11, T18, T19.*
6. **New conclusion `panel_or_cable`** (R30). *Fixes T19.*
7. **Overheating now requires evidence**: v1 diagnosed dust or soft surfaces without ever checking the laptop was actually hot. Two rules (R18, R19) now support `overheating`, and their certainty factors are combined with the MYCIN formula.
8. **Safety rules moved first**: physical damage (R1) and failed fan (R20) are checked before routine causes.
9. **Usability fix found during manual testing**: the system asked "is the fan silent?" straight after the user said the fan was loud. R20 now requires `NOT fan_loud`, which removes the contradictory question.

## Round 2: refined version (v2, 31 rules), 21/21 passed (100%)
Full output: `test_results/round2_v2.txt`

## Remaining limitations
- Passing all tests only shows the rules agree with the cases I wrote. A real technician should validate them.
- The certainty-factor values are judgement-based estimates, not measured probabilities.
- The system only covers six problem areas and cannot learn from new cases.
