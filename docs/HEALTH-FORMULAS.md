# Health formulas

This file lists each formula that BuyOrWalk uses for a health value. Each formula has its source and its limits, so that a person can check the math. The code is `engine\health.ps1`. The limits are in the table `$HealthLimits` at the top of that file.

A health value is a number from 0 to 100. A larger number is better. A value with no data is `NOT KNOWN`. It is never a guess, and it is never a pass.

## 1. Two types of value

| Type | Parts | What the number is |
|---|---|---|
| Wear value | drive, battery | A drive's estimated remaining rated endurance, or a battery's present full-charge capacity relative to design capacity |
| Condition value | CPU, graphics card, RAM, power supply, system | These parts keep no wear counter. The number is the share of the checks that passed, in percent |

The drive and battery have wear gauges. For other parts, the dashboard shows the percentage of measured checks that passed when all results are available. A value of 100 means every measured check passed. The hardware can still be used or worn.

## 2. Formulas

| Part | Formula | Input | Source |
|---|---|---|---|
| Drive | Estimated endurance remaining = 100 − wear percent, clamped to 0–100 and rounded. The engine aggregate keeps the lowest available estimate. For multiple drives the dashboard and report show check coverage | Windows storage reliability `Wear` and identity-matched NVMe SMART `Percentage Used`. If both report valid values, the higher wear estimate determines the gauge | S1, S4 |
| Battery | Capacity retained = 100 × full-charge capacity / design capacity, clamped to 0–100 and rounded. Design capacity must be positive | Reported `FullChargedCapacity` and `DesignedCapacity` on the same scale | S2 |
| CPU, graphics card, RAM, power supply, system | condition = 100 x checks passed / checks with data | the result rows of the part | none: this is a count |
| Overall | the lowest value of the parts in the test. A part with a `FAIL` word counts as 0 | the part values | none: this is a minimum |

Drive wear contributes to whole-PC and selected drive inspections. Battery capacity contributes only to a whole-PC inspection. Windows must report one full-charge record and one design record with the same device `InstanceName`. When either record supplies a battery tag, both tags must match and be positive. Multiple packs, missing names or conflicting tags leave the battery percentage unavailable. [Windows full-charge data](https://learn.microsoft.com/en-us/windows/win32/api/batclass/ns-batclass-battery_wmi_full_charged_capacity) · [Windows design data](https://learn.microsoft.com/en-us/windows/win32/api/batclass/ns-batclass-battery_wmi_static_data)

A result whose measured value begins with `not tested` has no data. The condition formula excludes it. When a condition assessment has missing evidence, the dashboard shows how many checks produced a measurement and labels the bar **Check coverage**. Results lists each unavailable item under **Not tested**. A drive's check status can reflect measured failures such as high power-on hours even when its wear gauge reads **Wear unavailable**.

After a workload, a new wear reading can complete a missing preflight check when Windows identifies the same physical drive at both stages. For whole-PC, storage-only and combined selections, the final Windows and SMART read follows the last authorized capacity write and readback. It also supplies power-on hours, health status and available sector or media-error counts. When a safety stop prevents a final read, the report retains earlier measured faults and identifies incomplete checks. When no workload ran, the checker verifies that the preflight drive is still present and reuses those readings.

A valid final Windows wear counter can stand on its own. If the readings differ, the report retains both and uses the higher wear estimate. If the final reading is unavailable, the endurance check remains incomplete unless preflight already measured wear at or above 100%. Earlier uncorrected read errors and wear advisories remain visible. [smartctl options](https://github.com/smartmontools/smartmontools/blob/main/src/smartctl.8.in)

The saved report gives the measured count and total for an incomplete condition assessment. Its overall summary identifies parts with missing measurements. A missing wear reading is shown as unavailable.

## 3. The word for each part

The GPU inspection includes visual checks of its power connector. You can open **Power supply** to read those observations. If you selected the GPU without the PSU, a clean connector leaves the power supply unassessed. Visible connector damage remains a failed safety check and incomplete required observations still prevent a purchase recommendation. In a PSU or whole-PC inspection, the component can show how many checks were measured. Its numerical condition stays unavailable while electrical performance is unmeasured.

The engine gives each part one word. It uses the first rule that applies.

| Order | Word | Rule |
|---|---|---|
| 1 | `FAIL` | A critical check of the part has data and did not pass |
| 2 | `NOT KNOWN` | No check of the part has data, or a critical check has no data |
| 3 | `WARN` | A check that is not critical did not pass, or a wear value is below its warning limit |
| 4 | `PASS` | Each other case |

The overall word is the worst word of the parts in the test. The order from worst to best is `FAIL`, `NOT KNOWN`, `WARN`, `PASS`. A part with no result row is not in the test, and the overall value ignores it.

## 4. Limits

| Part | Warning limit | Fail limit | Reason |
|---|---|---|---|
| Drive | Estimated remaining endurance below 90% | The critical `disk.life` row fails when reported wear reaches 100% | The manufacturer estimates endurance. BuyOrWalk uses the wear limit as a purchase rule. The warning threshold is project policy |
| Battery | Retained full-charge capacity below 80% of design | No critical cutoff from this percentage alone | The warning threshold is project policy |
| Each other part | one check that is not critical did not pass | one critical check did not pass | The critical checks decide the verdict |

A policy value is a choice of this project. It does not come from a standard. The owner of a copy can change it in `$HealthLimits`.

## 5. What a health value does not do

- A health value does not replace a critical check. A fake card, a remote lock or a crash gives `DO NOT BUY` with each health value.
- A health value does not find a failure that will occur in the future. One large study of hard disks found that 23.3 % of the failed drives gave no warning in five SMART attributes before the failure (S3).
- A wear value comes from the part. The maker of the part estimates it. A seller with special tools can change some counters. For this reason the checker also reads the power-on hours and the capacity.
- Windows can supply capacities in mWh or on a relative scale. The ratio requires comparable full-charge and design values. The checker does not establish absolute energy capacity or remaining service time from that ratio. See S2.

## 6. SMART coverage

| Reading | How BuyOrWalk uses it |
|---|---|
| NVMe `Percentage Used` | The drive reports its manufacturer’s estimate of endurance used. A drive can report more than 100%. The report identifies its source and the gauge stops at zero remaining. |
| NVMe `Data Units Written` | The SMART scoring path does not use this field for the wear gauge or a buyer verdict. |
| ATA disk attributes | The sector check reads attribute 5 for reallocated sectors and 197 for pending sectors. It does not score attributes 187, 188 or 198. An ATA endurance estimate is advisory. |
| Seagate FARM | For a supported response, compares FARM total power-on hours with SMART hours. A discrepancy flags inconsistent counters. The checker does not score per-head hours or establish who changed a counter. |

Windows and the drive can leave individual counters unavailable. The SMART reader binds a reading to the identified drive before using it. SMART implementation (`engine/smart.ps1` in the application source) · Drive scoring (`engine/phases.ps1` in the application source) · [Drive checks in the buyer guide](guide/Buyer-guide.md#smart-rows)

## 7. Sources

Each source was opened on 2026-11-11.

- S1: Microsoft Learn, the page for the class `MSFT_StorageReliabilityCounter`. https://learn.microsoft.com/en-us/windows-hardware/drivers/storage/msft-storagereliabilitycounter
- S2: Microsoft Learn, the page for the structure `BATTERY_INFORMATION`. https://learn.microsoft.com/en-us/windows/win32/power/battery-information-str
- S3: Backblaze, a study of five SMART attributes and drive failures. https://www.backblaze.com/blog/what-smart-stats-indicate-hard-drive-failures/
- S4: Microsoft Learn, the page for the structure `NVME_HEALTH_INFO_LOG`. https://learn.microsoft.com/en-us/windows/win32/api/nvme/ns-nvme-nvme_health_info_log
- S5: heise online, article 10308297, 2025-03-07. https://heise.de/-10308297
- S6: smartmontools 7.5, file `farmprint.cpp`. https://sources.debian.org/src/smartmontools/7.5-2/farmprint.cpp
