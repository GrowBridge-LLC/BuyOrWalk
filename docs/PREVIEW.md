# Inspecting a used PC with BuyOrWalk

BuyOrWalk runs on Windows and lets a buyer inspect a single component, a combination of parts, or a whole PC. These screenshots show version 0.33 using simulated data. They illustrate the controls and do not describe a machine for sale.

**[Open the full screenshot walkthrough](guide/Screenshots.md)** to see the setup drive plan, physical observations, sensor trends, offline Help and bug-report form. The [buyer guide](guide/Home.md) includes step-by-step instructions and [three practice visits](guide/Buyer-guide.md#three-visits-you-can-rehearse). The Windows kit is still in release testing.

## Choose the parts to inspect

The assembly view shows where the major components sit. Select a part to open its details, or switch to the exploded view to see parts behind it. The illustration is a general layout. Use the detected inventory to identify the hardware in the machine.

![An assembled tower with its graphics card, motherboard, cooling block and fans visible](../gui/help/assembled.png)

## Watch readings during a check

Each gauge labels the sensor and unit. The graph below it shows recent history. Here the GPU reads 72 °C and its memory junction reads 98 °C. Those are two different sensors. When a workload needs temperature monitoring, the checker requires a fresh reading from the component before applying load.

![Six GPU gauges showing core, hotspot and memory temperatures, power, fan speed and load](../gui/help/gauges.png)

## Review the report and finish

Read which checks passed, which found a problem and which could not run. You can review the saved report before choosing whether to keep the inspection setup or remove its temporary files.

![End-of-inspection cleanup choices](../gui/help/cleanup.png)

## Development status

The dashboard and report have been exercised on real Windows hardware. A known-good system reached the report and kept its setup. Its GPU workload stopped at temperature preflight, so that run supplies no evidence of GPU stability under load. Full hardware validation and broader offline GPU specifications remain in progress.
