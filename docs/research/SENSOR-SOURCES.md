# Sensor sources for a run with no tool click

The historical adapter proposals below describe an earlier implementation. For current behavior, read the developer guide (`docs/DEVELOPER-GUIDE.md` in the application source) and [hardware precautions](../guide/Safety.md).

## Native NVIDIA telemetry

On Windows, BuyOrWalk verifies that the utility belongs to the active NVIDIA display driver package. It checks the installed executable against the driver-store copy, compares the published and installed INF, and verifies SHA-256 membership of both files in the same Windows hardware-compatibility catalog. A candidate must also carry a valid embedded signature with NVIDIA Corporation as its common name and organization, or a valid Windows hardware-compatibility catalog signature. An older utility distributed separately from the active package may be unavailable. The inspection requires one matching adapter and queries its driver UUID for fresh, timestamped GPU core temperature, board power, SM clocks, PCIe link speed and width, and hardware thermal slowdown. Availability depends on the driver and device. [NVIDIA telemetry fields](https://docs.nvidia.com/deploy/nvidia-smi/) · [Windows driver catalogs](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/catalog-files) · [Windows mapping from installed INF to driver store](https://learn.microsoft.com/en-us/windows/win32/api/setupapi/nf-setupapi-setupgetinfdriverstorelocationw)

Read-only and storage-only inspections skip the sensor logging prompt. CPU and RAM workloads require attributable CPU package or die temperatures. GPU and PSU inspections score individual current measurements for all six connector pins across the workload. Missing support leaves those checks untested. A total board-power reading cannot establish current on one pin. Whole-PC and combined inspections inherit the requirements of their selected parts. [Tester safety guide](../guide/Safety.md)

**Saving a recording with HWiNFO64 Free.** On the paired dashboard, select **Copy path and show HWiNFO** for the kit’s logger, or **Copy log path** for an existing logger. In Sensors Status, click **Logging Start**, paste the full path into **File name**, and click **Save**. BuyOrWalk continues when fresh readings arrive. Windows UI Automation can replace the filename, but reading an empty field and setting its value are separate calls. A native dialog test showed that a filename the tester entered between those calls was overwritten. BuyOrWalk leaves that edit to the tester. On a PC licensed for the kit’s HWiNFO64 Pro executable, **START-HWINFO-PRO.cmd** requests the vendor’s automatic CSV logging. [Microsoft ValuePattern setter](https://learn.microsoft.com/en-us/windows/win32/api/uiautomationclient/nf-uiautomationclient-iuiautomationvaluepattern-setvalue) · [HWiNFO Pro command-line reference](https://www.hwinfo.com/forum/threads/supported-command-line-parameters-in-hwinfo64-pro.8549/)

The timestamp parser accepts one- and two-digit hours, minutes and seconds and preserves milliseconds. The fixtures cover each combination, live thresholds and final-window peaks. A leading day greater than 12 resolves a dotted date unambiguously. Other localized dates follow the configured order. Clock regression (`tests/test-hwinfo-clock.ps1` in the application source)

HWiNFO's author documents that the default CSV separator is a comma and that the tester can change it. A separator that also appears inside a sensor name can affect column alignment. The author also identifies the item-separator setting as relevant to locale-specific exports. Preserve the original log when investigating a shifted sensor reading. [HWiNFO discussion of sensor names](https://www.hwinfo.com/forum/threads/log-mixing-sensor-output-between-devices.11049/) · [HWiNFO item-separator setting](https://www.hwinfo.com/forum/threads/excel-logfile.9137/)

Pass: W5-SENSOR-RESEARCH. Research only. No live proof.

HWiNFO's default CSV format can include additional labels at the end of the recording. In a published example, the closing lines repeated the column header and then listed the component that supplied each column. The date and time fields in that component-label row were empty. This distinguishes genuine end-of-file metadata from an ordinary measurement whose timestamp is missing. [HWiNFO logging formats](https://www.hwinfo.com/forum/threads/supported-command-line-parameters-in-hwinfo64-pro.8549/) · [Observed two-line footer](https://www.hwinfo.com/forum/threads/logviewer-for-hwinfo-is-available.802/post-17192)

If HWiNFO changes its column layout partway through a recording, the parser withholds affected CPU, GPU, power and connector-current readings. Compare each sample with its opening schema before deciding whether it covers the requested workload.

Proposal: use LibreHardwareMonitor for CPU sensors after approved driver setup.
Keep nvidia-smi for NVIDIA checks.
Use licensed HWiNFO Pro as the broad fallback.
Keep manual HWiNFO for fields that the automatic sources cannot prove.
Do not promise a universal run with no setup.

Evidence rules:

- F records contain facts from pages opened in this run. Each record gives its full address.
- K records say NOT OPENED because local files have no web page. The files were read in this run.
- U records say NOT OPENED for an unresolved claim. Do not use them as build contracts.
- Tables that cite record IDs repeat those records. They add no verified facts.
- Recommendations and proof conditions describe future work. They do not describe a tested adapter.
- No direct quotation appears in this document.

## Part 1: what the engine needs

K01 - NOT OPENED; local engine/sensors.ps1, Get-HwinfoMax and Get-HwinfoLast.
The CPU column pattern is:

    CPU \(Tctl/Tdie\)|CPU Package \[|CPU \(Tdie\)

The SoC voltage pattern is:

    SoC Voltage|VDDCR_SOC

The pin-current pattern is:

    Pin.*Current|Current.*Pin

The GPU temperature pattern is:

    ^GPU Temperature \[

The GPU power pattern is:

    ^GPU (ASIC )?Power \[

K02 - NOT OPENED; local engine/sensors.ps1, Get-SensorResults.
CPU temperature is critical. Its limits are 100 C for Intel and 95 C otherwise.
Missing pin current makes gpu.pin non-critical. Present pin current makes it critical.
The pin limit is 9.2 A.

K03 - NOT OPENED; local engine/phases.ps1, Get-LoadResults and Invoke-Load.
The table lists the sensor requirements.
The HWiNFO patterns come from K01. A dash means no HWiNFO pattern exists in these files.

| Ref | Value and result ID | HWiNFO pattern | Unit | Critical | Absent value in the current engine |
| --- | --- | --- | --- | --- | --- |
| R01 | CPU maximum; cpu.temp | CPU pattern in K01 | C | Yes | not tested; fail |
| R02 | Largest current of a plug pin; gpu.pin | Pin pattern in K01 | A | Yes when reported | Non-critical failure: this card does not report the current of each pin |
| R03 | GPU maximum temperature; gpu.thermal | GPU temperature pattern in K01 | C | Yes | not tested; fail |
| R04 | GPU slowdown limit; gpu.thermal | - | C | Used by critical check | Uses 90 C default; absence alone does not fail |
| R05 | Any NVIDIA hardware thermal slowdown; gpu.thermal | - | Boolean over run | Yes for NVIDIA | Cannot pass without false; text can show thermal throttle: not tested |
| R06 | Maximum GPU board draw; gpu.loaded | GPU power pattern in K01 | W | Yes with board-power profile | not tested; fail; non-critical when profile power is absent |
| R07 | Maximum observed PCIe generation and width; gpu.pcie | - | Generation; lanes | Yes for NVIDIA | not tested or failed comparison; non-critical not tested for other vendors |
| R08 | Maximum supported PCIe generation and width; gpu.pcie | - | Generation; lanes | Yes for NVIDIA | not tested or failed comparison; non-critical not tested for other vendors |
| R09 | NVIDIA compute capability; gpu.compute | - | Major.minor | Yes with profile specification | not tested; fail; non-critical without specification; omitted for other vendors |

K04 - NOT OPENED; local engine/sensors.ps1 and engine/phases.ps1.
Non-NVIDIA gpu.thermal does not require a throttle flag.
Do not weaken the NVIDIA rule to match that branch.
gpu.pcie needs all four numbers, even when its display hides a missing member.
gpu.loaded compares draw with 60 percent of profile board power.
Chip power cannot silently replace board power.

K05 - NOT OPENED; local engine/sensors.ps1 and engine/phases.ps1.
These extra fields are relevant to research but do not decide a result in these files.

| Ref | Field | Current use |
| --- | --- | --- |
| R10 | GPU hot spot, C | No parser or result rule here |
| R11 | SoC voltage, V | Parsed as Vsoc; no result here |
| R12 | Voltage of each plug pin, V | No parser or result here |
| R13 | GPU clocks.sm, MHz | Logged by nvidia-smi; summary does not use it |

K06 - NOT OPENED; local engine/phases.ps1.
These checks use other evidence. A sensor replacement must preserve their sources.

| Result ID | Evidence | Missing evidence |
| --- | --- | --- |
| cpu.stress; ram.stress; system.full | Prime95 completed work and error count | Critical not tested |
| gpu.vramtest | Completed VRAM test, errors, and target match | Critical failure |
| system.whea; gpu.driver | Windows event counts during load | Critical not tested |
| system.crash | Completion and crash evidence | Critical failure; text says did not run to the end |
| system.history | Three event-history counts | Non-critical failure with not tested members |
| system.tools | Process and service observations | No explicit missing-observation state in this function |
| disk.health:model | Wear percentage and uncorrected read errors | Non-critical failure; text can contain not tested |

K07 - NOT OPENED; local setup/get-tools.ps1.
The downloader has no LibreHardwareMonitor entry.
The original review recorded an HWiNFO installer. On November 19, 2026, fresh setup switched to the signed x64 runtime from the pinned 8.60 portable archive. The package verification is recorded under U14. Current package evidence (`setup/tool-integrity.json` in the application source).

K08 - NOT OPENED; local engine/sensors.ps1.
The log parser takes the largest matching GPU value across cards.
Readiness accepts any CPU, SoC, or pin value.
Neither rule proves the required fields belong to the intended GPU or current load.
Do not copy these limits into a new adapter.

## Part 2: the candidates

### 1. LibreHardwareMonitorLib.dll

#### Licence and exact release

F01 - MPL 2.0 permits use, modification, and distribution under its conditions.
This supports a separate script loading the library and a direct maker download.
Distribution duties remain relevant when users copy the USB contents.
Keep notices and a source location. Keep modified covered files under MPL.
This is a licence reading, not maker approval of the whole checker.
https://raw.githubusercontent.com/LibreHardwareMonitor/LibreHardwareMonitor/v0.9.6/LICENSE

F02 - The tagged notices also identify PawnIO.Modules under LGPL 2.1.
Do not describe the whole dependency set as MIT or MPL alone.
https://raw.githubusercontent.com/LibreHardwareMonitor/LibreHardwareMonitor/v0.9.6/THIRD-PARTY-NOTICES.txt

F03 - The release list marks v0.9.6 as latest.
The expanded asset page dates LibreHardwareMonitor.zip to 2026-02-14.
It shows 6.33 MB.
The separate LibreHardwareMonitor.NET.10.zip shows 8.48 MB.
Use the former as the Framework candidate.
The asset name pattern is LibreHardwareMonitor.zip under a pinned version tag.
Release page: https://github.com/LibreHardwareMonitor/LibreHardwareMonitor/releases
Asset metadata: https://github.com/LibreHardwareMonitor/LibreHardwareMonitor/releases/expanded_assets/v0.9.6

F04 - The library targets net472, netstandard2.0, net8.0, net9.0, and net10.0.
Its assembly name is LibreHardwareMonitorLib.
The project lists supporting packages. The DLL is not evidence of a dependency-free deployment.
https://raw.githubusercontent.com/LibreHardwareMonitor/LibreHardwareMonitor/v0.9.6/LibreHardwareMonitorLib/LibreHardwareMonitorLib.csproj

F05 - The tagged workflow publishes the Framework application from bin/Release/net472.
It also publishes library builds from bin/Release/x64, bin/Release/x86, and bin/Release/ARM64.
These are build folders, not proof of the release ZIP layout.
https://raw.githubusercontent.com/LibreHardwareMonitor/LibreHardwareMonitor/v0.9.6/.github/workflows/master.yml

F06 - PowerShell 5.1 documents loading a .NET assembly through Add-Type -Path.
It also documents New-Object for using the resulting classes.
https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/add-type?view=powershell-5.1

U01 - NOT OPENED: the release archive's internal folder and dependency list were not inspected.
The expected file is LibreHardwareMonitorLib.dll.
The Framework build folder is net472, as F05 states.
Do not assert that the ZIP contains a net472 subfolder.
Actual Add-Type success in Windows PowerShell 5.1 remains unverified.
The candidate requires Framework 4.7.2 compatibility, matching bitness, and resolved dependencies.

#### Driver and rights

F07 - The tagged low-level loader uses the PawnIO device.
It checks PawnIO installation information and exposes IsInstalled, Version, and IsLoaded.
Execute can return a zero-filled array after a failed operation.
Installation detection alone does not prove a working device.
https://raw.githubusercontent.com/LibreHardwareMonitor/LibreHardwareMonitor/v0.9.6/LibreHardwareMonitorLib/PawnIo/PawnIo.cs

F08 - PawnIO's maker describes its official edition as digitally signed.
It describes a separate unsigned unrestricted edition.
Use only the official edition for this proposal.
https://pawnio.eu/

F09 - PawnIO's source licence is GPL 2 or later with an interface exception.
The exception covers independent modules communicating solely through device IO control.
Loaded Pawn modules have separate compatibility requirements.
Direct downloading does not remove those terms.
https://github.com/namazso/PawnIO

F10 - PawnIO.Setup lists release 2.2.0 as latest, dated March 15.
Its notes describe silent-mode restart-required reporting and Windows 10 crash fixes.
The notes also describe optional access for non-administrators.
https://github.com/namazso/PawnIO.Setup/releases

F11 - A LibreHardwareMonitor collaborator addressed the old WinRing0 block on 2025-12-11.
The reply says the issue was fixed in newer builds.
This is a maker-project statement. It is not a current Defender certification.
https://github.com/LibreHardwareMonitor/LibreHardwareMonitor/issues/2104

F12 - Microsoft documents the WinRing0 vulnerable-driver alert and its security basis.
This does not prove that current PawnIO is blocked.
https://support.microsoft.com/en-us/windows/security/threat-malware-protection/microsoft-defender-antivirus-alert-vulnerabledriver-winnt-winring0

F13 - The tagged README says some sensors need administrator rights.
Its example uses Computer.Open(), hardware.Update(), sensor enumeration, and Computer.Close().
It enables CPU, GPU, memory, motherboard, controller, network, and storage groups.
https://raw.githubusercontent.com/LibreHardwareMonitor/LibreHardwareMonitor/v0.9.6/README.md

U02 - NOT OPENED: no opened maker page guarantees current PawnIO against every Defender or vulnerable-driver policy.
The exact driver version inside the v0.9.6 package remains unverified.
Do not confuse the latest standalone PawnIO release with the package's required version.
Plan for a separate driver installation when PawnIO is absent.
No driver installation occurred in this pass.
Do not disable a security control or use an old WinRing0 release as a fallback.

U03 - NOT OPENED: an opened discussion gives -install -silent, but only user replies supply that recipe.
It is weaker than maker installer documentation.
Do not make the build depend on that command yet.
Opened discussion: https://github.com/LibreHardwareMonitor/LibreHardwareMonitor/discussions/1904

#### Call sequence for a later PowerShell adapter

F14 - Computer has CPU, GPU, motherboard, memory, controller, storage, network, battery, PSU, and power-monitor group switches.
https://raw.githubusercontent.com/LibreHardwareMonitor/LibreHardwareMonitor/v0.9.6/LibreHardwareMonitorLib/Hardware/Computer.cs

F15 - ISensor exposes Identifier, Name, SensorType, Value, Min, Max, and historical Values.
Temperature uses C. Power uses W. Current uses A. Voltage uses V.
Value is nullable.
https://raw.githubusercontent.com/LibreHardwareMonitor/LibreHardwareMonitor/v0.9.6/LibreHardwareMonitorLib/Hardware/ISensor.cs

Proposed translation of F06, F13-F15. This sequence was not executed:

1. Resolve the pinned Framework DLL and its dependencies from the private tools folder.
2. Use Add-Type -Path on LibreHardwareMonitorLib.dll.
3. Create LibreHardwareMonitor.Hardware.Computer with New-Object.
4. Set IsCpuEnabled and IsGpuEnabled to true.
5. Keep IsMotherboardEnabled, IsControllerEnabled, IsMemoryEnabled, IsStorageEnabled, and IsNetworkEnabled false initially.
6. Also keep IsBatteryEnabled, IsPsuEnabled, and IsPowerMonitorEnabled false.
7. Call Open().
8. On each poll, call Update() on every selected hardware object and its SubHardware recursively.
9. Read Sensors after update. Record Identifier, Name, SensorType, Value, hardware identity, and acquisition time.
10. Bind the selected GPU before calculating maxima.
11. Call Close() in finally. Do not call sensor.Control setters.

Only CPU and GPU groups are proposed.
Enabling every group adds bus access that these checks do not need.
This setting choice does not prove that all remaining bus access is harmless.

#### Sensor map

F16 - IntelCpu defines Temperature sensor CPU Package when the CPU supports it.
https://raw.githubusercontent.com/LibreHardwareMonitor/LibreHardwareMonitor/v0.9.6/LibreHardwareMonitorLib/Hardware/Cpu/IntelCpu.cs

F17 - Amd17Cpu defines Temperature sensors Core (Tctl), Core (Tdie), and Core (Tctl/Tdie).
It defines Voltage sensor SoC (SVI2 TFN).
Availability depends on the CPU path.
https://raw.githubusercontent.com/LibreHardwareMonitor/LibreHardwareMonitor/v0.9.6/LibreHardwareMonitorLib/Hardware/Cpu/Amd17Cpu.cs

F18 - NvidiaGpu defines GPU Core and GPU Hot Spot Temperature sensors.
It defines GPU Package Power through NVML.
It defines 12VHPWR Pin 1 through 12VHPWR Pin 6 as Current and Voltage sensors.
The pin path is limited to five ASUS Astral subsystem IDs.
The listed models are 5090D OC, 5090 Matrix, 5090 LC, 5090 OC, and 5080 OC.
The names remain 12VHPWR in this source.
The pin path uses NvAPI_I2CReadEx and converts mA and mV by division by 1000.
Failed reads can retain previous values.
RTX 50-series hot spot is explicitly set to zero in one update branch.
https://raw.githubusercontent.com/LibreHardwareMonitor/LibreHardwareMonitor/v0.9.6/LibreHardwareMonitorLib/Hardware/Gpu/NvidiaGpu.cs

F19 - AmdGpu defines Temperature sensors GPU Core and GPU Hot Spot.
Its Power sensors include GPU Core, GPU PPT, GPU SoC, and GPU Package.
GPU Package can use ASIC or board power, depending on the API and hardware path.
Some sensor reads preserve prior values.
https://raw.githubusercontent.com/LibreHardwareMonitor/LibreHardwareMonitor/v0.9.6/LibreHardwareMonitorLib/Hardware/Gpu/AmdGpu.cs

F20 - IntelDiscreteGpu defines GPU Core Temperature and GPU Package and GPU Total Power.
It calculates power from energy and time differences.
Some failed telemetry reads return without a new sample.
https://raw.githubusercontent.com/LibreHardwareMonitor/LibreHardwareMonitor/v0.9.6/LibreHardwareMonitorLib/Hardware/Gpu/IntelDiscreteGpu.cs

| Requirement | Library coverage and limit |
| --- | --- |
| R01 | CPU Package for Intel; appropriate Tdie path for supported AMD CPUs; F16-F17 |
| R02 | Six Astral pin-current sensors only on the listed path; F18; reject an incomplete set |
| R03 | GPU Core on the vendor paths; F18-F20; require device binding |
| R04-R05 | U04; no proved equivalent limit and throttle contract |
| R06 | NVIDIA GPU Package is a candidate; AMD ASIC/board scope needs proof; Intel GPU Total needs scope proof |
| R07-R09 | U04; PCIe throughput does not prove generation or lane count |
| R10 | NVIDIA and AMD GPU Hot Spot exist; zero on the noted NVIDIA path is not valid coverage |
| R11 | SoC (SVI2 TFN) for the supported AMD CPU path; not a verdict field |
| R12 | Six Astral pin-voltage sensors on the listed path; F18 |
| R13 | U04; no exact SM-clock equivalence established |

U04 - NOT OPENED: this research did not establish library equivalents for NVIDIA slowdown, throttle, link caps, or compute capability.
It did not prove SM-clock equivalence.
It did not prove universal Intel hot spot or AMD/Intel plug-pin sensors.
Do not infer an unsupported sensor from another vendor's implementation.

Proposed loss accounting:

- Library alone leaves gpu.compute and gpu.pcie not tested for NVIDIA.
- Library alone cannot pass NVIDIA gpu.thermal without a proved throttle field.
- Unsupported CPU sensors leave cpu.temp not tested.
- Unproved board-power scope leaves gpu.loaded not tested when critical.
- Unsupported pin hardware leaves gpu.pin unavailable under its current non-critical rule.
- Adding the library beside nvidia-smi need not remove any existing NVIDIA field.

Freshness risk is material. Repeated Update() calls and fresh script timestamps do not prove fresh device reads.
Do not accept an old sensor.Value merely because the object exists.
Require a per-field success signal or a proved invalidation method before using this route for critical checks.
A later validation pass should interrupt a provider and confirm that stale values cannot pass.
Constant values can be real. A change requirement alone is not a sound freshness test.

### 2. Windows data with no extra sensor tool

F21 - Win32_TemperatureProbe does not populate CurrentReading in current WMI implementations.
Its documented unit is tenths of C.
Do not use it as a live CPU source.
https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-temperatureprobe

F22 - CIM_NumericSensor is an abstract parent class.
Its schema does not establish a concrete GPU provider.
https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/cim-numericsensor

F23 - Win32_VideoController's documented properties do not include live GPU temperature or board draw.
PowerManagementSupported is not a watt reading.
https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-videocontroller

F24 - Windows thermal-zone counters expose Temperature in Kelvin, passive limit, and throttle reason.
The documentation gives examples where a zone covers several devices.
A zone temperature does not by itself identify CPU package temperature.
https://learn.microsoft.com/en-us/windows-hardware/design/device-experiences/examples--requirements-and-diagnostics

F25 - D3DKMT_ADAPTER_PERFDATA is a native Windows GPU performance structure.
Temperature uses tenths of C.
Power uses tenths of a percentage, not watts.
Do not label that Power member as board draw in W.
This is an extra candidate, not a CIM class.
https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/d3dkmthk/ns-d3dkmthk-_d3dkmt_adapter_perfdata

F26 - D3DKMTQueryAdapterInfo reads from an adapter handle and returns NTSTATUS.
It is exposed through Gdi32.dll.
Device removal and invalid parameters have distinct error results.
https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/d3dkmthk/nf-d3dkmthk-d3dkmtqueryadapterinfo

U05 - NOT OPENED: no primary page opened here established the exact MSAcpi_ThermalZoneTemperature schema and conversion.
The usual root/wmi class and CurrentTemperature recipe remain unapproved for this build.
The exact Win32_PerfFormattedData_Counters_ThermalZoneInformation schema also remains unverified.
The attempted Microsoft schema address failed.
Use F24 only for the documented thermal-zone counter semantics.

U06 - NOT OPENED: no opened maker page establishes a built-in WMI GPU temperature or GPU watt provider.
No exhaustive claim about all OEM or vendor WMI providers is made.
No page established universal access rights or freshness for the proposed Windows queries.
Use the current engine's elevated context for later investigation.

Packaging and licence answer:
No new asset is proposed for Windows classes or Gdi32.dll.
There is no separate release page, asset size, or Framework folder for this route.
Use the target Windows installation; do not download Windows DLLs through GET-TOOLS.
U07 - NOT OPENED: the target Windows licence terms and every OEM provider's terms were not opened.
No independent redistribution permission is claimed.

Proposed call sequence, not an executed recipe:
Use Get-CimInstance for a documented concrete provider.
Use Get-Counter for documented thermal-zone counters.
Neither route has Computer.Open(), group switches, or a shared Close() call.
For native GPU data, bind an adapter, query its performance structure, check NTSTATUS, then release the handle.
U08 - NOT OPENED: the complete native adapter-open and close sequence was not established.
Do not build that wrapper from this partial recipe.

Coverage decision:
R01-R02 and R04-R09 have no proved equivalent through this route.
R03 has a native temperature candidate, subject to hardware support and mapping proof.
R10-R13 have no proved equivalent here.
Windows-only acquisition therefore leaves cpu.temp, gpu.loaded, gpu.compute, and NVIDIA gpu.pcie not tested.
NVIDIA gpu.thermal still lacks R05. Other-vendor gpu.thermal needs a proved R03 sample.
gpu.pin remains unavailable.
OEM thermal zones cannot silently substitute for CPU package or GPU core.

For later freshness proof, require provider availability, field units, target identity, and repeated successful acquisitions.
A returned constant or zero does not establish that firmware reports a live package sensor.
There is no extra driver installation proposed.
U09 - NOT OPENED: no current maker statement certifies all built-in or vendor display drivers against every security policy.

### 3. Vendor tools and driver APIs

#### NVIDIA nvidia-smi

F27 - NVIDIA documents CSV output for scripts, unsupported fields as N/A, and device selection by PCI bus ID.
It documents temperature, slowdown temperature, thermal events, PCIe information, and power reporting.
Board power readings use W; average and instantaneous readings differ.
The CLI format is not guaranteed backward compatible.
https://docs.nvidia.com/deploy/nvidia-smi/index.html

F28 - NVIDIA's opened customer licence permits installation and use for the customer's own enterprise.
It does not establish a general Windows redistribution grant.
Keep the utility with its installed driver.
https://www.nvidia.com/content/DriverDownloads/licence.php?lang=us

K09 - NOT OPENED; local engine/phases.ps1.
The current logger queries timestamp, temperature.gpu, power.draw, clocks.sm, pcie.link.gen.current, and pcie.link.width.current.
It also queries clocks_event_reasons.hw_thermal_slowdown, with an older-name fallback.
It queries compute_cap and maximum link data separately.

Proposed sequence:
Select the claimed NVIDIA adapter by PCI bus ID.
Call nvidia-smi -i with --query-gpu and --format=csv,noheader,nounits.
Use the K09 fields only after the installed version confirms support.
Use -q -d TEMPERATURE for the slowdown report.
Use bounded one-shot calls for each sample. Check exit status and each field independently.
There is no library group switch, Open(), Update(), or Close().
Each query process ends after its response.

U10 - NOT OPENED: a universal non-admin Windows query guarantee was not established.
The full driver's current version, date, package name, and size were not researched for every supported card.
There is no standalone download selected for GET-TOOLS.
The exact installed driver and its security-policy outcome remain unverified.
No extra driver installation is proposed when the existing driver supplies the required fields.

Coverage:
R03-R09 are candidates through the existing fields and F27.
R01-R02 and R11-R12 have no established coverage.
R10 is not a guaranteed hot-spot replacement. R13 remains a logged field.
U11 - NOT OPENED: no per-pin query or universal hot-spot field was proved in the opened NVIDIA documentation.
NVIDIA-only acquisition leaves cpu.temp not tested and gpu.pin unavailable.
Any unsupported R03-R09 member keeps its dependent result from passing.
Preserve the existing 90 C fallback for R04. Do not invent false for R05.

For later freshness proof, require a successful new query during each sample interval.
Reject N/A, NaN, infinity, empty values, wrong GPUs, and old files.
Keep partial field failures visible.
Do not treat one missing field as evidence that every other field is missing.
Do not mix an idle adapter's temperature with another adapter's power.

#### AMD: driver API, not a proved driver-only Windows CLI

F29 - AMD SMI's current page describes Linux bare-metal and Linux guest support.
It identifies experimental WSL2 support.
It does not establish a normal Windows Radeon driver-only CLI.
https://rocm.docs.amd.com/projects/amdsmi/en/latest/

F30 - AMD's ADLX repository supplies a performance-monitoring API and samples.
Its samples require an ADLX-compatible AMD GPU driver.
The repository identifies a separate SDK licence agreement.
https://github.com/GPUOpen-LibrariesAndSDKs/ADLX

U12 - NOT OPENED: ADLX licence text could not be read through the PDF source address.
Script use, automated SDK download, redistribution, exact package version, date, size, and rights remain unverified.
No compatible Framework DLL asset or public driver-only Windows CLI was proved.
The complete initialization, supported-metrics, polling, release, and termination sequence remains unverified.
Do not add Python, WSL, an AI agent, or compiled samples for this pass.

Coverage decision:
The library's AMD ADL path in F19 is the better researched implementation candidate.
A separate ADLX adapter has no approved R01-R13 coverage in this pass.
Alone it cannot prevent cpu.temp, gpu.thermal, or gpu.loaded from becoming not tested.
gpu.pin stays unavailable. NVIDIA-only rows do not become AMD requirements.
Future proof must check metric support, result codes, device identity, timestamps, and board-versus-chip power.
No extra driver is proposed beyond the compatible display driver.
Driver block status remains U09.

#### Intel: IGCL and the separately distributed XPU-SMI

F31 - Intel distributes IGCL binaries with its graphics driver.
The public repository provides headers and wrapper code.
Performance and telemetry APIs require a 64-bit application.
https://github.com/intel/drivers.gpu.control-library

F32 - Intel's Control API licence permits use and redistribution on Intel platforms, subject to notices and other conditions.
This supports a custom caller on Intel hardware.
It does not make a Windows driver package a generic checker dependency.
https://raw.githubusercontent.com/intel/drivers.gpu.control-library/master/LICENSE

F33 - IGCL documents ctlInit, ctlClose, and ctlPowerTelemetryGet.
The telemetry call returns the same data for calls less than 50 ms apart.
The telemetry structure includes supported flags, timestamp, GPU energy, and current GPU temperature.
GPU energy differences divided by elapsed seconds give average chip power.
https://intel.github.io/drivers.gpu.control-library/Control/api.html

F34 - Intel provides XPU-SMI as a separate download.
The current README targets Arc Pro and lists Windows Server 2022 and 2025 with limited features.
This does not prove a CLI included with every Windows Arc driver.
https://github.com/intel/xpumanager

Proposed IGCL sequence:
Load the installed driver interface through a correctly declared native wrapper.
Call ctlInit. Select the intended adapter.
Call ctlPowerTelemetryGet repeatedly.
Check return codes and each bSupported flag.
Require increasing device timestamps for energy calculations.
Call ctlClose after releasing owned resources.
There is no hardware-group switch or managed Computer class.

U13 - NOT OPENED: the complete IGCL wrapper declarations, enumeration sequence, and non-admin guarantees were not established.
No Framework DLL asset is selected.
Current display-driver version, date, size, and security-policy status remain target-dependent and unverified.
The exact XPU-SMI Windows asset, size, release date, and licence were not opened.
Do not add XPU-SMI to GET-TOOLS from this partial evidence.

Coverage:
R03 is a candidate through IGCL. R06 needs proved whole-board scope, not chip energy alone.
The F20 library implementation is another candidate.
R01-R02, R04-R05, and R07-R13 lack an equivalent contract in this Intel research.
An Intel-only adapter leaves cpu.temp not tested and gpu.pin unavailable.
It leaves gpu.loaded not tested until whole-board draw is proved.
The current non-NVIDIA gpu.thermal branch can use only a proved GPU temperature sample.
No additional kernel driver is proposed beyond Intel's compatible display driver.
Do not assert that driver-only means every field is supported.

### 4. HWiNFO shared memory within the documented limit

F35 - Free HWiNFO shared memory stops after 12 runtime hours and needs manual enabling again.
Pro has unlimited shared memory.
Automatic command-line sensor logging is a Pro feature.
https://www.hwinfo.com/licenses/

F36 - The maker documents SensorsSM=1 in HWiNFO64.INI under Settings.
The answer dates from 2026-02-22.
The maker confirms deactivation after 12 hours in the same thread.
https://www.hwinfo.com/forum/threads/settings-tab-not-opening.11030/

F37 - The maker offers shared-memory specifications under specific conditions.
The published conditions require unconditional freeware without advertising or monetization.
They require the interface portion to remain binary and closed source.
The opening maker post dates from 2011-08-03.
This conflicts with publishing a source adapter under the checker's planned open-source design.
Ask the maker for current written terms before implementation.
https://www.hwinfo.com/forum/threads/shared-memory-support.18/

F38 - The HWiNFO EULA prohibits automation that circumvents edition limits.
Embedding or bundling requires explicit approval.
It restricts sharing licence keys.
Downloading a file separately does not establish permission to integrate it.
https://www.hwinfo.com/files/license.pdf

F39 - The download page lists HWiNFO 8.60 and a portable package for x86, x64, and ARM64.
The release history dates 8.60 to 2026-11-10.
Release page: https://www.hwinfo.com/download/
Date: https://www.hwinfo.com/version-history/

F40 - The maker says HWiNFO requires administrator rights.
The opened reply dates from 2026-03-30.
https://www.hwinfo.com/forum/threads/auto-logging-save-to-file.10641/

F41 - An older maker statement describes HWiNFO's kernel driver and administrator enforcement since v5.79.
It dates from 2018-03-29.
It does not identify the current 8.60 driver build.
https://www.hwinfo.com/forum/threads/incorrect-driver-version.4795/

U14 - Package verification, November 19, 2026. The publisher-listed SAC mirror supplied hwi_860.zip, 20,469,541 bytes. The archive root held Windows executables for x86, x64 and ARM64. Fresh setup copied the x64 executable, build 8.60-6120, 11,552,232 bytes, and verified its REALiX signature and pinned SHA-256. The kernel driver version and behavior on seller hardware remain unverified. [Official download page](https://www.hwinfo.com/download/) and package evidence (`setup/tool-integrity.json` in the application source).
No managed Framework DLL is needed for CSV or shared-memory reading.
Current Defender and vulnerable-driver status, and any separate driver setup need, remain unverified.
The ordinary download page alone does not explicitly approve this checker's GET-TOOLS integration.

U15 - NOT OPENED: no maker-approved shared-memory struct layout or PowerShell call sequence was obtained.
The map name, signature, version checks, offsets, units, poll timestamp, and close sequence remain unresolved.
No layout copied from another project is approved here.
The SDK page is not a grant to use an unrelated shared-memory layout.

U16 - NOT OPENED: no opened maker page guarantees the exact HWiNFO labels for R01-R13 on every card.
CPU package, GPU core, hot spot, board power, and pin-current/voltage labels need target-specific mapping.
K01 contains parser expectations, not maker-confirmed universal sensor names.
Shared memory cannot create a sensor that the card does not expose.

Proposed coverage and loss:
Treat R01-R03, R06, and R10-R12 as possible only after F37 terms and U15-U16 are resolved.
Do not assume R04-R05 or R07-R09 have equivalent exported records.
With this adapter unapproved, cpu.temp and dependent GPU results remain not tested without another source.
gpu.pin stays unavailable when unreported.
No automatic re-enable loop, timer reset, forced restart, downgrade, or patch is proposed.
If sharing expires during a load, reject later missing samples and report not tested.
Manual re-enabling remains manual.
Do not rewrite SensorsSM repeatedly to turn limited sharing into unlimited sharing.

Freshness proof must validate the maker-approved header, record bounds, producer state, and advancing poll marker.
A memory map that still exists after the producer exits must not count as live data.
These are proposed conditions. U15 means they are not an implemented contract.

### 5. Buyer-owned HWiNFO Pro

F42 - Engineer permits one user on unlimited computers, including commercial use.
Personal permits one user on five computers and excludes commercial use.
Corporate binds the licence to one computer.
Engineer is the licence type that fits one person visiting many sale PCs.
https://www.hwinfo.com/files/license.pdf

F43 - The maker advertises subscriptions from USD 29 and lifetime licences from USD 199.
These are starting prices, not an Engineer quote.
The checkout pages opened here select Personal at USD 29 yearly or USD 199 lifetime, before tax.
Maker page: https://www.hwinfo.com/licenses/
Yearly checkout: https://secure.2checkout.com/order/checkout.php?CARD=2&CART=1&CLEAN_CART=1&DESIGN_TYPE=2&ORDERSTYLE=nLW04pWphLk%3D&PRODS=33854392&QTY=1
Lifetime checkout: https://secure.2checkout.com/order/checkout.php?CARD=2&CART=1&CLEAN_CART=1&DESIGN_TYPE=2&ORDERSTYLE=nLW04pWphLk%3D&PRODS=39842040&QTY=1

U17 - NOT OPENED: an exact current Engineer price could not be obtained from the maker checkout.
Its option-edit pages returned an empty cart.
Do not publish the Personal price as the Engineer price.
Obtain an Engineer quote before an owner purchase decision.

F44 - A maintenance subscription preserves perpetual use of versions issued within its maintenance period.
Later versions need renewed coverage.
Lifetime covers future updates.
Activation uses a licence key file received by email.
https://www.hwinfo.com/licenses/

F45 - The maker documents -l followed by a filename for automatic logging.
It also documents -poll_rate=n, -log_delay=n, -max_time=n, and log formats.
The CLI page says this interface requires Pro.
The maker advises non-forced taskkill to allow log flushing.
https://www.hwinfo.com/forum/threads/supported-command-line-parameters-in-hwinfo64-pro.8549/

F46 - The maker links sensors-only startup behavior to Auto Start and welcome-screen settings.
The older answer identifies HWiNFO64.INI and SensorsOnly=0 for disabling sensors-only mode.
It does not establish a complete current unattended startup recipe.
https://www.hwinfo.com/forum/threads/how-to-see-the-system-info-summary.2643/

Proposed PowerShell sequence:
Check private licence coverage before using the CLI feature.
Start the supported HWiNFO launcher with -l and an explicit, new, writable CSV path.
Set a documented poll period and maximum duration.
Wait for valid current-run rows. Read each required field by target identity and unit.
Poll and aggregate only samples within the load phases.
Request the documented non-forced stop. Wait for the final file flush.
There is no managed Computer.Open(), group flag, or Update() API for this CLI route.

F39-F41 and U14 also apply to Pro's package, driver, rights, and size.
The Pro key does not turn the executable into a .NET Framework library.
Keep downloaded files and the buyer's key outside the repository.
GET-TOOLS download and integration permission remain a maker question under F38.

U18 - NOT OPENED: a clean-profile, no-click 8.60 startup and launcher command were not proved.
The exact INI recipe, exit codes, first-run dialogs, and field-level freshness contract remain unverified.
F45 proves a supported automatic logging feature. It does not prove this checker's whole launch sequence.

Coverage and loss:
R01-R03, R06, and R10-R12 remain hardware-dependent candidates.
R04-R05 and R07-R09 still need a verified mapping or nvidia-smi.
U16 applies to the precise column names.
No result must be lost merely because Pro replaces manual logging on the same supported hardware.
Absent CPU data still gives cpu.temp not tested.
Absent required GPU data still fails gpu.thermal, gpu.loaded, gpu.pcie, or gpu.compute as applicable.
gpu.pin retains its current unavailable behavior when the card reports no pin current.
Never replace six missing pin currents with total connector current divided by six.

Freshness proof should bind logs to one run, process, target, and time window.
Require new complete rows across the selected load phases.
Reject a stopped log even if its historical maximum looks safe.
Do not accept a running HWiNFO process as logging proof.

### 6. Extra candidate: licensed HWiNFO SDK

F47 - HWiNFO offers a quiet library with hardware inventory and sensor APIs.
Its SDK page asks developers to contact the maker for details and pricing.
https://www.hwinfo.com/sdk/

U19 - NOT OPENED: SDK price, redistribution terms, exact release asset, size, runtime ABI, driver, and rights remain unresolved.
Its call sequence and exact sensor identifiers remain unresolved.
It has no approved R01-R13 coverage in this pass.
This is a possible commercial integration route if the owner wants broad sensors without the HWiNFO window.
Do not substitute a buyer's Pro licence for an SDK integration licence.
No SDK download or purchase occurred.

## Part 3: a proposal

This table proposes source order after the stated proof conditions pass.
It does not claim that an adapter is ready.
Use the same critical flags and limits from Part 1.
The second source must cover the full load interval.
Do not start a fallback after load and use its idle sample as a load maximum.

| Value from Part 1 | Best source for no tool click | Second source | When neither source supplies proved data |
| --- | --- | --- | --- |
| R01 CPU package maximum | LibreHardwareMonitor Framework build, with working PawnIO and per-field freshness proof | Buyer-owned Pro CSV | cpu.temp not tested; critical fail; offer manual HWiNFO route |
| R02 all plug-pin currents | LibreHardwareMonitor only for F18's exact supported path, after six-pin and freshness proof | Pro CSV on supported cards | gpu.pin unavailable under current rule; never pass |
| R03 GPU core temperature | NVIDIA: nvidia-smi; AMD/Intel: proved library sensor | Pro CSV; native Windows GPU temperature only after a separate mapping proof | gpu.thermal not tested; critical fail |
| R04 NVIDIA slowdown limit | nvidia-smi with absolute-C field validation | Pro only if a matching limit is proved | Keep current 90 C fallback; never substitute a T.Limit margin |
| R05 NVIDIA thermal slowdown history | nvidia-smi over the whole load interval | Pro only after equivalent flag and sampling proof | gpu.thermal fails; do not invent false |
| R06 GPU board draw maximum | NVIDIA: nvidia-smi; AMD/Intel: library only after board-scope proof | Pro CSV with proved board scope | gpu.loaded not tested; fail when profile power makes it critical |
| R07 observed PCIe generation and lanes | NVIDIA nvidia-smi during load | Pro only after both live fields are proved | NVIDIA gpu.pcie not tested; fail; retain other vendors' warning |
| R08 supported PCIe generation and lanes | NVIDIA nvidia-smi | Pro only after both capability fields are proved | Same result as R07 |
| R09 compute capability | NVIDIA nvidia-smi | No approved second source | gpu.compute not tested with a specification; retain missing-spec warning and other-vendor omission |
| R10 GPU hot spot | Pro only after target-specific mapping | Library when supported; reject F18's zero path | Display not tested; no new verdict rule |
| R11 CPU SoC voltage | Supported library CPU path | Pro CSV | Display not tested; no new verdict rule |
| R12 each plug-pin voltage | F18 library path with all six pins proved | Pro CSV on supported cards | Display not tested; no new verdict rule |
| R13 GPU SM clock | Existing nvidia-smi field, after installed-version support check | No approved equivalent | Display not tested; no new verdict rule |
| Other evidence in K06 | Keep the existing dedicated evidence sources | Their existing failure paths | Keep each current critical failure and warning |

First, bind the intended parts and check required fields before load.
Use nvidia-smi for NVIDIA fields and a proved library adapter for CPU and supported GPU sensors.
Use private Pro logging for gaps when the buyer owns the proper licence.
Select a source before load and keep its evidence across every required phase.
Keep missing critical values as not tested.
Offer manual HWiNFO when only that route supplies a needed field.
Do not select free shared memory until the maker resolves its interface terms and supplies the supported layout.
Use no AI program for acquisition or verdicts.

Proposed build gates:

1. Verify the archive layout, dependencies, Framework loading, and required PawnIO version in a later authorized pass.
2. Decide whether installing PawnIO on a seller's PC fits the portable product.
3. Prove field freshness under provider failure. If that proof fails, retain Pro or manual HWiNFO.
4. Prove per-model power scope and temperature meaning. Do not map by a vague name alone.
5. Preserve target identity and every critical missing-data failure.
6. Obtain the Engineer price and resolve HWiNFO integration terms before recommending a purchase.
7. Verify a clean first launch separately. No such launch was authorized here.

ponytail: this research establishes source candidates, not safe live deployment or universal sensor coverage.
