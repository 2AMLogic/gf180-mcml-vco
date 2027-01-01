# Revision 2 frequency and stress survey

This experiment measures revision 2 of the re-centred fingered ring with code 0 and 5160.637 µA set at every required PVT combination. The DUT SHA-256 is `63dff03d1589d679dd23fb66a1b428878e3c2848abf08af6507651a32072c628`. The transient runs from 0 to 41 ns with a maximum step of 3.125 ps and one 5 µA start-up kick. The counter measures the 0°/180° differential pair over 16–40 ns with the DR-004 late-persistence rule. All 172 monitored devices include the two external bias mirrors. [Layout and physical verification](../../layout/fingered-core/) · [Frozen inputs and measurements](corners/20270101-000301-50f463b/) · [Per-point verdicts and PDK limit sources](records/20270101-000301-50f463b.md)

| Rail | Corners | Sustained | All stress checks pass | Both, above 2.5794140625 GHz at this step |
|---:|---:|---:|---:|---:|
| 2.97 V | 45 | 38 | 45 | 38 |
| 3.30 V | 45 | 38 | 45 | 38 |
| 3.63 V | 45 | 38 | 0 | 0 |

At 2.97 V, −40 °C and `ss_res_max`, revision 2 reaches 2.973183531 GHz at this setting. At 125 °C, all five MOS corners with minimum resistors, plus `ss` and `sf` with typical resistors, fail persistence on each rail. The maximum over other operating settings remains unresolved.

At 3.63 V all 45 points exceed the 3.63 V gate-to-bulk limit. The worst is 3.6300824074 V at `fs_res_min`, 25 °C. The same rail has 36 points above the gate/drain limit, three above gate/source, 37 above resistor terminal/substrate and eight above HRES.11's 1.5 mA limit at this 1.5 µm width. Resistor current peaks at 1.659337393 mA at `ff_res_min`, −40 °C. At typical MOS/resistors and 25 °C the counter reads 4.105456763 GHz while `XM147` reaches 3.630063584 V gate/bulk. The compact file retains each model's worst device and value per metric at every point. The Markdown record names the individual excursions.

These single-step samples motivated the PMOS source and well feeds and the revised sizing used for the [row 3 step pairs](../top-frequency-row3/). The [earlier 93 fine-step candidates](../max-frequency-fingered-recentred-fine/) used revision 1.

From the repository root, reproduce the survey with ngspice-47 and the pinned gf180mcuD PDK. Its nonzero result reports the measured stress failures.

```sh
python3 -m sim.harness.cli run sim/top-frequency-rev2 --jobs 4 --num-threads 1 --evidence-form compact
```
