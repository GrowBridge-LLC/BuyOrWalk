# BuyOrWalk

Buying a used graphics card this weekend? Looking at an entire tower? BuyOrWalk helps you check the parts in the deal and see which measurements support a purchase. You can practice the whole visit here before meeting the seller.

**[Open the illustrated buyer guide](docs/guide/Home.md)** or go straight to the [ten-screen tour](docs/guide/Screenshots.md). The pictures come from the Windows app running simulated inspections.

![Inspector showing the assembled PC, the selected GPU check and its recent readings](docs/img/inspection-overview.png)

### Try a visit from your desk

1. **Before you leave**, check [Releases](https://github.com/GrowBridge-LLC/BuyOrWalk/releases) for a Windows preview ZIP. When it’s available, extract the whole ZIP and open **Set up kit.wsf** on a connected Windows PC. The [setup guide](docs/guide/Installation-and-first-inspection.md) shows the USB space estimate and which tools to prepare.
2. **At the seller’s PC**, get the owner’s permission and open **Inspect PC.wsf**. Choose the GPU, a combination of parts or the whole PC. If you’re buying a drive that still holds the owner’s files, leave capacity writes off. [Practice with a GPU, RAM kit or used drive](docs/guide/Buyer-guide.md#three-visits-you-can-rehearse).
3. **Before you pay**, open the results. See what passed, what failed and what still needs evidence. You choose a cleanup plan during onboarding. Select **Ask** to decide after reading the saved report. [Read a result](docs/guide/Results-and-evidence.md) · [Reopen a report](docs/guide/Reports-and-support.md).

![Six GPU gauges showing temperature, power, fan speed and load history](gui/help/gauges.png)

In this example, the GPU core reads **72 °C** against a **90 °C** limit. The fan reads **1,650 RPM** and says **no limit set**. Its 0–4,000 RPM range is the scale of the dial. The line beneath each dial shows recent readings. [Explore the dashboard and gauges](docs/guide/Dashboard.md).

**Away from Wi-Fi?** In the dashboard, open **Help** and search for **first inspection walkthrough**. It works offline. From a browser you can also open the [GitHub Wiki](https://github.com/GrowBridge-LLC/BuyOrWalk/wiki). While its first page is being set up, use the [complete guide in this repository](docs/guide/Home.md).

The application and prepared Windows kit are in release testing. If no Windows preview ZIP is listed under **Assets**, the illustrated tour is available now. [Check release availability](https://github.com/GrowBridge-LLC/BuyOrWalk/releases) · [See the roadmap](docs/guide/Roadmap.md).

[How the three original gallery images are verified](docs/PUBLICATION.md) · [GPU data sources and license notices](docs/research/GPU-DATA-LICENSES.md) · [Project license](LICENSE)
