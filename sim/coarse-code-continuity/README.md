# coarse-code-continuity

Whether the coarse load codes give continuous tuning, and whether the tuning slope keeps one sign over the range a loop would use, at the corners of the matrix recorded so far (issue #7), at schematic level: the exported netlist with the switched PMOS load fingers ([`design/netlist/vco_core_pfet_fingers.spice`](../../design/netlist/vco_core_pfet_fingers.spice), the upstream schematic as drawn) at every load code from 0 to 31, each over 46 tail currents. 79 of the 135 corners are recorded, one record each: tt, typical resistors, 25 °C, 3.30 V; ss, high resistors, 125 °C, 2.97 V; ff, low resistors, −40 °C, 3.63 V; ss, high resistors, −40 °C, 2.97 V; ff, low resistors, 125 °C, 3.63 V; tt, typical resistors, 125 °C, 2.97 V; tt, typical resistors, −40 °C, 2.97 V; tt, typical resistors, −40 °C, 3.30 V; tt, typical resistors, 25 °C, 3.63 V; tt, typical resistors, −40 °C, 3.63 V; tt, typical resistors, 25 °C, 2.97 V; tt, typical resistors, 125 °C, 3.30 V; tt, typical resistors, 125 °C, 3.63 V, which completes the row of tt transistors and typical resistors; ss, high resistors, 25 °C, 3.30 V; ss, high resistors, 25 °C, 2.97 V; ss, high resistors, 25 °C, 3.63 V; ss, high resistors, −40 °C, 3.30 V; ss, high resistors, 125 °C, 3.30 V; ss, high resistors, −40 °C, 3.63 V; ss, high resistors, 125 °C, 3.63 V, which completes the row of ss transistors and high resistors; ff, low resistors, −40 °C, 2.97 V; ff, low resistors, −40 °C, 3.30 V; ff, low resistors, 25 °C, 2.97 V; ff, low resistors, 25 °C, 3.30 V; ff, low resistors, 25 °C, 3.63 V; ff, low resistors, 125 °C, 2.97 V; ff, low resistors, 125 °C, 3.30 V, which completes the row of ff transistors and low resistors; tt, low resistors, −40 °C, 2.97 V; tt, low resistors, −40 °C, 3.63 V; tt, low resistors, 25 °C, 2.97 V; tt, low resistors, 25 °C, 3.30 V; tt, low resistors, 125 °C, 2.97 V; tt, low resistors, 125 °C, 3.30 V; tt, low resistors, 125 °C, 3.63 V; tt, low resistors, 25 °C, 3.63 V; tt, high resistors, −40 °C, 3.30 V; tt, high resistors, −40 °C, 3.63 V; tt, low resistors, −40 °C, 3.30 V, which completes the row of tt transistors and low resistors; tt, high resistors, 25 °C, 2.97 V; tt, high resistors, 25 °C, 3.30 V; tt, high resistors, 25 °C, 3.63 V; tt, high resistors, −40 °C, 2.97 V; tt, high resistors, 125 °C, 2.97 V; tt, high resistors, 125 °C, 3.30 V; tt, high resistors, 125 °C, 3.63 V, which completes the row of tt transistors and high resistors; ff, typical resistors, −40 °C, 2.97 V; ff, typical resistors, −40 °C, 3.30 V; ff, typical resistors, −40 °C, 3.63 V; ff, typical resistors, 25 °C, 2.97 V; ff, typical resistors, 25 °C, 3.30 V; ff, typical resistors, 25 °C, 3.63 V; ff, typical resistors, 125 °C, 2.97 V; ff, typical resistors, 125 °C, 3.63 V; ff, high resistors, −40 °C, 2.97 V; ff, high resistors, −40 °C, 3.30 V; ff, high resistors, −40 °C, 3.63 V; ff, high resistors, 25 °C, 2.97 V; ff, high resistors, 25 °C, 3.30 V; ff, high resistors, 25 °C, 3.63 V; ff, high resistors, 125 °C, 2.97 V; ff, high resistors, 125 °C, 3.30 V; ff, high resistors, 125 °C, 3.63 V, which completes the row of ff transistors and high resistors; ss, typical resistors, −40 °C, 2.97 V; ss, typical resistors, 25 °C, 3.63 V; ss, typical resistors, −40 °C, 3.30 V; ss, typical resistors, −40 °C, 3.63 V; ff, typical resistors, 125 °C, 3.30 V, which completes the row of ff transistors and typical resistors; ss, typical resistors, 125 °C, 2.97 V; ss, typical resistors, 25 °C, 2.97 V; ss, typical resistors, 25 °C, 3.30 V; ss, typical resistors, 125 °C, 3.30 V; ss, typical resistors, 125 °C, 3.63 V, which completes the row of ss transistors and typical resistors; ss, low resistors, −40 °C, 2.97 V; ss, low resistors, −40 °C, 3.30 V; ss, low resistors, −40 °C, 3.63 V; ss, low resistors, 25 °C, 2.97 V; ss, low resistors, 25 °C, 3.30 V; ss, low resistors, 25 °C, 3.63 V; ss, low resistors, 125 °C, 2.97 V. The fastest of them is recorded a second time at the manifest's step and once at half of it, for the time-step check. The other 56 are not yet run, and nothing on this page says anything about them. Everything here is schematic level, with no layout parasitics, and not a spec result: the [spec](../../spec/target-spec.md) rows 4 and 5 name the extracted netlist, which is issue #8. [`diagnostics/tuning_continuity.py`](diagnostics/tuning_continuity.py) reads each record into every code's lock ranges (DR-006), the tail currents between which the slope changes sign, whether the codes' frequency spans meet, and the lowest frequency reached without a gap from the corner's top (DR-005).

**In two lines.** Under the bench’s provisional counting rule, at seventy-nine corners -- the typical corner, the slowest corner, the fastest corner, the slow process cold, the fast process hot, the typical process hot, the typical process cold at 2.97 V, the typical process cold at 3.30 V, the typical process cold at 3.63 V, the typical process at 25 °C and 3.63 V, the typical process at 25 °C and 2.97 V, the typical process hot at 3.30 V, the typical process hot at 3.63 V, the slow process at 25 °C and 3.30 V, the slow process at 25 °C and 2.97 V, the slow process at 25 °C and 3.63 V, the slow process cold at 3.30 V, the slow process hot at 3.30 V, the fast process cold at 2.97 V, the fast process cold at 3.30 V, the fast process at 25 °C and 2.97 V, the fast process at 25 °C and 3.30 V, the fast process at 25 °C and 3.63 V, the fast process hot at 2.97 V, and the fast process hot at 3.30 V, the typical process with low resistors, cold, at 2.97 V, cold, at 3.63 V, at 25 °C and 2.97 V, at 25 °C and 3.30 V, hot, at 2.97 V, hot, at 3.30 V, hot, at 3.63 V, at 25 °C and 3.63 V and cold, at 3.30 V, the typical process with high resistors, cold, at 3.30 V, cold, at 3.63 V, at 25 °C and 2.97 V, at 25 °C and 3.30 V, at 25 °C and 3.63 V, cold, at 2.97 V, hot, at 2.97 V, hot, at 3.30 V and hot, at 3.63 V, the fast process with typical resistors, cold, at 2.97 V, cold, at 3.30 V, cold, at 3.63 V, at 25 °C at 2.97 V, 3.30 V and 3.63 V and hot, at 2.97 V, 3.30 V and 3.63 V, the fast process with high resistors, cold, at 2.97 V, 3.30 V and 3.63 V, at 25 °C and hot, at 2.97 V, 3.30 V and 3.63 V, the slow process with low resistors, cold, at 2.97 V and 3.30 V, at 25 °C at 2.97 V and 3.30 V, hot, at 2.97 V, and the slow process with typical resistors, cold, at 2.97 V and 3.30 V, at 25 °C at 2.97 V and 3.30 V, hot, at 2.97 V and 3.30 V -- every code from 0 to 30 has a lock range at sixty-two of them, with a minimum and a maximum in tail current except where [What the codes do](#what-the-codes-do) says one is not inside the grid or the ratings, and code 31 never oscillates; at the typical process at 3.63 V, at 25 °C, cold and hot, code 30 has no rated lock range, 354 points at 25 °C and 311 cold of codes 7, 12 to 15 and 17 to 30 and 388 points hot of codes 12 to 30 are outside the ratings, the take-off outputs reaching 3.6407, 3.6414 and 3.6396 V, 10.7, 11.4 and 9.6 mV above the supply, so the rated span from the top ends at 0.8530, 0.9496 and 0.6889 GHz, in three gaps each, and counting those points the corners are continuous down to 0.1758, 0.2022 and 0.1490 GHz. The slow process at 25 °C and 3.63 V is of the same kind: code 30 has no rated lock range, 474 points of codes 5 to 7 and 10 to 30 are outside the ratings, the take-off outputs reaching 3.6440 V, 14.0 mV above the supply, so the rated span from the top ends at 0.7776 GHz, in four gaps, and counting those points the corner is continuous down to 0.2625 GHz. The slow process cold at 3.63 V is of the same kind: code 30 has no rated lock range, 421 points of codes 5 to 7 and 10 to 30 are outside the ratings, the take-off outputs reaching 3.6449 V, 14.9 mV above the supply, so the rated span from the top ends at 0.7572 GHz, in three gaps, and counting those points the corner is continuous down to 0.1568 GHz. At the slow process hot at 3.63 V: code 30 has no rated lock range, 530 points of codes 5 to 7 and 9 to 30 are outside the ratings, the take-off outputs reaching 3.6427 V, 12.7 mV above the supply, so the rated span from the top ends at 0.6820 GHz, in four gaps, and counting those points the corner is continuous down to 0.1135 GHz. With typical resistors the slow process is of the same kind at all three temperatures: at 25 °C, code 30 has no rated lock range, 581 points of codes 3 to 30 are outside the ratings, the take-off outputs reaching 3.6441 V, 14.1 mV above the supply, so the rated span from the top ends at 0.8093 GHz, in four gaps, and counting those points the corner is continuous down to 0.2664 GHz; cold, 516 points of codes 4 to 7 and 9 to 30 are outside the ratings, the take-off outputs reaching 3.6449 V, 14.9 mV above the supply, so the rated span from the top ends at 0.8110 GHz, in three gaps, and counting those points the corner is continuous down to 0.3065 GHz; hot, 620 points of codes 3 to 30 are outside the ratings, the take-off outputs reaching 3.6429 V, 12.9 mV above the supply, so the rated span from the top ends at 0.6984 GHz, in four gaps, and counting those points the corner is continuous down to 0.2274 GHz. With low resistors the slow process is of the same kind cold: code 30 has no rated lock range, 637 points of codes 2 to 30 are outside the ratings, the take-off outputs reaching 3.6451 V, 15.1 mV above the supply, so the rated span from the top ends at 0.9370 GHz, in five gaps, and counting those points the corner is continuous down to 0.3105 GHz. With low resistors the slow process is of the same kind at 25 °C: code 30 has no rated lock range, 697 points of codes 1 to 30 are outside the ratings, the take-off outputs reaching 3.6443 V, 14.3 mV above the supply, so the rated span from the top ends at 0.8581 GHz, in four gaps, and counting those points the corner is continuous down to 0.2711 GHz. The typical process with low resistors at 3.63 V is of the same kind at all three temperatures: cold, code 30 has no rated lock range, 400 points of codes 6, 7 and 11 to 30 are outside the ratings, the take-off outputs reaching 3.6415 V, 11.5 mV above the supply, so the rated span from the top ends at 1.1322 GHz, in four gaps, and counting those points the corner is continuous down to 0.2050 GHz; at 25 °C, 450 points of codes 6, 7 and 10 to 30 are outside the ratings, the take-off outputs reaching 3.6408 V, 10.8 mV above the supply, so the rated span from the top ends at 1.0327 GHz, in four gaps, and counting those points the corner is continuous down to 0.1767 GHz; hot, 493 points of codes 6, 7 and 10 to 30 are outside the ratings, the take-off outputs reaching 3.6397 V, 9.7 mV above the supply, so the rated span from the top ends at 0.8231 GHz, in four gaps, and counting those points the corner is continuous down to 0.1495 GHz. The typical process with high resistors at 3.63 V is of the same kind at all three temperatures: cold, code 30 has no rated lock range, 235 points of codes 14, 15 and 18 to 30 are outside the ratings, the take-off outputs reaching 3.6414 V, 11.4 mV above the supply, so the rated span from the top ends at 0.8810 GHz, in three gaps, and counting those points the corner is continuous down to 0.1998 GHz; at 25 °C, 281 points of codes 13 to 15 and 18 to 30 are outside the ratings, the take-off outputs reaching 3.6406 V, 10.6 mV above the supply, so the rated span from the top ends at 0.8202 GHz, in three gaps, and counting those points the corner is continuous down to 0.1747 GHz; hot, 309 points of codes 13 to 15 and 18 to 30 are outside the ratings, the take-off outputs reaching 3.6396 V, 9.6 mV above the supply, so the rated span from the top ends at 0.6633 GHz, in four gaps, and counting those points the corner is continuous down to 0.1482 GHz. At the typical corner the combined span runs from 2.3152 GHz down to 0.1559 GHz without a gap, although the rated spans of codes 23 and 24 miss each other by 87.6 MHz; at the typical process cold at 3.30 V from 2.5227 GHz down to 0.1803 GHz; at the typical process hot at 3.30 V from 2.0683 GHz down to 0.1309 GHz, with no oscillating point outside the ratings; at the fast process cold at 2.97 V from 3.0387 GHz down to 0.2087 GHz, at the fast process cold at 3.30 V from 3.3707 GHz down to 0.2367 GHz, at the fast process at 25 °C and 2.97 V from 2.7624 GHz down to 0.1790 GHz and at the fast process at 25 °C and 3.30 V from 3.0885 GHz down to 0.2045 GHz, each with 9, 5, 3 and 1 points of code 30 outside the ratings that change nothing when counted; at the fast process hot at 2.97 V from 2.4491 GHz down to 0.1511 GHz, with no oscillating point outside the ratings; at the fast process hot at 3.30 V from 2.7541 GHz down to 0.1726 GHz, with no oscillating point outside the ratings; at the typical process with low resistors, hot, at 3.30 V from 2.1009 GHz down to 0.1318 GHz, with no oscillating point outside the ratings; at the typical process with high resistors, cold, at 3.30 V from 2.3941 GHz down to 0.1783 GHz, with 12 points of code 30 outside the ratings that change nothing when counted; at the typical process with high resistors, at 25 °C, at 3.30 V from 2.2279 GHz down to 0.1548 GHz, with 8 points of code 30 outside the ratings that change nothing when counted; at the typical process with high resistors, hot, at 3.30 V from 2.0209 GHz down to 0.1301 GHz, with no oscillating point outside the ratings; at the fast process with typical resistors, cold, at 2.97 V from 2.8746 GHz down to 0.2074 GHz, with 9 points of code 30 outside the ratings that change nothing when counted; at the fast process with typical resistors, cold, at 3.30 V from 3.1733 GHz down to 0.2348 GHz, with 5 points of code 30 outside the ratings that change nothing when counted; at the fast process with typical resistors, at 25 °C, at 2.97 V from 2.6616 GHz down to 0.1779 GHz, with 3 points of code 30 outside the ratings that change nothing when counted; at the fast process with typical resistors, at 25 °C, at 3.30 V from 2.9566 GHz down to 0.2027 GHz, with 1 point of code 30 outside the ratings that changes nothing when counted; at the fast process with typical resistors, hot, at 3.30 V from 2.6883 GHz down to 0.1718 GHz, with no oscillating point outside the ratings; at the fast process with high resistors, cold, at 2.97 V from 2.7136 GHz down to 0.2063 GHz and at 3.30 V from 2.9875 GHz down to 0.2332 GHz, with 9 and 5 points of code 30 outside the ratings that change nothing when counted; at the fast process with high resistors at 25 °C at 2.97 V from 2.5510 GHz down to 0.1769 GHz, with 3 points of code 30 outside the ratings that change nothing when counted, and at 3.30 V from 2.8192 GHz down to 0.2012 GHz; at the fast process with typical resistors, hot, at 2.97 V from 2.4048 GHz down to 0.1507 GHz and with high resistors from 2.3448 GHz down to 0.1503 GHz, and with high resistors, hot, at 3.30 V from 2.6061 GHz down to 0.1710 GHz, with no oscillating point outside the ratings. At each of the other thirty-seven, codes 30 and 29 do not meet: by 1.7 to 35.3 MHz at the twenty-eight slow and typical-process corners -- at the typical process with low resistors by 24.0 MHz cold at 2.97 V, 6.1 MHz cold at 3.30 V, 18.0 MHz at 25 °C and 2.97 V, 1.7 MHz at 25 °C and 3.30 V and 7.5 MHz hot at 2.97 V, and with high resistors by 14.7 MHz cold at 2.97 V, 10.9 MHz at 25 °C at 2.97 V and 2.6 MHz hot at 2.97 V, and at the slow process with typical resistors by 31.5 MHz cold at 2.97 V, 21.6 MHz cold at 3.30 V, 26.3 MHz at 25 °C at 2.97 V, 16.0 MHz at 25 °C at 3.30 V, 17.6 MHz hot at 2.97 V and 8.9 MHz hot at 3.30 V, 35.3 MHz (slow process with low resistors, cold at 2.97 V), 24.4 MHz (slow process with low resistors, cold at 3.30 V), 27.3 MHz (slow process with low resistors, at 25 °C at 2.97 V), 19.0 MHz (slow process with low resistors, at 25 °C at 3.30 V), 18.2 MHz (slow process with low resistors, hot at 2.97 V) -- where the lowest frequency reached without a gap from the top is 0.1677 to 0.3554 GHz, and by more at the fast process at 3.63 V with low resistors, at −40 °C, 25 °C and 125 °C, where 235, 274 and 297 points of codes 14 to 30 are outside the ratings -- the take-off outputs ring up to 8 mV above the 3.63 V supply -- with typical resistors, cold, at 25 °C and hot, where 172 points of codes 15, 20 to 23 and 25 to 30 and 193 and 216 of codes 15 and 19 to 30 are, and with high resistors, cold, at 25 °C and hot, where 130 points of codes 21 to 23 and 26 to 30 and 155 and 165 of codes 21 to 23 and 25 to 30 are, the take-off outputs reaching 3.6382, 3.6377, 3.6368, 3.6383, 3.6375 and 3.6367 V; the lowest such frequencies are 1.0134 GHz at −40 °C, 0.9959 GHz at 25 °C and 1.0241 GHz at 125 °C with low resistors, 0.9441, 0.7598 and 0.9756 GHz cold, at 25 °C and hot with typical resistors, and 0.7990, 0.7256 and 0.8242 GHz cold, at 25 °C and hot with high resistors; counting those points, those nine corners are continuous down to 0.2635, 0.2288, 0.1946, 0.2614, 0.2266, 0.1934, 0.2575, 0.2247 and 0.1924 GHz. The nominal 2.578125 GHz is inside the interval only at the fast process at 3.63 V -- with low resistors, with typical resistors and with high resistors, cold, at 25 °C and hot -- at the typical process cold at 3.63 V, at the typical process with low resistors, cold, at 3.30 V and 3.63 V and at 25 °C at 3.63 V, at the typical process with high resistors, cold, at 3.63 V, and at the fast process with low resistors, cold and at 25 °C at 2.97 V and 3.30 V and hot at 3.30 V, and with typical resistors, cold, at 2.97 V and 3.30 V, at 25 °C at 2.97 V and 3.30 V and hot at 3.30 V, and with high resistors, cold, at 2.97 V and 3.30 V, at 25 °C at 3.30 V and hot at 3.30 V.

## The records

| Record | Corner | Points | Status | What it is |
|---|---|---|---|---|
| [`20261207-010914-d87033f`](records/20261207-010914-d87033f.md) | tt transistors, typical resistors, 25 °C, 3.30 V | 1472 | fail | The typical corner, the upstream author's. |
| [`20261207-010916-d87033f`](records/20261207-010916-d87033f.md) | ss transistors, high resistors, 125 °C, 2.97 V | 1472 | fail | The slowest corner of the top-frequency bench. |
| [`20261207-010915-d87033f`](records/20261207-010915-d87033f.md) | ff transistors, low resistors, −40 °C, 3.63 V | 1472 | fail | The fastest corner of the top-frequency bench. |
| [`20261207-012202-4ace1cb`](records/20261207-012202-4ace1cb.md) | ss transistors, high resistors, −40 °C, 2.97 V | 1472 | fail | The slow process at the other end of the temperature range. |
| [`20261207-012201-4ace1cb`](records/20261207-012201-4ace1cb.md) | ff transistors, low resistors, 125 °C, 3.63 V | 1472 | fail | The fast process, hot, at the high supply. |
| [`20261207-012200-4ace1cb`](records/20261207-012200-4ace1cb.md) | tt transistors, typical resistors, 125 °C, 2.97 V | 1472 | fail | The typical process, hot, at the low supply. |
| [`20261226-105531-f244c2a`](records/20261226-105531-f244c2a.md) | ff transistors, low resistors, −40 °C, 3.63 V | 1472 | fail | The full-step baseline of the time-step check, taken on 2026-12-26 with the current inputs; it repeats record `20261207-010915-d87033f` point for point ([below](#the-time-step-check)). |
| [`20261226-121218-f244c2a`](records/20261226-121218-f244c2a.md) | ff transistors, low resistors, −40 °C, 3.63 V, at half the manifest's maximum time step | 1472 | fail | The half-step record of the time-step check, against the record above it ([below](#the-time-step-check)); it does not count for coverage. |
| [`20261226-160625-8f35a9e`](records/20261226-160625-8f35a9e.md) | tt transistors, typical resistors, −40 °C, 2.97 V | 1472 | fail | The typical process, cold, at the low supply; taken on 2026-12-26 with the current inputs. |
| [`20261226-163043-8f35a9e`](records/20261226-163043-8f35a9e.md) | tt transistors, typical resistors, −40 °C, 3.30 V | 1472 | fail | The typical process, cold, at the nominal supply; taken on 2026-12-26 with the current inputs. |
| [`20261226-171826-8f35a9e`](records/20261226-171826-8f35a9e.md) | tt transistors, typical resistors, 25 °C, 3.63 V | 1472 | fail | The typical process at 25 °C, at the high supply; taken on 2026-12-26 with the current inputs. |
| [`20261226-184751-9cf335f`](records/20261226-184751-9cf335f.md) | tt transistors, typical resistors, −40 °C, 3.63 V | 1472 | fail | The typical process, cold, at the high supply; taken on 2026-12-26 with the current inputs. |
| [`20261226-192158-9cf335f`](records/20261226-192158-9cf335f.md) | tt transistors, typical resistors, 25 °C, 2.97 V | 1472 | fail | The typical process at 25 °C, at the low supply; taken on 2026-12-26 with the current inputs. |
| [`20261226-195720-7d3b7f4`](records/20261226-195720-7d3b7f4.md) | tt transistors, typical resistors, 125 °C, 3.30 V | 1472 | fail | The typical process, hot, at the nominal supply; taken on 2026-12-26 with the current inputs. |
| [`20261226-202522-7d3b7f4`](records/20261226-202522-7d3b7f4.md) | tt transistors, typical resistors, 125 °C, 3.63 V | 1472 | fail | The typical process, hot, at the high supply; taken on 2026-12-26 with the current inputs. |
| [`20261226-214427-01682fd`](records/20261226-214427-01682fd.md) | ss transistors, high resistors, 25 °C, 3.30 V | 1472 | fail | The slow process at 25 °C, at the nominal supply; taken on 2026-12-26 with the current inputs. |
| [`20261226-220451-01682fd`](records/20261226-220451-01682fd.md) | ss transistors, high resistors, 25 °C, 2.97 V | 1472 | fail | The slow process at 25 °C, at the low supply; taken on 2026-12-26 with the current inputs. |
| [`20261226-222420-01682fd`](records/20261226-222420-01682fd.md) | ss transistors, high resistors, 25 °C, 3.63 V | 1472 | fail | The slow process at 25 °C, at the high supply; taken on 2026-12-26 with the current inputs. |
| [`20261226-231927-01682fd`](records/20261226-231927-01682fd.md) | ss transistors, high resistors, -40 °C, 3.30 V | 1472 | fail | The slow process, cold, at the nominal supply; taken on 2026-12-26 with the current inputs. |
| [`20261227-005917-904b495`](records/20261227-005917-904b495.md) | ss transistors, high resistors, 125 °C, 3.30 V | 1472 | fail | The slow process, hot, at the nominal supply; taken on 2026-12-27 with the current inputs. |
| [`20261227-010208-904b495`](records/20261227-010208-904b495.md) | ss transistors, high resistors, −40 °C, 3.63 V | 1472 | fail | The slow process, cold, at the high supply; taken on 2026-12-27 with the current inputs. |
| [`20261227-012355-904b495`](records/20261227-012355-904b495.md) | ss transistors, high resistors, 125 °C, 3.63 V | 1472 | fail | The slow process, hot, at the high supply, which completes the row of ss transistors and high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-012950-904b495`](records/20261227-012950-904b495.md) | ff transistors, low resistors, −40 °C, 2.97 V | 1472 | fail | The fast process, cold, at the low supply; taken on 2026-12-27 with the current inputs. |
| [`20261227-015224-904b495`](records/20261227-015224-904b495.md) | ff transistors, low resistors, −40 °C, 3.30 V | 1472 | fail | The fast process, cold, at the nominal supply; taken on 2026-12-27 with the current inputs. |
| [`20261227-015601-904b495`](records/20261227-015601-904b495.md) | ff transistors, low resistors, 25 °C, 2.97 V | 1472 | fail | The fast process at 25 °C, at the low supply; taken on 2026-12-27 with the current inputs. |
| [`20261227-015602-904b495`](records/20261227-015602-904b495.md) | ff transistors, low resistors, 25 °C, 3.30 V | 1472 | fail | The fast process at 25 °C, at the nominal supply; taken on 2026-12-27 with the current inputs. |
| [`20261227-020445-904b495`](records/20261227-020445-904b495.md) | ff transistors, low resistors, 25 °C, 3.63 V | 1472 | fail | The fast process at 25 °C, at the high supply; taken on 2026-12-27 with the current inputs. |
| [`20261227-020654-904b495`](records/20261227-020654-904b495.md) | ff transistors, low resistors, 125 °C, 2.97 V | 1472 | fail | The fast process, hot, at the low supply; taken on 2026-12-27 with the current inputs. |
| [`20261227-022002-904b495`](records/20261227-022002-904b495.md) | ff transistors, low resistors, 125 °C, 3.30 V | 1472 | fail | The fast process, hot, at the nominal supply, which completes the row of ff transistors and low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-033259-22d3943`](records/20261227-033259-22d3943.md) | tt transistors, low resistors, −40 °C, 2.97 V | 1472 | fail | The typical process, cold, at the low supply, with low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-033339-22d3943`](records/20261227-033339-22d3943.md) | tt transistors, low resistors, −40 °C, 3.63 V | 1472 | fail | The typical process, cold, at the high supply, with low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-033359-22d3943`](records/20261227-033359-22d3943.md) | tt transistors, low resistors, 25 °C, 2.97 V | 1472 | fail | The typical process at 25 °C, at the low supply, with low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-033419-22d3943`](records/20261227-033419-22d3943.md) | tt transistors, low resistors, 25 °C, 3.30 V | 1472 | fail | The typical process at 25 °C, at the nominal supply, with low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-035439-22d3943`](records/20261227-035439-22d3943.md) | tt transistors, low resistors, 125 °C, 2.97 V | 1472 | fail | The typical process, hot, at the low supply, with low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-035549-22d3943`](records/20261227-035549-22d3943.md) | tt transistors, low resistors, 125 °C, 3.30 V | 1472 | fail | The typical process, hot, at the nominal supply, with low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-035649-22d3943`](records/20261227-035649-22d3943.md) | tt transistors, low resistors, 125 °C, 3.63 V | 1472 | fail | The typical process, hot, at the high supply, with low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-035903-22d3943`](records/20261227-035903-22d3943.md) | tt transistors, low resistors, 25 °C, 3.63 V | 1472 | fail | The typical process at 25 °C, at the high supply, with low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-040349-22d3943`](records/20261227-040349-22d3943.md) | tt transistors, high resistors, −40 °C, 3.30 V | 1472 | fail | The typical process, cold, at the nominal supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-041030-22d3943`](records/20261227-041030-22d3943.md) | tt transistors, high resistors, −40 °C, 3.63 V | 1472 | fail | The typical process, cold, at the high supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-041124-22d3943`](records/20261227-041124-22d3943.md) | tt transistors, low resistors, −40 °C, 3.30 V | 1472 | fail | The typical process, cold, at the nominal supply, with low resistors, which completes the row of tt transistors and low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-041840-22d3943`](records/20261227-041840-22d3943.md) | tt transistors, high resistors, 25 °C, 2.97 V | 1472 | fail | The typical process at 25 °C, at the low supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-042000-22d3943`](records/20261227-042000-22d3943.md) | tt transistors, high resistors, 25 °C, 3.30 V | 1472 | fail | The typical process at 25 °C, at the nominal supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-042140-22d3943`](records/20261227-042140-22d3943.md) | tt transistors, high resistors, 25 °C, 3.63 V | 1472 | fail | The typical process at 25 °C, at the high supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-042244-22d3943`](records/20261227-042244-22d3943.md) | tt transistors, high resistors, −40 °C, 2.97 V | 1472 | fail | The typical process, cold, at the low supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-042830-22d3943`](records/20261227-042830-22d3943.md) | tt transistors, high resistors, 125 °C, 2.97 V | 1472 | fail | The typical process, hot, at the low supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-043330-22d3943`](records/20261227-043330-22d3943.md) | tt transistors, high resistors, 125 °C, 3.30 V | 1472 | fail | The typical process, hot, at the nominal supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-044410-22d3943`](records/20261227-044410-22d3943.md) | tt transistors, high resistors, 125 °C, 3.63 V | 1472 | fail | The typical process, hot, at the high supply, with high resistors, which completes the row of tt transistors and high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-045031-22d3943`](records/20261227-045031-22d3943.md) | ff transistors, typical resistors, −40 °C, 2.97 V | 1472 | fail | The fast process, cold, at the low supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-045131-22d3943`](records/20261227-045131-22d3943.md) | ff transistors, typical resistors, −40 °C, 3.30 V | 1472 | fail | The fast process, cold, at the nominal supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-045251-22d3943`](records/20261227-045251-22d3943.md) | ff transistors, typical resistors, −40 °C, 3.63 V | 1472 | fail | The fast process, cold, at the high supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-050001-22d3943`](records/20261227-050001-22d3943.md) | ff transistors, typical resistors, 25 °C, 2.97 V | 1472 | fail | The fast process at 25 °C, at the low supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-062651-a2846fb`](records/20261227-062651-a2846fb.md) | ff transistors, typical resistors, 25 °C, 3.30 V | 1472 | fail | The fast process at 25 °C, at the nominal supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-062728-a2846fb`](records/20261227-062728-a2846fb.md) | ff transistors, typical resistors, 25 °C, 3.63 V | 1472 | fail | The fast process at 25 °C, at the high supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-065023-a2846fb`](records/20261227-065023-a2846fb.md) | ff transistors, high resistors, −40 °C, 2.97 V | 1472 | fail | The fast process, cold, at the low supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-071152-a2846fb`](records/20261227-071152-a2846fb.md) | ff transistors, typical resistors, 125 °C, 2.97 V | 1472 | fail | The fast process, hot, at the low supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-071244-a2846fb`](records/20261227-071244-a2846fb.md) | ff transistors, typical resistors, 125 °C, 3.63 V | 1472 | fail | The fast process, hot, at the high supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-071316-a2846fb`](records/20261227-071316-a2846fb.md) | ff transistors, high resistors, −40 °C, 3.30 V | 1472 | fail | The fast process, cold, at the nominal supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-073228-a2846fb`](records/20261227-073228-a2846fb.md) | ff transistors, high resistors, 25 °C, 3.30 V | 1472 | fail | The fast process at 25 °C, at the nominal supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-073321-a2846fb`](records/20261227-073321-a2846fb.md) | ff transistors, high resistors, 25 °C, 3.63 V | 1472 | fail | The fast process at 25 °C, at the high supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-073344-a2846fb`](records/20261227-073344-a2846fb.md) | ff transistors, high resistors, 125 °C, 2.97 V | 1472 | fail | The fast process, hot, at the low supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-073632-a2846fb`](records/20261227-073632-a2846fb.md) | ff transistors, high resistors, 125 °C, 3.30 V | 1472 | fail | The fast process, hot, at the nominal supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-073814-a2846fb`](records/20261227-073814-a2846fb.md) | ff transistors, high resistors, 125 °C, 3.63 V | 1472 | fail | The fast process, hot, at the high supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-073858-a2846fb`](records/20261227-073858-a2846fb.md) | ss transistors, typical resistors, −40 °C, 2.97 V | 1472 | fail | The slow process, cold, at the low supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-082035-d7ff4f5`](records/20261227-082035-d7ff4f5.md) | ff transistors, high resistors, −40 °C, 3.63 V | 1472 | fail | The fast process, cold, at the high supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-082100-d7ff4f5`](records/20261227-082100-d7ff4f5.md) | ff transistors, high resistors, 25 °C, 2.97 V | 1472 | fail | The fast process at 25 °C, at the low supply, with high resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-100014-8ae537e`](records/20261227-100014-8ae537e.md) | ss transistors, typical resistors, 25 °C, 3.63 V | 1472 | fail | The slow process at 25 °C, at the high supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-100952-8ae537e`](records/20261227-100952-8ae537e.md) | ss transistors, typical resistors, −40 °C, 3.30 V | 1472 | fail | The slow process, cold, at the nominal supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-101118-8ae537e`](records/20261227-101118-8ae537e.md) | ss transistors, typical resistors, −40 °C, 3.63 V | 1472 | fail | The slow process, cold, at the high supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-102038-8ae537e`](records/20261227-102038-8ae537e.md) | ff transistors, typical resistors, 125 °C, 3.30 V | 1472 | fail | The fast process, hot, at the nominal supply, with typical resistors, which completes the row of ff transistors and typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-103020-8ae537e`](records/20261227-103020-8ae537e.md) | ss transistors, typical resistors, 125 °C, 2.97 V | 1472 | fail | The slow process, hot, at the low supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-103244-8ae537e`](records/20261227-103244-8ae537e.md) | ss transistors, typical resistors, 25 °C, 2.97 V | 1472 | fail | The slow process at 25 °C, at the low supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-103315-8ae537e`](records/20261227-103315-8ae537e.md) | ss transistors, typical resistors, 25 °C, 3.30 V | 1472 | fail | The slow process at 25 °C, at the nominal supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-103338-8ae537e`](records/20261227-103338-8ae537e.md) | ss transistors, typical resistors, 125 °C, 3.30 V | 1472 | fail | The slow process, hot, at the nominal supply, with typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-103923-8ae537e`](records/20261227-103923-8ae537e.md) | ss transistors, typical resistors, 125 °C, 3.63 V | 1472 | fail | The slow process, hot, at the high supply, with typical resistors, which completes the row of ss transistors and typical resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-104336-8ae537e`](records/20261227-104336-8ae537e.md) | ss transistors, low resistors, −40 °C, 2.97 V | 1472 | fail | The slow process, cold, at the low supply, with low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-105619-8ae537e`](records/20261227-105619-8ae537e.md) | ss transistors, low resistors, −40 °C, 3.30 V | 1472 | fail | The slow process, cold, at the nominal supply, with low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-105733-8ae537e`](records/20261227-105733-8ae537e.md) | ss transistors, low resistors, −40 °C, 3.63 V | 1472 | fail | The slow process, cold, at the high supply, with low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-105907-8ae537e`](records/20261227-105907-8ae537e.md) | ss transistors, low resistors, 25 °C, 2.97 V | 1472 | fail | The slow process at 25 °C, at the low supply, with low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-110303-8ae537e`](records/20261227-110303-8ae537e.md) | ss transistors, low resistors, 25 °C, 3.30 V | 1472 | fail | The slow process at 25 °C, at the nominal supply, with low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-110633-8ae537e`](records/20261227-110633-8ae537e.md) | ss transistors, low resistors, 25 °C, 3.63 V | 1472 | fail | The slow process at 25 °C, at the high supply, with low resistors; taken on 2026-12-27 with the current inputs. |
| [`20261227-110830-8ae537e`](records/20261227-110830-8ae537e.md) | ss transistors, low resistors, 125 °C, 2.97 V | 1472 | fail | The slow process, hot, at the low supply, with low resistors; taken on 2026-12-27 with the current inputs. |

Every record's status is `fail`, and that is a result, not a broken run: each corner has points where a device is outside its PDK rating (DR-008), and a point outside a rating fails the record. They are of two kinds. Code 31, every finger off, never oscillates at any corner: with no path from the loop loads to the supply its loop nodes float, and the solver leaves stage 2's outputs 3 to 19 mV below ground, which forward-biases two of its junctions by that much against a rating of 0 V (the harness allows 1 µV). Its 46 points fail at every corner; they are not operating points. The others are oscillating points, listed per corner below and left out of every lock range; each corner's reading says what counting them would change.

### Coverage of the matrix

One cell per PVT combination of the 135 (5 transistor sections × 3 resistor sections × 3 temperatures × 3 supplies), printed by `readme_corners.py --coverage` over the bench's finished records at the manifest's own maximum time step. A cell links the earliest complete record of its corner; `--` is a corner not yet recorded.

| Transistor | Resistor | −40 °C, 2.97 V | −40 °C, 3.30 V | −40 °C, 3.63 V | 25 °C, 2.97 V | 25 °C, 3.30 V | 25 °C, 3.63 V | 125 °C, 2.97 V | 125 °C, 3.30 V | 125 °C, 3.63 V |
|---|---|---|---|---|---|---|---|---|---|---|
| tt | typical | [`20261226-160625-8f35a9e`](records/20261226-160625-8f35a9e.md) | [`20261226-163043-8f35a9e`](records/20261226-163043-8f35a9e.md) | [`20261226-184751-9cf335f`](records/20261226-184751-9cf335f.md) | [`20261226-192158-9cf335f`](records/20261226-192158-9cf335f.md) | [`20261207-010914-d87033f`](records/20261207-010914-d87033f.md) | [`20261226-171826-8f35a9e`](records/20261226-171826-8f35a9e.md) | [`20261207-012200-4ace1cb`](records/20261207-012200-4ace1cb.md) | [`20261226-195720-7d3b7f4`](records/20261226-195720-7d3b7f4.md) | [`20261226-202522-7d3b7f4`](records/20261226-202522-7d3b7f4.md) |
| tt | min | [`20261227-033259-22d3943`](records/20261227-033259-22d3943.md) | [`20261227-041124-22d3943`](records/20261227-041124-22d3943.md) | [`20261227-033339-22d3943`](records/20261227-033339-22d3943.md) | [`20261227-033359-22d3943`](records/20261227-033359-22d3943.md) | [`20261227-033419-22d3943`](records/20261227-033419-22d3943.md) | [`20261227-035903-22d3943`](records/20261227-035903-22d3943.md) | [`20261227-035439-22d3943`](records/20261227-035439-22d3943.md) | [`20261227-035549-22d3943`](records/20261227-035549-22d3943.md) | [`20261227-035649-22d3943`](records/20261227-035649-22d3943.md) |
| tt | max | [`20261227-042244-22d3943`](records/20261227-042244-22d3943.md) | [`20261227-040349-22d3943`](records/20261227-040349-22d3943.md) | [`20261227-041030-22d3943`](records/20261227-041030-22d3943.md) | [`20261227-041840-22d3943`](records/20261227-041840-22d3943.md) | [`20261227-042000-22d3943`](records/20261227-042000-22d3943.md) | [`20261227-042140-22d3943`](records/20261227-042140-22d3943.md) | [`20261227-042830-22d3943`](records/20261227-042830-22d3943.md) | [`20261227-043330-22d3943`](records/20261227-043330-22d3943.md) | [`20261227-044410-22d3943`](records/20261227-044410-22d3943.md) |
| ff | typical | [`20261227-045031-22d3943`](records/20261227-045031-22d3943.md) | [`20261227-045131-22d3943`](records/20261227-045131-22d3943.md) | [`20261227-045251-22d3943`](records/20261227-045251-22d3943.md) | [`20261227-050001-22d3943`](records/20261227-050001-22d3943.md) | [`20261227-062651-a2846fb`](records/20261227-062651-a2846fb.md) | [`20261227-062728-a2846fb`](records/20261227-062728-a2846fb.md) | [`20261227-071152-a2846fb`](records/20261227-071152-a2846fb.md) | [`20261227-102038-8ae537e`](records/20261227-102038-8ae537e.md) | [`20261227-071244-a2846fb`](records/20261227-071244-a2846fb.md) |
| ff | min | [`20261227-012950-904b495`](records/20261227-012950-904b495.md) | [`20261227-015224-904b495`](records/20261227-015224-904b495.md) | [`20261207-010915-d87033f`](records/20261207-010915-d87033f.md) | [`20261227-015601-904b495`](records/20261227-015601-904b495.md) | [`20261227-015602-904b495`](records/20261227-015602-904b495.md) | [`20261227-020445-904b495`](records/20261227-020445-904b495.md) | [`20261227-020654-904b495`](records/20261227-020654-904b495.md) | [`20261227-022002-904b495`](records/20261227-022002-904b495.md) | [`20261207-012201-4ace1cb`](records/20261207-012201-4ace1cb.md) |
| ff | max | [`20261227-065023-a2846fb`](records/20261227-065023-a2846fb.md) | [`20261227-071316-a2846fb`](records/20261227-071316-a2846fb.md) | [`20261227-082035-d7ff4f5`](records/20261227-082035-d7ff4f5.md) | [`20261227-082100-d7ff4f5`](records/20261227-082100-d7ff4f5.md) | [`20261227-073228-a2846fb`](records/20261227-073228-a2846fb.md) | [`20261227-073321-a2846fb`](records/20261227-073321-a2846fb.md) | [`20261227-073344-a2846fb`](records/20261227-073344-a2846fb.md) | [`20261227-073632-a2846fb`](records/20261227-073632-a2846fb.md) | [`20261227-073814-a2846fb`](records/20261227-073814-a2846fb.md) |
| ss | typical | [`20261227-073858-a2846fb`](records/20261227-073858-a2846fb.md) | [`20261227-100952-8ae537e`](records/20261227-100952-8ae537e.md) | [`20261227-101118-8ae537e`](records/20261227-101118-8ae537e.md) | [`20261227-103244-8ae537e`](records/20261227-103244-8ae537e.md) | [`20261227-103315-8ae537e`](records/20261227-103315-8ae537e.md) | [`20261227-100014-8ae537e`](records/20261227-100014-8ae537e.md) | [`20261227-103020-8ae537e`](records/20261227-103020-8ae537e.md) | [`20261227-103338-8ae537e`](records/20261227-103338-8ae537e.md) | [`20261227-103923-8ae537e`](records/20261227-103923-8ae537e.md) |
| ss | min | [`20261227-104336-8ae537e`](records/20261227-104336-8ae537e.md) | [`20261227-105619-8ae537e`](records/20261227-105619-8ae537e.md) | [`20261227-105733-8ae537e`](records/20261227-105733-8ae537e.md) | [`20261227-105907-8ae537e`](records/20261227-105907-8ae537e.md) | [`20261227-110303-8ae537e`](records/20261227-110303-8ae537e.md) | [`20261227-110633-8ae537e`](records/20261227-110633-8ae537e.md) | [`20261227-110830-8ae537e`](records/20261227-110830-8ae537e.md) | -- | -- |
| ss | max | [`20261207-012202-4ace1cb`](records/20261207-012202-4ace1cb.md) | [`20261226-231927-01682fd`](records/20261226-231927-01682fd.md) | [`20261227-010208-904b495`](records/20261227-010208-904b495.md) | [`20261226-220451-01682fd`](records/20261226-220451-01682fd.md) | [`20261226-214427-01682fd`](records/20261226-214427-01682fd.md) | [`20261226-222420-01682fd`](records/20261226-222420-01682fd.md) | [`20261207-010916-d87033f`](records/20261207-010916-d87033f.md) | [`20261227-005917-904b495`](records/20261227-005917-904b495.md) | [`20261227-012355-904b495`](records/20261227-012355-904b495.md) |
| fs | typical | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| fs | min | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| fs | max | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| sf | typical | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| sf | min | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| sf | max | -- | -- | -- | -- | -- | -- | -- | -- | -- |

**79 of 135 corners recorded**, each by the earliest completed record of its PVT combination at the manifest's maximum time step.
Later completed records of corners already held are duplicates and are not counted: [`20261226-105531-f244c2a`](records/20261226-105531-f244c2a.md).
Time-step check, not counted: [`20261226-121218-f244c2a`](records/20261226-121218-f244c2a.md), at a maximum time step of 1.5625 ps: ff transistors, low resistors, −40 °C, 3.63 V. [Comparison with `20261226-105531-f244c2a`](tuning/20261226-105531-f244c2a__vs__20261226-121218-f244c2a.md).
To append a record, from `sim/`, under the compact evidence form:

```
python3 -m harness.cli point coarse-code-continuity <corner> <temp> <supply> \
    --backend batch --num-threads 1 --batch-workers 8 \
    --wait-for-capacity 600 --evidence-form compact
python3 coarse-code-continuity/diagnostics/tuning_continuity.py --write
python3 coarse-code-continuity/diagnostics/readme_corners.py --record <record id>
python3 coarse-code-continuity/diagnostics/readme_corners.py --coverage
python3 coarse-code-continuity/diagnostics/readme_corners.py --facts
```

On a dispatch worker whose `~/.volare` holds a newer open_pdks than
[`sim/toolchain.json`](../toolchain.json) pins, `harness.cli` stops with exit 3
(`toolchain drift`) before it stages or submits anything. Name the pinned tree
through the harness's own override, `GF180_PDK_PATH=~/.ciel/gf180mcuD`, which
on the 2026-12-26 worker holds `f6eeac7d`; the record's Environment line then
reads `via GF180_PDK_PATH`, and the fleet worker's stamp is checked against
that tree as before (`20261226-105531-f244c2a` was taken that way).

A full-step record covers a cell when its rows contain every pair of the manifest's 32 codes and 46 currents exactly once. The point IDs and the transistor, resistor, temperature and supply columns must all identify that cell. A complete electrical `fail` counts. A later record of the same cell is listed below the table as a duplicate.

The displayed maximum step, the transient command and the stress evidence must
agree with the manifest's full step for a record to cover a cell. Coverage and
time-step comparisons also require the finished evidence bundle. In compact
form, `corners/<record-id>/points.txt` must name that record and contain exactly
one block per point ID. Each block must give its row: the oscillator
measurements, the stress columns and the rating verdict. Every record after the
six 2026-12-07 ones must use the compact form; for those six raw-log records,
the log filenames identify the retained points.

Each of the six 2026-12-07 records covers 1472 points, split into two fleet
jobs of 736. Their wall times range from 2502.48 to 3672.35 s per corner.
The bench command allowed both jobs in flight. At the time, the harness
requested four workers per job by default and described the runner as processing
two decks at a time per job. The records give neither actual worker counts nor
job overlap. [Original bench command](https://github.com/2AMLogic/gf180-mcml-vco/blob/0eba91e8f48023530fa4a94671e90bf73af36aa4/sim/coarse-code-continuity/README.md#L20-L25)
and [runner at the recorded revision](https://github.com/2AMLogic/gf180-mcml-vco/blob/d87033f9299dbaf8f6eb6386f34e741fd0b8ddf1/sim/harness/runner.py#L593-L608).

For example, if two decks were busy per job, running the jobs successively
would give two busy decks in total, and running them together would give four.
Multiplying each corner's wall time by the assumed total and dividing by its
1472 points gives **3.4 to 10.0 s per deck** across the six records and those
two scenarios. This estimate includes time spent staging and waiting. Sizing a
new job requires timing decks that finish at a known worker count.

On 2026-12-08 jobs of 368 points exceeded the one-hour ceiling at the full step and at half of it, and of twelve jobs of 123 points at half the step one finished, three lost their Spot instance, one failed and seven stopped reporting four seconds after they started, so nothing was recorded either time ([klayout-tools#9412](https://github.com/2AMLogic/klayout-tools/issues/9412)). Those reports do not say why. They carry `environment.remote.concurrency: "1"`, a job-level figure (the instance's physical cores over 8), and no `environment.max_workers`, which is the deck pool, so whether those jobs ran their points one at a time is not established.

On 2026-12-23, three small jobs requested eight workers, one worker and the
fleet default. They reported `environment.max_workers` of 8, 1 and 2
respectively, and their peak counts of concurrent decks matched. Two further
jobs reported the four and eight workers they requested. These observations
support using `--batch-workers` to set the deck pool. [klayout-tools#5332](https://github.com/2AMLogic/klayout-tools/issues/5332).

On 2026-12-25 the time-step check (ff, low resistors, −40 °C, 3.63 V at `--tmax-scale 0.5`) was submitted twice and no record was taken. First as eight jobs of 184 points at the default four workers with `--capacity-retries 3`: the fleet's shared vCPU budget was over-reserved (`klt sim --list-jobs`: 47 to 71 launch reservations holding 1504 to 2272 vCPUs of 224, the oldest 17.5 hours old), no instance launched and every job stayed `pending`; after the 600 s capacity wait each member was resubmitted as a second job while its first stayed pending ([klayout-tools#11029](https://github.com/2AMLogic/klayout-tools/issues/11029)), so the client was stopped and all sixteen jobs cancelled by id. Then without `--capacity-retries`, four in flight: one job launched, three waited out the 600 s without launching and stayed `pending` on the fleet until cancelled by id, and the set could not complete.

The job that ran, `klt-sim-2c6a0bf6abb6` (load codes 4 to 7, on an `m6i.4xlarge`), is this bench's first report at a known pool. Each of its 44 recovered units ran 300.0 s and timed out: every deck hit the request's own per-deck ceiling (`DEFAULT_TIMEOUT_S`) before it finished, and in one of them the transient had reached 39 ns of 91 ns. The 44 × 300 s of unit time over 3607 s of wall time give an average of 3.66 busy workers, consistent with the four requested. If all 368 decks in a job hit the same timeout, four workers would need 27,600 s before overhead. That could explain the December 8 timeouts, though those reports lack deck timings.

On the dispatch worker two of the same staged decks took 77.5 s (code 4 at 32 µA, not sustained) and more than 600 s (code 4 at 512 µA) with `OMP_NUM_THREADS=1` (which did not hold ngspice to one thread: the second used 1458 s of user CPU). The cause of the slowdown for this bench remains open. The leading candidate is thread oversubscription: [klayout-tools#5332](https://github.com/2AMLogic/klayout-tools/issues/5332) traced a slowdown of about 30 times in another deck list on runner `klt` 0.10.0 to it, and `set num_threads=1` (`--num-threads 1`) removed it there without changing a printed value; that has not been tried on these decks. The December 25 batch decks used the harness default (`--num-threads 0`), so ngspice could use all logical CPUs on the instance while several decks ran at once.

On 2026-12-26 single decks of this bench were timed on the dispatch worker, one at a time, each composed by the harness with `--num-threads 1`'s `set num_threads=1` in its control block (16 vCPUs, a load average of 25 to 64 from other sweeps), at ff, low resistors, −40 °C, 3.63 V, load code 4. At the manifest's step, 512 µA took 7.96 s of wall time and 6.59 s of CPU time, and the same deck without the setting, at ngspice's default threads, 9.27 s and 57.14 s: eight times the CPU for no gain, printing the same measurements. Code 4 at 32 µA, not sustained, took 8.65 s and 7.94 s. At half the step (`--tmax-scale 0.5`, 1.5625 ps; 58259 data rows against 29140) the two decks took 24.28 s and 28.93 s of wall time, 17.72 s and 17.76 s of CPU time. The December 25 dispatch-worker times (77.5 s and more than 600 s) did not come back. A deck of this bench is seconds long single-threaded on this worker, so what made the fleet's decks run to their 300 s limit was next measured on the fleet.

**The pilot on the fleet (2026-12-26).** Thirty-two decks of the attempted corner (ff, low resistors, −40 °C, 3.63 V): load codes 4 to 7 at 32, 128, 512 and 2048 µA, each at the manifest's step and at half of it, composed by the harness with `--num-threads 1`, so every deck carries `set num_threads=1`; `options.max_workers: 8`, 300 s per deck. The first two submissions launched nothing: `klt-sim-2de409471ea2` (submitted 01:26 UTC; five launches refused with `batch_no_capacity`, 32 to 64 vCPU running under 192 to 448 vCPU of launch reservations, the oldest 23 h old; the client gave up at 01:37 UTC) and `klt-sim-ba00a6ca6a75` (01:40 UTC; six refusals; gave up at 01:50 UTC). Both stayed `pending` after their 600 s wait and were cancelled by id. The third, `klt-sim-788c7fc84de3` (submitted 01:51:02 UTC), launched at 01:53:34 UTC after a 19 s wait on an `m6i.4xlarge` Spot instance and was done at 01:54:37 UTC: `elapsed_seconds: 51`, runner `klt` 0.10.0, `environment.max_workers: 8`, `physical_cores: 8`. All 32 decks finished and none timed out. The 16 at the manifest's step took 6.34 to 6.89 s each and the 16 at half the step 12.54 to 13.45 s, 311.4 s of deck time in all, and printed the same measurements as the dispatch worker's runs of the same decks. The runner is the December 25 job's (`klt` 0.10.0) and so is the instance type; what differs is the line in the deck and the pool width, and with the line no deck comes near the 300 s limit. The job's report records no thread pin of the runner's own (`environment.threads_per_worker` is absent), so the line in the deck is the only pin on record: keep `--num-threads 1` on every submission of this bench.

**What the pilot sizes.** At 8 workers a corner's 1472 decks need about 1472 × 6.6 s / 8, 21 min, at the manifest's step and about 1472 × 13 s / 8, 40 min, at half of it. Both fit the fleet's 3600 s whole-job ceiling in one job, so a corner is submitted as one job with `--batch-workers 8` and no `--units-per-job`: one launch to wait for instead of several, and no member left behind to fail the set.

The 32 rows, with each deck's elapsed time, completion state, timeout flag and
hash, are in [`pilot/klt-sim-788c7fc84de3.tsv`](pilot/klt-sim-788c7fc84de3.tsv).
They are the `units` of the job's `outputs/report.json`: `elapsed_s` is its
`duration_s`, and the code, current and step are read from its unit id.

Before submitting, read the remaining vCPU budget from `klt sim --list-jobs`,
which accounts for running instances and launch reservations. Divide the
remaining vCPUs by the current vCPU reservation per launch and round down for
an upper bound on `--max-in-flight`. If fewer vCPUs remain than one launch
requires, wait for capacity before submitting. On 2026-12-25, the instance
that ran used 16 vCPUs. Each launch reservation that day held 32 vCPUs, so even
an empty 224-vCPU budget could fit at most seven such reservations
([December 25 batch results](https://github.com/2AMLogic/klayout-tools/issues/11029#issuecomment-8075337099),
[klayout-tools#11055](https://github.com/2AMLogic/klayout-tools/issues/11055)).

Until #11029 is fixed, leave `--capacity-retries` at 0 and cancel by job ID
any job left pending after its capacity wait: each retry adds a pending job
while the original stays pending. One job per corner has no
`--retry-interrupted` (it belongs to a set of jobs), so a job whose Spot
instance is reclaimed is submitted again. The last three commands in the example
print the record's section of this page to paste under its corner, the
coverage table to paste back over the one under [The records](#the-records),
and, with `--facts`, one row per covered corner with what the hand-written
summary sentences under **In two lines** and
[What the codes do](#what-the-codes-do) state across corners; re-derive
those sentences from that table for the corners a record adds. The client
prints `klt sim client log: <path>` before it submits and keeps its own
output there as it waits, the job's id first of all
([`harness/README.md`](../harness/README.md)).

**The first corners under that sizing (2026-12-26, 10:55 UTC on).** Six submissions, two records. `klt-sim-9eadc66cf083`, the manifest's step at ff, low resistors, −40 °C, 3.63 V, launched after 70 s (two attempts) and ran its 1472 decks in 1273 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, and it is record [`20261226-105531-f244c2a`](records/20261226-105531-f244c2a.md). The half step of the same corner went in three times. `klt-sim-9b5c1e8db609` launched after 18 s, ran 2098 s and was reclaimed by Spot at 11:48 UTC with 1320 of its 1472 decks' outputs recovered; a job that ends that way reports every unit as an error, so the harness wrote an error record with 0 of 1472 points ok, and an incomplete run is not evidence. `klt-sim-a0008a6aacef` was refused at all six of its launch attempts and cancelled by id. `klt-sim-9e15c9931f0f` launched after 447 s (five attempts), ran 2397 s and is record [`20261226-121218-f244c2a`](records/20261226-121218-f244c2a.md). Two submissions at the manifest's step, tt, −40 °C, 2.97 V, were refused at all six of their launch attempts and cancelled by id: `klt-sim-96011a8df348` and `klt-sim-d5cd38164292`. Every refusal of the day read 64 to 96 vCPU already running beside 128 to 192 vCPU in flight, 0 to −192 vCPU left; the reservations of 2026-12-25 were still held, the oldest 34 h old. Keep this bench to one job on the fleet at a time, and expect to submit a corner again: a reclaim costs a job its whole run, since nothing checkpoints.

**The next corners (2026-12-26, 16:06 UTC on).** One job on the fleet at a time, each submitted as the README's command has it. `klt-sim-be67208ae289`, the manifest's step at tt, typical resistors, −40 °C, 2.97 V, launched 101 s after its submission at the first attempt (`klt sim --list-jobs` read 64 vCPU running under 160 vCPU of reservations at 16:09 UTC), and ran its 1472 decks in 1247 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.28 to 7.30 s, and it is record [`20261226-160625-8f35a9e`](records/20261226-160625-8f35a9e.md). `klt-sim-c256b684d90f`, tt, −40 °C, 3.30 V, launched after a 72 s wait (two attempts) and ran 1235 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.26 to 6.99 s, and it is record [`20261226-163043-8f35a9e`](records/20261226-163043-8f35a9e.md). `klt-sim-d183e1f5091d`, tt, −40 °C, 3.63 V, was refused at all six of its launch attempts (`batch_no_capacity`: 96 vCPU already running and 128 vCPU in flight, 0 vCPU left) and cancelled by id after its 600 s capacity wait; the harness wrote no record for it. `klt-sim-3c24fd1581ed`, tt, 25 °C, 2.97 V, was refused the same way (80 vCPU already running and 160 vCPU in flight, −16 vCPU left) and cancelled by id; no record. `klt-sim-2c98d494d989`, tt, 25 °C, 3.63 V, launched after a 503 s wait (five attempts) and ran 1276 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.33 to 6.97 s, and it is record [`20261226-171826-8f35a9e`](records/20261226-171826-8f35a9e.md). Five submissions, three records; the two refusals read 80 to 96 vCPU already running beside 128 to 160 vCPU in flight, −16 to 0 vCPU left, with the reservations of 2026-12-25 still held, 38 to 39 h old.

**The typical process's row (2026-12-26, 18:35 UTC on).** One job on the fleet at a time, each submitted as the README's command has it, to complete the row of tt transistors and typical resistors. `klt-sim-515825857887`, the manifest's step at tt, typical resistors, −40 °C, 3.63 V, was refused at all five of its launch attempts (`batch_no_capacity`: 48 to 96 vCPU already running beside 128 to 192 vCPU in flight) and cancelled by id after its 600 s capacity wait; the harness wrote no record for it. The same corner resubmitted, `klt-sim-d75a3e4f678b`, launched after a 504 s wait (five attempts) and ran its 1472 decks in 1247 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.29 to 6.89 s, and it is record [`20261226-184751-9cf335f`](records/20261226-184751-9cf335f.md). `klt-sim-596fa33119a1`, tt, 25 °C, 2.97 V, launched at its first attempt and ran 1237 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.30 to 6.73 s, and it is record [`20261226-192158-9cf335f`](records/20261226-192158-9cf335f.md). `klt-sim-03ac5862ac0b`, tt, 125 °C, 3.30 V, was refused at all four of its launch attempts (64 to 80 vCPU already running beside 160 vCPU in flight) and cancelled by id; no record. The same corner resubmitted, `klt-sim-38423ba02ab1`, was refused four times (80 to 96 vCPU already running beside 128 to 160 vCPU in flight), launched at the fifth attempt after a 346 s wait, and ran its 1472 decks in 1056 s on a `c7i.4xlarge` with eight workers; every deck finished, in 5.10 to 5.47 s, and it is record [`20261226-195720-7d3b7f4`](records/20261226-195720-7d3b7f4.md). `klt-sim-9ecd743b8cea`, tt, 125 °C, 3.63 V, launched at its second attempt, after a 28 s wait, and ran its 1472 decks in 1028 s on a `c7i.4xlarge` with eight workers; every deck finished, in 5.11 to 5.59 s, and it is record [`20261226-202522-7d3b7f4`](records/20261226-202522-7d3b7f4.md). The reservations of 2026-12-25 were still held throughout, 40 to 42 h old. Each refused submission stayed `pending` after its client gave up until it was cancelled by id; its id was read from the run's `klt_batch_client.log` while the client was still waiting.

**The slow process's row (2026-12-26, 21:30 UTC on).** One job on the fleet at a time, each submitted as the README's command has it, to extend the row of ss transistors and high resistors beyond its two corners of 2026-12-07. `klt-sim-e948d057c744`, the manifest's step at ss, high resistors, 25 °C, 3.30 V, was refused at all four of its launch attempts (`batch_no_capacity`: 80 to 96 vCPU already running beside 128 to 160 vCPU in flight) and cancelled by id after its 600 s capacity wait; the harness wrote no record for it. The same corner resubmitted, `klt-sim-6ccbbc0d48b4`, was refused once, launched after a 25 s wait and ran its 1472 decks in 1025 s on a `c7i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 5.13 to 5.61 s, and it is record [`20261226-214427-01682fd`](records/20261226-214427-01682fd.md). `klt-sim-35750fc9b823`, ss, 25 °C, 2.97 V, launched at its first attempt and ran 1025 s on a `c7i.4xlarge` with eight workers; every deck finished, in 5.10 to 5.49 s, and it is record [`20261226-220451-01682fd`](records/20261226-220451-01682fd.md). `klt-sim-76d2575a4d5a`, ss, 25 °C, 3.63 V, was refused once, launched after a 28 s wait and ran 1028 s on a `c7i.4xlarge` with eight workers; every deck finished, in 5.11 to 5.76 s, and it is record [`20261226-222420-01682fd`](records/20261226-222420-01682fd.md). `klt-sim-e95d25891bea`, ss, −40 °C, 3.30 V, was refused at both of its launch attempts, as were its resubmissions `klt-sim-ce1f5828e126`, at all five, and `klt-sim-9f7ead11faab`, at all four (96 to 112 vCPU already running beside 128 to 160 vCPU in flight); each stayed `pending` after its client gave up and was cancelled by id, and the harness wrote no record for any of them. `klt-sim-a5fda13742aa`, the same corner a fourth time, launched at its first attempt and ran its 1472 decks in 1040 s on a `c7i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 5.08 to 5.45 s, and it is record [`20261226-231927-01682fd`](records/20261226-231927-01682fd.md). `klt-sim-c8d04be77913`, ss, 125 °C, 3.30 V, was refused at all four of its launch attempts and cancelled by id the same way; no record. Nine submissions, four records. The reservations of 2026-12-25 were still held throughout, 43 to 46 h old. Each refused submission stayed `pending` after its client gave up until it was cancelled by id; its id was read from the run's `klt_batch_client.log` while the client was still waiting, and the bundle the harness had reserved for it holds only its `INCOMPLETE` note and `frozen/` inputs, not evidence.

**The slow process's row closed and the fast process's row opened (2026-12-27, 00:59 UTC on).** Each submitted as the README's command has it, with up to five of this bench's jobs on the fleet at once once the budget allowed (below). `klt-sim-582fb9b47608`, the manifest's step at ss, high resistors, 125 °C, 3.30 V, launched at its first attempt and ran its 1472 decks in 1272 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.38 to 7.05 s, and it is record [`20261227-005917-904b495`](records/20261227-005917-904b495.md). `klt-sim-09afbf1c4269`, ss, −40 °C, 3.63 V, was refused once (`batch_no_capacity`: 64 vCPU already running beside 160 vCPU in flight, −32 vCPU left), launched after a 24 s wait and ran 1304 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.33 to 7.25 s, and it is record [`20261227-010208-904b495`](records/20261227-010208-904b495.md). `klt-sim-3ea8c229d7e2`, ss, 125 °C, 3.63 V, was refused once (80 vCPU already running beside 160 vCPU in flight, −16 vCPU left), launched after a 74 s wait and ran 1244 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.33 to 7.08 s, and it is record [`20261227-012355-904b495`](records/20261227-012355-904b495.md): the row of ss transistors and high resistors holds all nine of its corners. `klt-sim-7b28b755fb6b`, ff, low resistors, −40 °C, 2.97 V, was refused at three of its launch attempts (`batch_no_capacity`: 80 to 96 vCPU already running beside 128 to 192 vCPU in flight, −48 to 0 vCPU left) and launched after a 499 s wait and ran 1244 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.30 to 6.95 s, and it is record [`20261227-012950-904b495`](records/20261227-012950-904b495.md). At 00:58 UTC `klt sim --list-jobs` had read 64 vCPU in use under 128 vCPU of launch reservations, the oldest 46 h 51 min old, the holds of 2026-12-25; at 01:55 UTC it read 144 vCPU in use and no launch reservation at all. From then on this bench kept up to five jobs on the fleet at once, and the one-job-at-a-time guidance above no longer applied. `klt-sim-dc34ffa920cf`, ff, −40 °C, 3.30 V, was refused once (96 vCPU already running beside 128 vCPU in flight), launched after a 79 s wait and ran 1254 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.30 to 6.94 s, and it is record [`20261227-015224-904b495`](records/20261227-015224-904b495.md). `klt-sim-4de882cecc28`, ff, 25 °C, 2.97 V, and `klt-sim-9d38b3da7ca9`, ff, 25 °C, 3.30 V, launched at their first attempts and ran 1243 s and 1252 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.30 to 6.86 s and in 6.36 to 7.40 s, and they are records [`20261227-015601-904b495`](records/20261227-015601-904b495.md) and [`20261227-015602-904b495`](records/20261227-015602-904b495.md). `klt-sim-9f53ec80f9de`, ff, 25 °C, 3.63 V, launched at its first attempt and ran 1259 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.32 to 6.85 s, and it is record [`20261227-020445-904b495`](records/20261227-020445-904b495.md). `klt-sim-feae044f1597`, ff, 125 °C, 2.97 V, launched at its first attempt and ran 1243 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.33 to 6.92 s, and it is record [`20261227-020654-904b495`](records/20261227-020654-904b495.md). `klt-sim-e52f4d05b0fb`, ff, 125 °C, 3.30 V, was refused at its first two launch attempts (208 and 224 vCPU already running, −48 to 0 vCPU left) and launched at the third after a 147 s wait and ran 1243 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.33 to 6.87 s, and it is record [`20261227-022002-904b495`](records/20261227-022002-904b495.md): the row of ff transistors and low resistors holds all nine of its corners. Ten submissions, ten records; no job was refused outright or reclaimed. Every deck of the day took 6.30 to 7.40 s, and no launch waited more than 499 s. The bounds of this run: the three rows of the matrix now complete (tt with typical resistors, ss with high resistors, ff with low resistors) are the three the top-frequency bench reads its extremes from; the other twelve rows of transistor-by-resistor corners, 108 cells, are untouched.

**The typical process's two skewed-resistor rows (2026-12-27, 03:30 UTC on).** Each submitted as the README's command has it, with up to seven of this bench's submissions on the fleet at once while the budget allowed (below). `klt-sim-a5c7fc0f1943`, the manifest's step at tt, low resistors, −40 °C, 2.97 V, launched at its first attempt and ran its 1472 decks in 1240 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.26 to 7.41 s, and it is record [`20261227-033259-22d3943`](records/20261227-033259-22d3943.md). `klt-sim-1e1a97aa868c`, the manifest's step at tt, low resistors, −40 °C, 3.30 V, was refused at all four of its launch attempts (`batch_no_capacity`: 192 to 224 vCPU already running beside 32 vCPU in flight, -16 to 0 vCPU left) and cancelled by id after its 600 s capacity wait; the harness wrote no record for it. `klt-sim-1ae5f20017ba`, the manifest's step at tt, low resistors, −40 °C, 3.63 V, launched at its first attempt and ran its 1472 decks in 1243 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.27 to 7.08 s, and it is record [`20261227-033339-22d3943`](records/20261227-033339-22d3943.md). `klt-sim-c15c6db29fa2`, the manifest's step at tt, low resistors, 25 °C, 2.97 V, was refused at three of its launch attempts (`batch_no_capacity`: 208 to 224 vCPU already running beside 32 vCPU in flight, -48 to 0 vCPU left), launched after a 426 s wait and ran its 1472 decks in 1270 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.31 to 6.84 s, and it is record [`20261227-033359-22d3943`](records/20261227-033359-22d3943.md). `klt-sim-65fd47d8b371`, the manifest's step at tt, low resistors, 25 °C, 3.30 V, was refused once (`batch_no_capacity`: 224 vCPU already running, 0 vCPU left), launched after a 157 s wait and ran its 1472 decks in 1276 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.35 to 7.08 s, and it is record [`20261227-033419-22d3943`](records/20261227-033419-22d3943.md). `klt-sim-a4efb4cf3b9e`, the manifest's step at tt, low resistors, 25 °C, 3.63 V, was refused at both of its launch attempts (`batch_no_capacity`: 224 vCPU already running, -32 to 0 vCPU left) and cancelled by id after its 600 s capacity wait; the harness wrote no record for it. `klt-sim-0e2c7e2b1d9d`, the manifest's step at tt, low resistors, −40 °C, 3.30 V, was refused at all three of its launch attempts (`batch_no_capacity`: 192 to 224 vCPU already running beside 32 vCPU in flight, -32 to 0 vCPU left) and cancelled by id after its 600 s capacity wait; the harness wrote no record for it. `klt-sim-ede874bc8f65`, the manifest's step at tt, low resistors, 125 °C, 2.97 V, was refused at three of its launch attempts (`batch_no_capacity`: 192 to 224 vCPU already running beside 32 vCPU in flight, 0 vCPU left), launched after a 287 s wait and ran its 1472 decks in 1247 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.36 to 6.67 s, and it is record [`20261227-035439-22d3943`](records/20261227-035439-22d3943.md). `klt-sim-025cce502b9a`, the manifest's step at tt, low resistors, 125 °C, 3.30 V, launched at its first attempt and ran its 1472 decks in 1240 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.32 to 6.76 s, and it is record [`20261227-035549-22d3943`](records/20261227-035549-22d3943.md). `klt-sim-dd82af621337`, the manifest's step at tt, low resistors, 125 °C, 3.63 V, launched at its first attempt and ran its 1472 decks in 1257 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.39 to 6.83 s, and it is record [`20261227-035649-22d3943`](records/20261227-035649-22d3943.md). `klt-sim-c712e718a46d`, the manifest's step at tt, low resistors, −40 °C, 3.30 V, was refused at all three of its launch attempts (`batch_no_capacity`: 208 to 224 vCPU already running beside 64 vCPU in flight, -48 to 0 vCPU left) and cancelled by id after its 600 s capacity wait; the harness wrote no record for it. `klt-sim-4a68fc54d95b`, the manifest's step at tt, low resistors, 25 °C, 3.63 V, was refused at both of its launch attempts (`batch_no_capacity`: 224 vCPU already running, -32 to 0 vCPU left), launched after a 259 s wait and ran its 1472 decks in 1257 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.30 to 7.25 s, and it is record [`20261227-035903-22d3943`](records/20261227-035903-22d3943.md). `klt-sim-85a2ed5660e5`, the manifest's step at tt, high resistors, −40 °C, 2.97 V, was refused at both of its launch attempts (`batch_no_capacity`: 224 vCPU already running, -32 to 0 vCPU left) and cancelled by id after its 600 s capacity wait; the harness wrote no record for it. `klt-sim-275a26c8ad9e`, the manifest's step at tt, high resistors, −40 °C, 3.30 V, was refused once (`batch_no_capacity`: 224 vCPU already running, −32 vCPU left), launched after a 133 s wait and ran its 1472 decks in 1264 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.27 to 6.65 s, and it is record [`20261227-040349-22d3943`](records/20261227-040349-22d3943.md). `klt-sim-6463b2c18972`, the manifest's step at tt, high resistors, −40 °C, 3.63 V, launched at its first attempt and ran its 1472 decks in 1232 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.27 to 6.70 s, and it is record [`20261227-041030-22d3943`](records/20261227-041030-22d3943.md). `klt-sim-9d6501b7f80d`, the manifest's step at tt, high resistors, −40 °C, 2.97 V, was refused at all four of its launch attempts (`batch_no_capacity`: 192 to 224 vCPU already running beside 32 vCPU in flight, -32 to 0 vCPU left) and cancelled by id after its 600 s capacity wait; the harness wrote no record for it. `klt-sim-fbcc070bd408`, the manifest's step at tt, low resistors, −40 °C, 3.30 V, was refused at three of its launch attempts (`batch_no_capacity`: 224 vCPU already running, -64 to 0 vCPU left), launched after a 292 s wait and ran its 1472 decks in 1245 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.28 to 7.00 s, and it is record [`20261227-041124-22d3943`](records/20261227-041124-22d3943.md). `klt-sim-172521ffc409`, the manifest's step at tt, high resistors, 25 °C, 2.97 V, was refused at four of its launch attempts (`batch_no_capacity`: 208 to 224 vCPU already running beside 32 vCPU in flight, -32 to 0 vCPU left), launched after a 639 s wait and ran its 1472 decks in 1253 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.31 to 6.65 s, and it is record [`20261227-041840-22d3943`](records/20261227-041840-22d3943.md). `klt-sim-2ab66f207c30`, the manifest's step at tt, high resistors, 25 °C, 3.30 V, was refused once (`batch_no_capacity`: 224 vCPU already running, 0 vCPU left), launched after a 81 s wait and ran its 1472 decks in 1240 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.32 to 6.95 s, and it is record [`20261227-042000-22d3943`](records/20261227-042000-22d3943.md). `klt-sim-98f04e52f043`, the manifest's step at tt, high resistors, 25 °C, 3.63 V, was refused at both of its launch attempts (`batch_no_capacity`: 208 to 224 vCPU already running beside 32 vCPU in flight, -16 to 0 vCPU left), launched after a 423 s wait and ran its 1472 decks in 1238 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.31 to 6.81 s, and it is record [`20261227-042140-22d3943`](records/20261227-042140-22d3943.md). `klt-sim-12f24d325f19`, the manifest's step at tt, high resistors, −40 °C, 2.97 V, was refused at both of its launch attempts (`batch_no_capacity`: 208 to 224 vCPU already running beside 32 vCPU in flight, -16 to 0 vCPU left), launched after a 651 s wait and ran its 1472 decks in 1234 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.27 to 6.67 s, and it is record [`20261227-042244-22d3943`](records/20261227-042244-22d3943.md). `klt-sim-1db0576103ee`, the manifest's step at tt, high resistors, 125 °C, 2.97 V, was refused at both of its launch attempts (`batch_no_capacity`: 192 to 208 vCPU already running beside 32 vCPU in flight, -16 to 0 vCPU left), launched after a 119 s wait and ran its 1472 decks in 1246 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.35 to 6.81 s, and it is record [`20261227-042830-22d3943`](records/20261227-042830-22d3943.md). `klt-sim-419486b8ff48`, the manifest's step at tt, high resistors, 125 °C, 3.30 V, was refused once (`batch_no_capacity`: 224 vCPU already running, 0 vCPU left), launched after a 238 s wait and ran its 1472 decks in 1249 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.31 to 6.67 s, and it is record [`20261227-043330-22d3943`](records/20261227-043330-22d3943.md). `klt-sim-8994d11078ef`, the manifest's step at tt, high resistors, 125 °C, 3.63 V, was refused once (`batch_no_capacity`: 224 vCPU already running, 0 vCPU left), launched after a 487 s wait and ran its 1472 decks in 1255 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.32 to 6.66 s, and it is record [`20261227-044410-22d3943`](records/20261227-044410-22d3943.md). `klt-sim-7f6dfebc9a74`, the manifest's step at ff, typical resistors, −40 °C, 2.97 V, launched at its first attempt and ran its 1472 decks in 1264 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.32 to 6.99 s, and it is record [`20261227-045031-22d3943`](records/20261227-045031-22d3943.md). `klt-sim-fa45139d843f`, the manifest's step at ff, typical resistors, −40 °C, 3.30 V, was refused once (`batch_no_capacity`: 192 vCPU already running beside 32 vCPU in flight, 0 vCPU left), launched after a 120 s wait and ran its 1472 decks in 1259 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.33 to 7.00 s, and it is record [`20261227-045131-22d3943`](records/20261227-045131-22d3943.md). `klt-sim-501dc3fe29eb`, the manifest's step at ff, typical resistors, −40 °C, 3.63 V, was refused once (`batch_no_capacity`: 192 vCPU already running beside 32 vCPU in flight, 0 vCPU left), launched after a 83 s wait and ran its 1472 decks in 1244 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.30 to 7.21 s, and it is record [`20261227-045251-22d3943`](records/20261227-045251-22d3943.md). `klt-sim-320716b31ba1`, the manifest's step at ff, typical resistors, 25 °C, 2.97 V, launched at its first attempt and ran its 1472 decks in 1251 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.36 to 6.79 s, and it is record [`20261227-050001-22d3943`](records/20261227-050001-22d3943.md). Twenty-eight submissions, twenty-two records. Six were refused at every launch attempt (18 refusals in all, each reading 192 to 224 vCPU already running beside 32 to 64 vCPU in flight, −64 to 0 vCPU left), stayed `pending` after their client gave up, and were cancelled by id: `klt-sim-1e1a97aa868c` (tt, low resistors, −40 °C, 3.30 V; 4 refusals); `klt-sim-a4efb4cf3b9e` (tt, low resistors, 25 °C, 3.63 V; 2 refusals); `klt-sim-0e2c7e2b1d9d` (tt, low resistors, −40 °C, 3.30 V; 3 refusals); `klt-sim-c712e718a46d` (tt, low resistors, −40 °C, 3.30 V; 3 refusals); `klt-sim-85a2ed5660e5` (tt, high resistors, −40 °C, 2.97 V; 2 refusals); `klt-sim-9d6501b7f80d` (tt, high resistors, −40 °C, 2.97 V; 4 refusals). Every deck of the day took 6.26 to 7.41 s on an `m6i.4xlarge` with eight workers, and no launch waited more than 651 s. The bounds of this run: the rows of tt transistors with low resistors and with high resistors hold all nine of their corners; the fast process with typical resistors holds four of its nine, −40 °C at the three supplies and 25 °C at 2.97 V. The other nine rows, 81 cells, are untouched.

**The fast process's two rows and the slow process's typical-resistor row opened (2026-12-27, 06:26 UTC on).** Each submitted as the README's command has it, with up to six of this bench's submissions on the fleet at once while the budget allowed (below). `klt-sim-4976ed64f58a`, the manifest's step at ff, typical resistors, 25 °C, 3.30 V, launched at its first attempt and ran its 1472 decks in 1396 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.36 to 7.15 s, and it is record [`20261227-062651-a2846fb`](records/20261227-062651-a2846fb.md). `klt-sim-a21d856de503`, ff, 25 °C, 3.63 V, launched at its first attempt and ran 1428 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.34 to 6.85 s, and it is record [`20261227-062728-a2846fb`](records/20261227-062728-a2846fb.md). `klt-sim-ad3704d48a0f`, ff, 125 °C, 2.97 V, `klt-sim-e205f93b96fc`, ff, 125 °C, 3.30 V, and `klt-sim-338e68bda926`, ff, 125 °C, 3.63 V (refused once, `batch_no_capacity`, before its launch), each launched at once, and all three were reclaimed by Spot at about 06:46 UTC, 964 to 1089 s into their runs at the client's first report of it; a reclaimed job's client keeps polling its `interrupted` job, so each was stopped, its job cancelled by id (nothing was left to cancel) and its corner submitted again; the harness wrote no record for any of them. `klt-sim-7e5cf3b6f2a5`, ff, high resistors, −40 °C, 2.97 V, launched at its first attempt and ran 1451 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.30 to 6.87 s, and it is record [`20261227-065023-a2846fb`](records/20261227-065023-a2846fb.md). `klt-sim-967d60a239a3`, ff, high resistors, −40 °C, 3.30 V, launched at once and was reclaimed by Spot at about 07:03 UTC, 682 s in; stopped and resubmitted the same way; no record. The resubmissions `klt-sim-19d2b4cb7feb` (ff, 125 °C, 2.97 V), `klt-sim-cd55755dc61b` (ff, 125 °C, 3.63 V) and `klt-sim-b6be8b7f3718` (ff, high resistors, −40 °C, 3.30 V) each launched at their first attempt and ran 1441, 1508 and 1517 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.39 to 7.30, in 6.36 to 6.73 and in 6.31 to 6.97 s, and they are records [`20261227-071152-a2846fb`](records/20261227-071152-a2846fb.md), [`20261227-071244-a2846fb`](records/20261227-071244-a2846fb.md) and [`20261227-071316-a2846fb`](records/20261227-071316-a2846fb.md). The resubmission `klt-sim-dd92a910dd5c` (ff, 125 °C, 3.30 V) and `klt-sim-90c74279faf2` (ff, high resistors, −40 °C, 3.63 V) and `klt-sim-bdfbb18ca398` (ff, high resistors, 25 °C, 2.97 V) each launched at once and all three were reclaimed by Spot at about 07:28 UTC, 814 to 942 s in; stopped and requeued behind the remaining matrix, not submitted again in this step; no record. `klt-sim-ce6053249631`, ff, high resistors, 25 °C, 3.30 V, `klt-sim-88e23eeb2b4d`, ff, high resistors, 25 °C, 3.63 V, `klt-sim-de53ce9dbe27`, ff, high resistors, 125 °C, 2.97 V, `klt-sim-c15292a997bf`, ff, high resistors, 125 °C, 3.30 V, and `klt-sim-8055644247b4`, ff, high resistors, 125 °C, 3.63 V, each launched at their first attempt and ran 1357, 1395, 1353, 1360 and 1357 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.33 to 6.76, in 6.30 to 6.84, in 6.34 to 6.68, in 6.33 to 6.75 and in 6.35 to 7.58 s, and they are records [`20261227-073228-a2846fb`](records/20261227-073228-a2846fb.md), [`20261227-073321-a2846fb`](records/20261227-073321-a2846fb.md), [`20261227-073344-a2846fb`](records/20261227-073344-a2846fb.md), [`20261227-073632-a2846fb`](records/20261227-073632-a2846fb.md) and [`20261227-073814-a2846fb`](records/20261227-073814-a2846fb.md). `klt-sim-3cfe18e03e4c`, the manifest's step at ss, typical resistors, −40 °C, 2.97 V, launched at its first attempt and ran 1356 s on an `m6i.4xlarge` with eight workers; every deck finished, in 6.29 to 7.09 s, and it is record [`20261227-073858-a2846fb`](records/20261227-073858-a2846fb.md). Nineteen submissions, twelve records; seven jobs lost to Spot reclaims in three waves, each wave taking every one of this bench's instances then running. At 06:22 UTC `klt sim --list-jobs` had read 160 vCPU in use and no launch reservation; at 06:30, 176 vCPU in use under 64 vCPU of reservations, −16 vCPU left; at 07:09, after the first wave, 96 vCPU in use; at 07:33, 144 vCPU in use under 32 vCPU of reservations. Of those nineteen, one had its first launch attempt refused and launched at its second; none waited more than 62 s to launch. Every deck they finished took 6.29 to 7.58 s on an `m6i.4xlarge` with eight workers. After this step's first push, at 08:20 UTC, two of the three corners reclaimed at 07:28 UTC were submitted again: `klt-sim-45d96195ca2a`, ff, high resistors, −40 °C, 3.63 V, and `klt-sim-d891ec87f289`, ff, high resistors, 25 °C, 2.97 V, each launched at its first attempt on a `c6i.4xlarge` with `environment.max_workers: 8` and run in 1348 and 1410 s; every deck finished, in 6.29 to 6.79 and in 6.36 to 7.49 s, and they are records [`20261227-082035-d7ff4f5`](records/20261227-082035-d7ff4f5.md) and [`20261227-082100-d7ff4f5`](records/20261227-082100-d7ff4f5.md): the row of ff transistors and high resistors holds all nine of its corners. The third, `klt-sim-92b59ca53e65`, ff, typical resistors, 125 °C, 3.30 V, was refused at all six of its launch attempts (`batch_no_capacity`: 224 vCPU already running, 0 vCPU left), stayed `pending` after its client gave up and was cancelled by id; the harness wrote no record for it. Twenty-two submissions in all, fourteen records, seven reclaims, one refused at every launch attempt. The bounds of this run: the fast process with typical resistors holds eight of its nine corners (not hot at 3.30 V); the slow process with typical resistors holds its cold corner at 2.97 V. Seven rows, 63 cells, are wholly unrecorded (ss with low resistors and all of fs and sf); with the one cell left in ff with typical resistors and the eight in ss with typical resistors, 72 cells remain, and the fast process's corner hot at 3.30 V with typical resistors is the first to submit next.

**The slow process's typical-resistor row closed and its low-resistor row opened (2026-12-27, 09:55 UTC on).** Each submitted as the README's command has it, by a watcher on the dispatch worker that keeps up to six of this bench's submissions on the fleet at once: a submission goes in whenever one of the six slots is free and its `klt sim` client competes for room under the 600 s capacity wait, and one whose client gives that wait up is cancelled by id and its corner submitted again, up to six times. `klt-sim-b31ad7d47852`, the manifest's step at ss, 25 °C, 3.63 V, was refused at 4 of its launch attempts (`batch_no_capacity`) and launched after a wait of about 196 s, and ran its 1472 decks in 1242 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.31 to 6.68 s, and it is record [`20261227-100014-8ae537e`](records/20261227-100014-8ae537e.md). `klt-sim-2f0006ad6657`, the manifest's step at ss, −40 °C, 3.30 V, was refused once (`batch_no_capacity`) and launched after a wait of about 9 s, and ran its 1472 decks in 1245 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.26 to 6.96 s, and it is record [`20261227-100952-8ae537e`](records/20261227-100952-8ae537e.md) (the corner's second submission). `klt-sim-e232d6dd7160`, the manifest's step at ss, −40 °C, 3.63 V, was refused at 3 of its launch attempts (`batch_no_capacity`) and launched after a wait of about 94 s, and ran its 1472 decks in 1243 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.27 to 6.70 s, and it is record [`20261227-101118-8ae537e`](records/20261227-101118-8ae537e.md) (the corner's second submission). `klt-sim-626418fd126b`, the manifest's step at ff, 125 °C, 3.30 V, launched at its first attempt, and ran its 1472 decks in 1245 s on an `c6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.36 to 6.72 s, and it is record [`20261227-102038-8ae537e`](records/20261227-102038-8ae537e.md) (the corner's third submission). `klt-sim-e80c2b0b896a`, the manifest's step at ss, 125 °C, 2.97 V, was refused at 2 of its launch attempts (`batch_no_capacity`) and launched after a wait of about 98 s, and ran its 1472 decks in 1243 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.36 to 6.63 s, and it is record [`20261227-103020-8ae537e`](records/20261227-103020-8ae537e.md). `klt-sim-c3a7e7973303`, the manifest's step at ss, 25 °C, 2.97 V, was refused once (`batch_no_capacity`) and launched after a wait of about 10 s, and ran its 1472 decks in 1254 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.35 to 7.00 s, and it is record [`20261227-103244-8ae537e`](records/20261227-103244-8ae537e.md) (the corner's fourth submission). `klt-sim-87174e08d802`, the manifest's step at ss, 25 °C, 3.30 V, was refused at 4 of its launch attempts (`batch_no_capacity`) and launched after a wait of about 461 s, and ran its 1472 decks in 1242 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.34 to 7.11 s, and it is record [`20261227-103315-8ae537e`](records/20261227-103315-8ae537e.md) (the corner's fourth submission). `klt-sim-72f2092a5e77`, the manifest's step at ss, 125 °C, 3.30 V, was refused at 2 of its launch attempts (`batch_no_capacity`) and launched after a wait of about 48 s, and ran its 1472 decks in 1264 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.37 to 6.74 s, and it is record [`20261227-103338-8ae537e`](records/20261227-103338-8ae537e.md). `klt-sim-02e0fe87da45`, the manifest's step at ss, 125 °C, 3.63 V, was refused once (`batch_no_capacity`) and launched after a wait of about 9 s, and ran its 1472 decks in 1248 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.33 to 6.67 s, and it is record [`20261227-103923-8ae537e`](records/20261227-103923-8ae537e.md). `klt-sim-47993d803bac`, the manifest's step at ss, low resistors, −40 °C, 2.97 V, was refused at 2 of its launch attempts (`batch_no_capacity`) and launched after a wait of about 39 s, and ran its 1472 decks in 1246 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.25 to 6.95 s, and it is record [`20261227-104336-8ae537e`](records/20261227-104336-8ae537e.md). `klt-sim-27c6ceecc404`, the manifest's step at ss, low resistors, −40 °C, 3.30 V, launched at its first attempt, and ran its 1472 decks in 1288 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.30 to 7.05 s, and it is record [`20261227-105619-8ae537e`](records/20261227-105619-8ae537e.md). `klt-sim-4e2ef11eaa02`, the manifest's step at ss, low resistors, −40 °C, 3.63 V, launched at its first attempt, and ran its 1472 decks in 1244 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.26 to 6.97 s, and it is record [`20261227-105733-8ae537e`](records/20261227-105733-8ae537e.md). `klt-sim-ca965be57673`, the manifest's step at ss, low resistors, 25 °C, 2.97 V, launched at its first attempt, and ran its 1472 decks in 1244 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.29 to 6.99 s, and it is record [`20261227-105907-8ae537e`](records/20261227-105907-8ae537e.md). `klt-sim-31bc544430f2`, the manifest's step at ss, low resistors, 25 °C, 3.30 V, launched at its first attempt, and ran its 1472 decks in 1255 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.30 to 7.30 s, and it is record [`20261227-110303-8ae537e`](records/20261227-110303-8ae537e.md). `klt-sim-07d65fbe305d`, the manifest's step at ss, low resistors, 25 °C, 3.63 V, launched at its first attempt, and ran its 1472 decks in 1245 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.28 to 6.82 s, and it is record [`20261227-110633-8ae537e`](records/20261227-110633-8ae537e.md). `klt-sim-821e129b69dc`, the manifest's step at ss, low resistors, 125 °C, 2.97 V, launched at its first attempt, and ran its 1472 decks in 1269 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished, in 6.37 to 6.83 s, and it is record [`20261227-110830-8ae537e`](records/20261227-110830-8ae537e.md). Twenty-six submissions, sixteen records; ten were refused at every launch attempt (47 refusals in all, each reading 208 to 224 vCPU already running beside 0 to 64 vCPU in flight, −64 to 0 vCPU left), stayed `pending` after its client gave up and were cancelled by id: `klt-sim-6c19b057fb4e` and `klt-sim-7f68e6f6a635` (ff, 125 °C, 3.30 V; 5 refusals, first submission and 4 refusals, second submission); `klt-sim-1f8de52774d7` (ss, −40 °C, 3.30 V; 7 refusals, first submission); `klt-sim-7bbe846f35b8` (ss, −40 °C, 3.63 V; 3 refusals, first submission); `klt-sim-db7b51d7e021` and `klt-sim-d4214f718143` and `klt-sim-104e1190d97f` (ss, 25 °C, 2.97 V; 5 refusals, first submission and 6 refusals, second submission and 3 refusals, third submission); `klt-sim-01fa0caea0c0` and `klt-sim-275a0b8fd6b4` and `klt-sim-58dae973bc90` (ss, 25 °C, 3.30 V; 4 refusals, first submission and 6 refusals, second submission and 4 refusals, third submission); the harness wrote no record for any of them. No job was reclaimed by Spot. From 09:49 to 10:56 UTC the budget stayed full (176 to 224 vCPU in use under 0 to 64 vCPU of reservations); from 10:59 to 11:10 UTC it read 160 to 176 vCPU in use, and the last six submissions each launched at their first attempt; at 11:12 UTC it was full again. Every deck took 6.25 to 7.30 s on an `m6i.4xlarge` with eight workers, except the fast process hot at 3.30 V's, which took 6.36 to 6.72 s on a `c6i.4xlarge`; no launch waited more than 461 s. Nothing of this issue is left on the fleet. The bounds of this run: the rows of ss transistors with typical resistors and of ff transistors with typical resistors hold all nine of their corners; the slow process with low resistors holds six of its nine (not hot at 3.30 V and 3.63 V). With the 56 cells left, six rows are wholly unrecorded (all of fs and sf), and the other 2 are the slow process with low resistors, hot, at 3.30 V and 3.63 V.

In a printed section, the paragraph's "minima lie" and "maxima lie" clauses place each code as the section's code table does (its deepest minimum, its highest maximum), so a maximum one grid point above the code's onset counts. The maxima ranges written by hand below, in the corner sections and in [What the codes do](#what-the-codes-do), leave such a maximum out. That affects twelve of the twenty-seven corners: code 28 at ss, −40 °C (12.7 µA), code 28 at ff, −40 °C (20.16 µA), code 29 at ff, 125 °C (14.3 µA), whose section gives no maxima range, code 28 at tt, 25 °C, 3.63 V (18 µA), code 27 at tt, −40 °C, 3.63 V (20.16 µA), code 28 at tt, 125 °C, 3.63 V (18 µA), code 28 at ss, 25 °C, 2.97 V (12.7 µA), codes 23, 26, 27 and 29 at ss, 25 °C, 3.63 V (14.25, 22.63, 17.96 and 10.08 µA), codes 22, 28 and 29 at ss, −40 °C, 3.63 V (17.96, 14.25 and 10.08 µA), codes 15, 20, 23, 25 and 29 at ss, 125 °C, 3.63 V (32, 32, 16, 28.51 and 10.08 µA), code 29 at ff, 25 °C, 3.63 V (14.25 µA) and code 0 at ff, 125 °C, 2.97 V (101.6 µA). Compare a printed maxima range with a hand-written one with that difference in mind. At the typical process's two skewed-resistor rows, recorded on 2026-12-27 from 03:30 UTC on, the same holds for codes 27 and 29 at tt, low resistors, −40 °C, 3.63 V (22.63 and 12.7 µA), codes 23 and 29 at tt, low resistors, 25 °C, 3.63 V (20.16 and 12.7 µA), code 23 at tt, low resistors, 125 °C, 3.63 V (22.63 µA), codes 23, 28 and 29 at tt, high resistors, −40 °C, 3.63 V (16, 16 and 11.31 µA), codes 23, 27 and 29 at tt, high resistors, 25 °C, 3.63 V (18, 20.16 and 11.31 µA) and codes 22, 23 and 29 at tt, high resistors, 125 °C, 3.63 V (25.4, 20.16 and 11.31 µA); each lies under the hand-written maxima range's lower end.

**The evidence form.** The six records here hold every point's raw log: 1472 committed files and 25 MB a record, so the remaining 129 corners would be about 3.2 GB and 190,000 files, the brake noted in PR #28. From now on a record is taken under the compact evidence form (`--evidence-form compact`): one committed file per record, `corners/<record-id>/points.txt`, with a block per point holding that point's ngspice output verbatim -- every measurement, every `.meas` result, every note, warning and error -- without the initial-transient solution table and the `Reference value` notices, and with the stress block's 214 per-device lines replaced by the largest value per device model and metric with the device that printed it (`s_<model>_<metric> = <value> <device>`). Every stress check is a `max` check against a limit the device model's rating sets (for `ires`, scaled by the device's width; the form refuses a group whose devices have different limits), so that is what each point's verdict is decided by; over the committed logs, the summary reproduces every sampled point's recorded verdict, PASS and FAIL both ([`sim/tests/test_evidence_form.py`](../tests/test_evidence_form.py)). A record is then 2.3 MB in one file, a tenth, and the 135-corner matrix about 310 MB in 135 files. The six records already committed are unchanged (append-only); a point's full log is regenerated from the record's `frozen/` inputs by `harness.runner.compose_deck`. What is kept and what is not: [`harness/README.md`](../harness/README.md#evidence-forms---evidence-form).

`diagnostics/tuning_continuity.py` prints every table on this page and, with
`--write`, puts each corner's full reading under `tuning/`: one document per
corner and record, with every lock range, every sign change and every note.
The readings are permanent, so it writes one only for a record that meets the
coverage conditions above: the whole grid, with its finished evidence.
The two revised fast-corner readings have the suffix `__lock-ranges.md`.
They resolve the disconnected lock ranges within a code that the original
reports combined into one frequency interval.
Pass `--record <id>` for each record to read, or omit it to read every finished
record. For a time-step check, include both the full-step and half-step records.
Both must cover the complete grid at the same PVT point. The diagnostic matches
their input hashes, simulator and PDK versions, measurement settings and deck
commands. It generates the expected commands from the record's hashed manifest
at each step, including the shorter oscillator padding period at half step.
If the circuit inputs have changed since a historical run, acquire a full-step
baseline with the same inputs as the half-step run.

For each setup, the coverage table links the earliest eligible full-step record
to the newest matching half-step check. `--write` adds the comparison under
`tuning/<full-id>__vs__<half-id>.md` alongside the historical tuning report.
The comparison reports each step's gaps and the lowest frequency reachable
from the top. It gives the counts and worst voltage and current excursions of
oscillating points outside ratings even when the records share no rated frequency.

## How a corner is read

The bench infers a lock range from adjacent points that pass the ratings over the whole transient and satisfy DR-004's provisional counting rule. The rule requires six rising crossings and at least 1 mV differential amplitude (half peak-to-peak) somewhere in the 20–90 ns window. A decaying transient can meet both conditions early. The historical readings call a point that meets this rule “sustained.” “First rule pass” (“oscillates from” in the historical tables) is the first current that passes the rule, and a lock range or sign change is an inference from the frequencies of passing samples. The fast-corner replay below checks the amplitude late in the window. [DR-004](../../spec/decision-records/DR-004-top-oscillation-frequency.md#consequences) · [Fast-corner ring-down](#fast-corner-ring-down)

The tuning slope is read between two neighbouring grid points, as the change in frequency from one to the next; a change larger than DR-004's 129 kHz has a sign, a smaller one is within the measurement uncertainty and has none. A lock range is a connected run of grid points on which every signed change has the same sign: steps without a sign at a run's ends, or between two signed steps of one sign, belong to it, and steps without a sign between a falling and a rising step belong to neither but bracket the sign change, from the last point before it to the first point after it (at the one point, when the two are the same). A run of points whose changes never have a sign has no lock range, and so has a single point: the code fails row 5 there and contributes no frequency. A code's frequency span is the union of its lock ranges' spans. A corner's spans, over every code that has one, are merged; a gap is a stretch between two merged spans that no code reaches on a lock range, and the lowest frequency reached without a gap from the top is the lower edge of the merged span holding the corner's top frequency. A point with an amplitude in the window and no frequency there (slower than the window counts, or still starting) is listed, never read as a stopped oscillation.

For each code N, the last two table columns compare its rated lock ranges with those of code N+1 in numeric order. The shared frequencies are where a loop could change between these codes, possibly at different tail currents. A single shared endpoint is marked `touch`. The pair's gaps are the open intervals between bands reached by either code. A pair can share frequencies in one band and still leave a gap elsewhere. If either code has no rated lock range, the table names it and shows `--` for its gap edges. The corner-wide result below includes every code, so another code can cover a gap in a pair. Across the six 2026-12-07 records, 157 of the 186 pairs share a frequency on their inferred rated lock ranges, 23 have disjoint ranges, and six include code 31, which has no range.

## Result: one line per corner

The top frequency is the highest frequency on any code's lock range; at forty-three corners where the two benches' peaks sit at the same tail current it equals the top-frequency bench's exactly, and at the other twenty the difference is the grid: this bench's six points per octave find a peak the top-frequency bench's three per octave never sampled. The last three columns are about the oscillating points outside the PDK ratings.

| Transistor | Resistor | Temp (C) | Supply (V) | Top frequency (GHz) | Code | Lowest without a gap (GHz) | Code | Gaps | Widest gap (MHz) | Contains 2.578125 GHz | Reaches 1.25 GHz | Points outside the ratings | Lowest without a gap, those counted (GHz) | Code |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tt | typical | 25 | 3.30 | 2.3152 | 0 | 0.1559 | 30 | 0 | -- | no | yes | 8 | 0.1559 | 30 |
| ff | min | −40 | 3.63 | 3.6599 | 0 | 1.0134 | 27 | 3 | 267.3815 | yes | yes | 235 | 0.2635 | 30 |
| ss | max | 125 | 2.97 | 1.3186 | 0 | 0.1677 | 29 | 1 | 16.2615 | no | yes | 15 | 0.1677 | 29 |
| tt | typical | 125 | 2.97 | 1.8097 | 0 | 0.2232 | 29 | 1 | 4.9724 | no | yes | 3 | 0.2232 | 29 |
| ff | min | 125 | 3.63 | 3.0352 | 0 | 1.0241 | 21 | 5 | 200.0977 | yes | yes | 297 | 0.1946 | 30 |
| ss | max | −40 | 2.97 | 1.6458 | 0 | 0.2268 | 29 | 1 | 28.3928 | no | yes | 38 | 0.2268 | 29 |
| tt | typical | −40 | 2.97 | 2.2401 | 0 | 0.3026 | 29 | 1 | 18.7884 | no | yes | 20 | 0.3026 | 29 |
| tt | typical | −40 | 3.30 | 2.5227 | 0 | 0.1803 | 30 | 0 | -- | no | yes | 13 | 0.1803 | 30 |
| tt | typical | 25 | 3.63 | 2.5623 | 0 | 0.8530 | 26 | 3 | 131.4578 | no | yes | 354 | 0.1758 | 30 |
| tt | typical | −40 | 3.63 | 2.7720 | 0 | 0.9496 | 26 | 3 | 116.1410 | yes | yes | 311 | 0.2022 | 30 |
| tt | typical | 25 | 2.97 | 2.0408 | 0 | 0.2641 | 29 | 1 | 15.1037 | no | yes | 12 | 0.2641 | 29 |
| tt | typical | 125 | 3.30 | 2.0683 | 0 | 0.1309 | 30 | 0 | -- | no | yes | 0 | -- | -- |
| tt | typical | 125 | 3.63 | 2.3039 | 0 | 0.6889 | 22 | 3 | 118.7192 | no | yes | 388 | 0.1490 | 30 |
| ss | max | 25 | 3.30 | 1.7260 | 0 | 0.2306 | 29 | 1 | 13.5326 | no | yes | 18 | 0.2306 | 29 |
| ss | max | 25 | 2.97 | 1.4954 | 0 | 0.1982 | 29 | 1 | 24.4174 | no | yes | 28 | 0.1982 | 29 |
| ss | max | 25 | 3.63 | 1.9340 | 0 | 0.7776 | 15 | 4 | 76.0385 | no | yes | 474 | 0.2625 | 29 |
| ss | max | −40 | 3.30 | 1.8830 | 0 | 0.2646 | 29 | 1 | 15.5767 | no | yes | 24 | 0.2646 | 29 |
| ss | max | 125 | 3.30 | 1.5361 | 0 | 0.1957 | 29 | 1 | 7.2911 | no | yes | 9 | 0.1957 | 29 |
| ss | max | −40 | 3.63 | 2.0930 | 0 | 0.7572 | 21 | 3 | 63.8867 | no | yes | 421 | 0.1568 | 30 |
| ss | max | 125 | 3.63 | 1.7352 | 0 | 0.6820 | 25 | 4 | 89.7084 | no | yes | 530 | 0.1135 | 30 |
| ff | min | −40 | 2.97 | 3.0387 | 0 | 0.2087 | 30 | 0 | -- | yes | yes | 9 | 0.2087 | 30 |
| ff | min | −40 | 3.30 | 3.3707 | 0 | 0.2367 | 30 | 0 | -- | yes | yes | 5 | 0.2367 | 30 |
| ff | min | 25 | 2.97 | 2.7624 | 0 | 0.1790 | 30 | 0 | -- | yes | yes | 3 | 0.1790 | 30 |
| ff | min | 25 | 3.30 | 3.0885 | 0 | 0.2045 | 30 | 0 | -- | yes | yes | 1 | 0.2045 | 30 |
| ff | min | 25 | 3.63 | 3.3784 | 0 | 0.9959 | 22 | 4 | 240.4517 | yes | yes | 274 | 0.2288 | 30 |
| ff | min | 125 | 2.97 | 2.4491 | 0 | 0.1511 | 30 | 0 | -- | no | yes | 0 | -- | -- |
| ff | min | 125 | 3.30 | 2.7541 | 0 | 0.1726 | 30 | 0 | -- | yes | yes | 0 | -- | -- |
| tt | min | −40 | 2.97 | 2.3405 | 0 | 0.3078 | 29 | 1 | 23.9975 | no | yes | 20 | 0.3078 | 29 |
| tt | min | −40 | 3.63 | 2.9238 | 0 | 1.1322 | 15 | 4 | 127.0266 | yes | yes | 400 | 0.2050 | 30 |
| tt | min | 25 | 2.97 | 2.0991 | 0 | 0.2670 | 29 | 1 | 18.0115 | no | yes | 13 | 0.2670 | 29 |
| tt | min | 25 | 3.30 | 2.3954 | 0 | 0.3075 | 29 | 1 | 1.6924 | no | yes | 8 | 0.3075 | 29 |
| tt | min | 125 | 2.97 | 1.8241 | 0 | 0.2257 | 29 | 1 | 7.5471 | no | yes | 3 | 0.2257 | 29 |
| tt | min | 125 | 3.30 | 2.1009 | 0 | 0.1318 | 30 | 0 | -- | no | yes | 0 | -- | -- |
| tt | min | 125 | 3.63 | 2.3556 | 0 | 0.8231 | 21 | 4 | 120.5909 | no | yes | 493 | 0.1495 | 30 |
| tt | min | 25 | 3.63 | 2.6615 | 0 | 1.0327 | 25 | 4 | 140.4579 | yes | yes | 450 | 0.1767 | 30 |
| tt | max | −40 | 3.30 | 2.3941 | 0 | 0.1783 | 30 | 0 | -- | no | yes | 12 | 0.1783 | 30 |
| tt | max | −40 | 3.63 | 2.6216 | 0 | 0.8810 | 26 | 3 | 101.1623 | yes | yes | 235 | 0.1998 | 30 |
| tt | min | −40 | 3.30 | 2.6486 | 0 | 0.3554 | 29 | 1 | 6.1389 | yes | yes | 13 | 0.3554 | 29 |
| tt | max | 25 | 2.97 | 1.9744 | 0 | 0.2600 | 29 | 1 | 10.9336 | no | yes | 12 | 0.2600 | 29 |
| tt | max | 25 | 3.30 | 2.2279 | 0 | 0.1548 | 30 | 0 | -- | no | yes | 8 | 0.1548 | 30 |
| tt | max | 25 | 3.63 | 2.4549 | 0 | 0.8202 | 26 | 3 | 119.2656 | no | yes | 281 | 0.1747 | 30 |
| tt | max | −40 | 2.97 | 2.1373 | 0 | 0.2986 | 29 | 1 | 14.7312 | no | yes | 18 | 0.2986 | 29 |
| tt | max | 125 | 2.97 | 1.7802 | 0 | 0.2209 | 29 | 1 | 2.6048 | no | yes | 3 | 0.2209 | 29 |
| tt | max | 125 | 3.30 | 2.0209 | 0 | 0.1301 | 30 | 0 | -- | no | yes | 0 | -- | -- |
| tt | max | 125 | 3.63 | 2.2403 | 0 | 0.6633 | 22 | 4 | 109.2518 | no | yes | 309 | 0.1482 | 30 |
| ff | typical | −40 | 2.97 | 2.8746 | 0 | 0.2074 | 30 | 0 | -- | yes | yes | 9 | 0.2074 | 30 |
| ff | typical | −40 | 3.30 | 3.1733 | 0 | 0.2348 | 30 | 0 | -- | yes | yes | 5 | 0.2348 | 30 |
| ff | typical | −40 | 3.63 | 3.4373 | 0 | 0.9441 | 27 | 3 | 265.6870 | yes | yes | 172 | 0.2614 | 30 |
| ff | typical | 25 | 2.97 | 2.6616 | 0 | 0.1779 | 30 | 0 | -- | yes | yes | 3 | 0.1779 | 30 |
| ff | typical | 25 | 3.30 | 2.9566 | 0 | 0.2027 | 30 | 0 | -- | yes | yes | 1 | 0.2027 | 30 |
| ff | typical | 25 | 3.63 | 3.2202 | 0 | 0.7598 | 28 | 2 | 227.7755 | yes | yes | 193 | 0.2266 | 30 |
| ff | max | −40 | 2.97 | 2.7136 | 0 | 0.2063 | 30 | 0 | -- | yes | yes | 9 | 0.2063 | 30 |
| ff | typical | 125 | 2.97 | 2.4048 | 0 | 0.1507 | 30 | 0 | -- | no | yes | 0 | -- | -- |
| ff | typical | 125 | 3.63 | 2.9458 | 0 | 0.9756 | 21 | 5 | 193.0509 | yes | yes | 216 | 0.1934 | 30 |
| ff | max | −40 | 3.30 | 2.9875 | 0 | 0.2332 | 30 | 0 | -- | yes | yes | 5 | 0.2332 | 30 |
| ff | max | 25 | 3.30 | 2.8192 | 0 | 0.2012 | 30 | 0 | -- | yes | yes | 0 | -- | -- |
| ff | max | 25 | 3.63 | 3.0607 | 0 | 0.7256 | 28 | 2 | 230.7302 | yes | yes | 155 | 0.2247 | 30 |
| ff | max | 125 | 2.97 | 2.3448 | 0 | 0.1503 | 30 | 0 | -- | no | yes | 0 | -- | -- |
| ff | max | 125 | 3.30 | 2.6061 | 0 | 0.1710 | 30 | 0 | -- | yes | yes | 0 | -- | -- |
| ff | max | 125 | 3.63 | 2.8405 | 0 | 0.8242 | 22 | 4 | 199.0950 | yes | yes | 165 | 0.1924 | 30 |
| ss | typical | −40 | 2.97 | 1.7052 | 0 | 0.2299 | 29 | 1 | 31.5025 | no | yes | 37 | 0.2299 | 29 |
| ff | max | −40 | 3.63 | 3.2307 | 0 | 0.7990 | 28 | 2 | 246.5467 | yes | yes | 130 | 0.2575 | 30 |
| ff | max | 25 | 2.97 | 2.5510 | 0 | 0.1769 | 30 | 0 | -- | no | yes | 3 | 0.1769 | 30 |
| ss | typical | 25 | 3.63 | 2.0003 | 0 | 0.8093 | 15 | 4 | 83.8892 | no | yes | 581 | 0.2664 | 29 |
| ss | typical | −40 | 3.30 | 1.9631 | 0 | 0.2706 | 29 | 1 | 21.5597 | no | yes | 24 | 0.2706 | 29 |
| ss | typical | −40 | 3.63 | 2.1934 | 0 | 0.8110 | 21 | 3 | 75.4296 | no | yes | 516 | 0.3065 | 29 |
| ff | typical | 125 | 3.30 | 2.6883 | 0 | 0.1718 | 30 | 0 | -- | yes | yes | 0 | -- | -- |
| ss | typical | 125 | 2.97 | 1.3292 | 0 | 0.1690 | 29 | 1 | 17.6196 | no | yes | 15 | 0.1690 | 29 |
| ss | typical | 25 | 2.97 | 1.5272 | 0 | 0.2001 | 29 | 1 | 26.2805 | no | yes | 27 | 0.2001 | 29 |
| ss | typical | 25 | 3.30 | 1.7767 | 0 | 0.2330 | 29 | 1 | 16.0313 | no | yes | 18 | 0.2330 | 29 |
| ss | typical | 125 | 3.30 | 1.5577 | 0 | 0.1973 | 29 | 1 | 8.8524 | no | yes | 9 | 0.1973 | 29 |
| ss | typical | 125 | 3.63 | 1.7693 | 0 | 0.6984 | 25 | 4 | 96.0700 | no | yes | 620 | 0.2274 | 29 |
| ss | min | −40 | 2.97 | 1.7522 | 0 | 0.2338 | 29 | 1 | 35.3325 | no | yes | 37 | 0.2338 | 29 |
| ss | min | −40 | 3.30 | 2.0379 | 0 | 0.2734 | 29 | 1 | 24.3530 | no | yes | 24 | 0.2734 | 29 |
| ss | min | −40 | 3.63 | 2.2878 | 0 | 0.9370 | 15 | 5 | 77.4220 | no | yes | 637 | 0.3105 | 29 |
| ss | min | 25 | 2.97 | 1.5454 | 0 | 0.2011 | 29 | 1 | 27.3496 | no | yes | 27 | 0.2011 | 29 |
| ss | min | 25 | 3.30 | 1.8168 | 0 | 0.2360 | 29 | 1 | 19.0420 | no | yes | 18 | 0.2360 | 29 |
| ss | min | 25 | 3.63 | 2.0598 | 0 | 0.8581 | 15 | 4 | 100.1480 | no | yes | 697 | 0.2711 | 29 |
| ss | min | 125 | 2.97 | 1.3309 | 0 | 0.1696 | 29 | 1 | 18.2212 | no | yes | 15 | 0.1696 | 29 |

### tt transistors, typical resistors, 25 °C, 3.30 V

Record [`20261207-010914-d87033f`](records/20261207-010914-d87033f.md), 1472 points, 2526 s on the fleet.

- Top frequency on a lock range: **2.3152 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1559 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Every code from 0 to 30 oscillates and has a lock range; 1052 of the 1472 points sustain the oscillation. The top, 2.3152 GHz at code 0 and 724 µA, is above the top-frequency bench's 2.3136 GHz at 645 µA by 1.66 MHz because this grid samples a peak that bench's grid does not; at the shared 645.0796 µA this bench's own record reads 2.313589 GHz, the same as the top-frequency bench's to the quoted precision. The union of all rated code spans extends from there down to 0.1559 GHz, the minimum of code 30 at 20.16 µA: there is no gap, the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not, the top being 10 % under it. Each code's frequency falls from its onset to a minimum and rises to a maximum: the minima lie between 20.16 µA (code 30) and 181 µA (codes 1 and 2), the maxima between 57 µA (code 30) and 724 µA (code 0), and above its maximum a code's frequency falls by under 2 % per octave. The 8 points outside the ratings are code 30's from 645 µA up, where the tail node rings below ground and forward-biases the tail device's junction by up to 0.73 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 161.2699 | 1.5582 | 724.0773 | 2.3152 | 1.5582 to 2.3152 | 0 | 1.558220 to 2.252313 | none |
| 1 | 57.01752 | 181.0193 | 1.5099 | 645.0796 | 2.2523 | 1.5099 to 2.2523 | 0 | 1.509868 to 2.185254 | none |
| 2 | 50.79683 | 181.0193 | 1.4567 | 645.0796 | 2.1853 | 1.4567 to 2.1853 | 0 | 1.456729 to 2.112230 | none |
| 3 | 50.79683 | 161.2699 | 1.3986 | 645.0796 | 2.1122 | 1.3986 to 2.1122 | 0 | 1.398560 to 2.055103 | none |
| 4 | 50.79683 | 161.2699 | 1.3550 | 574.7006 | 2.0551 | 1.3550 to 2.0551 | 0 | 1.355021 to 1.972296 | none |
| 5 | 45.25483 | 161.2699 | 1.2859 | 574.7006 | 1.9723 | 1.2859 to 1.9723 | 0 | 1.285894 to 1.880226 | none |
| 6 | 45.25483 | 161.2699 | 1.2106 | 512 | 1.8802 | 1.2106 to 1.8802 | 0 | 1.210552 to 1.779825 | none |
| 7 | 40.31747 | 143.6751 | 1.1293 | 512 | 1.7798 | 1.1293 to 1.7798 | 0 | 1.394053 to 1.779825 | none |
| 8 | 50.79683 | 161.2699 | 1.3941 | 645.0796 | 2.0940 | 1.3941 to 2.0940 | 0 | 1.394053 to 2.013025 | none |
| 9 | 50.79683 | 161.2699 | 1.3291 | 574.7006 | 2.0130 | 1.3291 to 2.0130 | 0 | 1.329082 to 1.921809 | none |
| 10 | 45.25483 | 161.2699 | 1.2578 | 574.7006 | 1.9218 | 1.2578 to 1.9218 | 0 | 1.257848 to 1.824249 | none |
| 11 | 45.25483 | 161.2699 | 1.1815 | 512 | 1.8242 | 1.1815 to 1.8242 | 0 | 1.181498 to 1.743761 | none |
| 12 | 40.31747 | 143.6751 | 1.1233 | 456.1401 | 1.7438 | 1.1233 to 1.7438 | 0 | 1.123301 to 1.625051 | none |
| 13 | 35.91879 | 143.6751 | 1.0334 | 456.1401 | 1.6251 | 1.0334 to 1.6251 | 0 | 1.033410 to 1.497153 | none |
| 14 | 35.91879 | 128 | 0.9340 | 406.3747 | 1.4972 | 0.9340 to 1.4972 | 0 | 0.933973 to 1.357517 | none |
| 15 | 32 | 114.035 | 0.8274 | 362.0387 | 1.3575 | 0.8274 to 1.3575 | 0 | 1.178668 to 1.357517 | none |
| 16 | 40.31747 | 143.6751 | 1.1787 | 512 | 1.7895 | 1.1787 to 1.7895 | 0 | 1.178668 to 1.674972 | none |
| 17 | 40.31747 | 143.6751 | 1.0919 | 456.1401 | 1.6750 | 1.0919 to 1.6750 | 0 | 1.091866 to 1.548978 | none |
| 18 | 35.91879 | 128 | 0.9993 | 406.3747 | 1.5490 | 0.9993 to 1.5490 | 0 | 0.999338 to 1.411972 | none |
| 19 | 32 | 114.035 | 0.8991 | 362.0387 | 1.4120 | 0.8991 to 1.4120 | 0 | 0.899117 to 1.303560 | none |
| 20 | 28.50876 | 114.035 | 0.8239 | 322.5398 | 1.3036 | 0.8239 to 1.3036 | 0 | 0.823875 to 1.147722 | none |
| 21 | 25.39842 | 90.50967 | 0.7099 | 287.3503 | 1.1477 | 0.7099 to 1.1477 | 0 | 0.709878 to 0.984951 | none |
| 22 | 20.15874 | 80.63495 | 0.5843 | 228.0701 | 0.9850 | 0.5843 to 0.9850 | 0 | 0.584293 to 0.808505 | none |
| 23 | 16 | 64 | 0.4546 | 181.0193 | 0.8085 | 0.4546 to 0.8085 | 0 | none | 0.808505 to 0.896097 |
| 24 | 32 | 114.035 | 0.8961 | 322.5398 | 1.3555 | 0.8961 to 1.3555 | 0 | 0.896097 to 1.205776 | none |
| 25 | 28.50876 | 101.5937 | 0.7850 | 287.3503 | 1.2058 | 0.7850 to 1.2058 | 0 | 0.784965 to 1.042521 | none |
| 26 | 22.62742 | 90.50967 | 0.6664 | 256 | 1.0425 | 0.6664 to 1.0425 | 0 | 0.666387 to 0.871272 | none |
| 27 | 17.95939 | 71.83757 | 0.5376 | 203.1873 | 0.8713 | 0.5376 to 0.8713 | 0 | 0.537634 to 0.734475 | none |
| 28 | 14.25438 | 57.01752 | 0.4448 | 161.2699 | 0.7345 | 0.4448 to 0.7345 | 0 | 0.444824 to 0.534386 | none |
| 29 | 10.07937 | 40.31747 | 0.3042 | 114.035 | 0.5344 | 0.3042 to 0.5344 | 0 | 0.304159 to 0.305928 | none |
| 30 | 8 | 20.15874 | 0.1559 | 57.01752 | 0.3059 | 0.1559 to 0.3059 | 8 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, high resistors, 125 °C, 2.97 V

Record [`20261207-010916-d87033f`](records/20261207-010916-d87033f.md), 1472 points, 2502 s on the fleet.

- Top frequency on a lock range: **1.3186 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1677 GHz**, at load code 29.
- Gaps: 1.
  - From 0.1514 GHz (code 30) up to 0.1677 GHz (code 29): 16.2615 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Every code from 0 to 30 has a lock range; 1100 points sustain the oscillation. The top is 1.3186 GHz at code 0 and 456 µA (the top-frequency bench: 1.3183 GHz at 512 µA). The minima lie between 11.3 µA (code 30) and 161 µA (code 0), the maxima between 28.5 µA (code 30) and 456 µA (code 0); the slowest frequency measured is code 30's minimum, 0.0845 GHz, above the window's floor of 71.4 MHz. Here the two lowest codes do not meet: code 30's span ends at 0.1514 GHz and code 29's begins at 0.1677 GHz, a gap of 16.3 MHz, so the lowest frequency reached without a gap from the top is 0.1677 GHz, code 29's minimum, and code 30's span, 0.0845 to 0.1514 GHz, is an island below the gap. The 15 points outside the ratings are codes 29 and 30 above 322 µA, the tail junctions forward-biased by up to 0.68 mV; counting them leaves the gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 161.2699 | 1.0172 | 456.1401 | 1.3186 | 1.0172 to 1.3186 | 0 | 1.017198 to 1.269463 | none |
| 1 | 50.79683 | 143.6751 | 0.9741 | 406.3747 | 1.2695 | 0.9741 to 1.2695 | 0 | 0.974136 to 1.217071 | none |
| 2 | 50.79683 | 143.6751 | 0.9261 | 406.3747 | 1.2171 | 0.9261 to 1.2171 | 0 | 0.926099 to 1.162201 | none |
| 3 | 45.25483 | 143.6751 | 0.8770 | 362.0387 | 1.1622 | 0.8770 to 1.1622 | 0 | 0.876966 to 1.118930 | none |
| 4 | 45.25483 | 128 | 0.8417 | 322.5398 | 1.1189 | 0.8417 to 1.1189 | 0 | 0.841728 to 1.058271 | none |
| 5 | 40.31747 | 128 | 0.7859 | 322.5398 | 1.0583 | 0.7859 to 1.0583 | 0 | 0.785914 to 0.994815 | none |
| 6 | 40.31747 | 114.035 | 0.7292 | 287.3503 | 0.9948 | 0.7292 to 0.9948 | 0 | 0.729231 to 0.927942 | none |
| 7 | 35.91879 | 114.035 | 0.6696 | 256 | 0.9279 | 0.6696 to 0.9279 | 0 | 0.878012 to 0.927942 | none |
| 8 | 45.25483 | 143.6751 | 0.8780 | 362.0387 | 1.1474 | 0.8780 to 1.1474 | 0 | 0.878012 to 1.087738 | none |
| 9 | 40.31747 | 128 | 0.8247 | 322.5398 | 1.0877 | 0.8247 to 1.0877 | 0 | 0.824735 to 1.024472 | none |
| 10 | 40.31747 | 128 | 0.7706 | 287.3503 | 1.0245 | 0.7706 to 1.0245 | 0 | 0.770617 to 0.957225 | none |
| 11 | 35.91879 | 114.035 | 0.7110 | 256 | 0.9572 | 0.7110 to 0.9572 | 0 | 0.710968 to 0.907310 | none |
| 12 | 35.91879 | 101.5937 | 0.6707 | 256 | 0.9073 | 0.6707 to 0.9073 | 0 | 0.670708 to 0.836382 | none |
| 13 | 32 | 101.5937 | 0.6070 | 228.0701 | 0.8364 | 0.6070 to 0.8364 | 0 | 0.606951 to 0.762475 | none |
| 14 | 28.50876 | 90.50967 | 0.5408 | 203.1873 | 0.7625 | 0.5408 to 0.7625 | 0 | 0.540804 to 0.685370 | none |
| 15 | 22.62742 | 71.83757 | 0.4721 | 181.0193 | 0.6854 | 0.4721 to 0.6854 | 0 | none | 0.685370 to 0.713283 |
| 16 | 35.91879 | 114.035 | 0.7133 | 256 | 0.9388 | 0.7133 to 0.9388 | 0 | 0.713283 to 0.867881 | none |
| 17 | 32 | 101.5937 | 0.6518 | 228.0701 | 0.8679 | 0.6518 to 0.8679 | 0 | 0.651771 to 0.794141 | none |
| 18 | 28.50876 | 90.50967 | 0.5876 | 203.1873 | 0.7941 | 0.5876 to 0.7941 | 0 | 0.587638 to 0.718290 | none |
| 19 | 25.39842 | 80.63495 | 0.5201 | 181.0193 | 0.7183 | 0.5201 to 0.7183 | 0 | 0.520119 to 0.659179 | none |
| 20 | 22.62742 | 71.83757 | 0.4722 | 181.0193 | 0.6592 | 0.4722 to 0.6592 | 0 | 0.472157 to 0.578621 | none |
| 21 | 20.15874 | 64 | 0.4003 | 143.6751 | 0.5786 | 0.4003 to 0.5786 | 0 | 0.400324 to 0.491112 | none |
| 22 | 16 | 50.79683 | 0.3254 | 128 | 0.4911 | 0.3254 to 0.4911 | 0 | 0.325424 to 0.400365 | none |
| 23 | 11.31371 | 35.91879 | 0.2499 | 90.50967 | 0.4004 | 0.2499 to 0.4004 | 0 | none | 0.400365 to 0.522733 |
| 24 | 25.39842 | 80.63495 | 0.5227 | 181.0193 | 0.6947 | 0.5227 to 0.6947 | 0 | 0.522733 to 0.613278 | none |
| 25 | 20.15874 | 71.83757 | 0.4532 | 161.2699 | 0.6133 | 0.4532 to 0.6133 | 0 | 0.453201 to 0.529246 | none |
| 26 | 17.95939 | 57.01752 | 0.3781 | 128 | 0.5292 | 0.3781 to 0.5292 | 0 | 0.378140 to 0.439540 | none |
| 27 | 14.25438 | 45.25483 | 0.3018 | 101.5937 | 0.4395 | 0.3018 to 0.4395 | 0 | 0.301820 to 0.369106 | none |
| 28 | 11.31371 | 35.91879 | 0.2472 | 90.50967 | 0.3691 | 0.2472 to 0.3691 | 0 | 0.247173 to 0.267653 | none |
| 29 | 8 | 22.62742 | 0.1677 | 57.01752 | 0.2677 | 0.1677 to 0.2677 | 1 | none | 0.151393 to 0.167655 |
| 30 | 8 | 11.31371 | 0.0845 | 28.50876 | 0.1513 | 0.0845 to 0.1514 | 14 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, low resistors, −40 °C, 3.63 V

Record [`20261207-010915-d87033f`](records/20261207-010915-d87033f.md), 1472 points, 2502 s on the fleet. [Corrected lock ranges](tuning/20261207-010915-d87033f__ff_res_min_-40c_3.63v__lock-ranges.md).

- Top frequency on a lock range: **3.6599 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **1.0134 GHz**, at load code 27.
- Gaps: 3.
  - From 0.3880 GHz (code 30) up to 0.6553 GHz (code 29): 267.3815 MHz that no code reaches on a lock range.
  - From 0.7126 GHz (code 29) up to 0.8809 GHz (code 28): 168.2620 MHz that no code reaches on a lock range.
  - From 0.9942 GHz (code 23) up to 1.0134 GHz (code 27): 19.2009 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

At this corner, 1024 points pass the provisional counting rule, and the inferred ranges cover codes 0 to 30. Three onsets show ring-down in the [replay](#fast-corner-ring-down). The top is 3.6599 GHz at code 0 and 912 µA (the top-frequency bench: 3.6596 GHz at 1024 µA), and the nominal frequency is inside the interval. The minima lie between 128 µA (codes 0 to 4, 8 and 9) and 161 µA (codes 7, 11 to 13, 17 and 18); the maxima between 362 µA (code 27) and 912 µA (codes 0 to 4 and 8). Here the ratings bite. At 235 oscillating points of codes 14 to 30, from about 100 µA up, the take-off pair's drains -- the `clk` outputs -- reach 3.638 V, 8 mV above the 3.63 V supply, which is also the rating, and their |Vds| reaches 3.633 V; the tail junctions are forward-biased by up to 0.4 mV. Excluding those points leaves three gaps. The highest runs from 994.1621 MHz (code 23) to 1013.363 MHz (code 27). Starting at the top, the lowest reachable frequency is therefore 1.013363 GHz at code 27 and 40.31747 µA. Counting the 235 points, the spans meet all the way down to 0.2635 GHz with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 128 | 2.1607 | 912.2803 | 3.6599 | 2.1607 to 3.6599 | 0 | 2.160740 to 3.593178 | none |
| 1 | 57.01752 | 128 | 2.1134 | 912.2803 | 3.5932 | 2.1134 to 3.5932 | 0 | 2.113446 to 3.516370 | none |
| 2 | 57.01752 | 128 | 2.0612 | 912.2803 | 3.5164 | 2.0612 to 3.5164 | 0 | 2.061220 to 3.428694 | none |
| 3 | 50.79683 | 128 | 2.0032 | 912.2803 | 3.4287 | 2.0032 to 3.4287 | 0 | 2.003200 to 3.357190 | none |
| 4 | 50.79683 | 128 | 1.9593 | 912.2803 | 3.3572 | 1.9593 to 3.3572 | 0 | 1.959260 to 3.255149 | none |
| 5 | 50.79683 | 143.6751 | 1.8880 | 812.7493 | 3.2551 | 1.8880 to 3.2551 | 0 | 1.887975 to 3.139710 | none |
| 6 | 45.25483 | 143.6751 | 1.8068 | 812.7493 | 3.1397 | 1.8068 to 3.1397 | 0 | 1.806821 to 3.007313 | none |
| 7 | 45.25483 | 161.2699 | 1.7123 | 812.7493 | 3.0073 | 1.7123 to 3.0073 | 0 | 1.994931 to 3.007313 | none |
| 8 | 50.79683 | 128 | 1.9949 | 912.2803 | 3.4006 | 1.9949 to 3.4006 | 0 | 1.994931 to 3.299505 | none |
| 9 | 50.79683 | 128 | 1.9290 | 812.7493 | 3.2995 | 1.9290 to 3.2995 | 0 | 1.928978 to 3.190285 | none |
| 10 | 50.79683 | 143.6751 | 1.8535 | 812.7493 | 3.1903 | 1.8535 to 3.1903 | 0 | 1.853520 to 3.062545 | none |
| 11 | 45.25483 | 161.2699 | 1.7672 | 812.7493 | 3.0625 | 1.7672 to 3.0625 | 0 | 1.767157 to 2.961755 | none |
| 12 | 45.25483 | 161.2699 | 1.6993 | 724.0773 | 2.9618 | 1.6993 to 2.9618 | 0 | 1.699301 to 2.808728 | none |
| 13 | 40.31747 | 161.2699 | 1.5889 | 724.0773 | 2.8087 | 1.5889 to 2.8087 | 0 | 1.588879 to 2.638625 | none |
| 14 | 40.31747 | -- | -- | 645.0796 | 2.6386 | 1.4717 to 2.6386 | 3 | 1.471690 to 1.534958, 1.622990 to 2.441514 | none |
| 15 | 35.91879 | -- | -- | 574.7006 | 2.4415 | 1.3641 to 1.5350, 1.6230 to 2.4415 | 8 | 1.758152 to 2.441514 | 1.534958 to 1.622990 |
| 16 | 45.25483 | 143.6751 | 1.7582 | 724.0773 | 3.0180 | 1.7582 to 3.0180 | 0 | 1.758152 to 2.872309 | none |
| 17 | 40.31747 | 161.2699 | 1.6563 | 724.0773 | 2.8723 | 1.6563 to 2.8723 | 0 | 1.656258 to 2.703205 | none |
| 18 | 40.31747 | 161.2699 | 1.5402 | 645.0796 | 2.7032 | 1.5402 to 2.7032 | 0 | 1.540169 to 2.506286 | none |
| 19 | 35.91879 | -- | -- | 574.7006 | 2.5063 | 1.4350 to 2.5063 | 6 | 1.435039 to 1.511100, 1.628963 to 2.335301 | none |
| 20 | 35.91879 | -- | -- | 574.7006 | 2.3353 | 1.3610 to 1.5111, 1.6290 to 2.3353 | 9 | 1.361042 to 1.362966, 1.653503 to 2.090280 | 1.511100 to 1.628963 |
| 21 | 28.50876 | -- | -- | 456.1401 | 2.0903 | 1.2276 to 1.3630, 1.6535 to 2.0903 | 12 | 1.653503 to 1.815868 | 1.203199 to 1.227589, 1.362966 to 1.570382 |
| 22 | 25.39842 | -- | -- | 406.3747 | 1.8159 | 1.0887 to 1.2032, 1.5704 to 1.8159 | 15 | none | 0.994162 to 1.088730, 1.203199 to 1.410756, 1.477413 to 1.570382 |
| 23 | 20.15874 | -- | -- | -- | -- | 0.9130 to 0.9942, 1.4108 to 1.4774 | 21 | 1.423065 to 1.477413 | 0.994162 to 1.410756 |
| 24 | 35.91879 | -- | -- | 574.7006 | 2.4134 | 1.4231 to 2.4134 | 6 | 1.423065 to 1.466187, 1.614566 to 2.166172 | none |
| 25 | 32 | -- | -- | 512 | 2.1662 | 1.3119 to 1.4662, 1.6146 to 2.1662 | 10 | 1.630433 to 1.896633 | 1.303480 to 1.311949, 1.466187 to 1.614566 |
| 26 | 28.50876 | -- | -- | 406.3747 | 1.8966 | 1.1873 to 1.3035, 1.6304 to 1.8966 | 14 | none | 1.124845 to 1.187295, 1.303480 to 1.491251, 1.592153 to 1.630433 |
| 27 | 22.62742 | -- | -- | 362.0387 | 1.5922 | 1.0134 to 1.1248, 1.4913 to 1.5922 | 17 | none | 0.967039 to 1.013363, 1.124845 to 1.491251 |
| 28 | 17.95939 | -- | -- | 20.15874 | 0.9670 | 0.8809 to 0.9670 | 33 | none | 0.712619 to 0.880881 |
| 29 | 12.69921 | -- | -- | -- | -- | 0.6553 to 0.7126 | 37 | none | 0.387959 to 0.655341 |
| 30 | 8 | -- | -- | -- | -- | 0.3761 to 0.3880 | 44 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### The time-step check

The time-step check pairs a half-step record with a full-step record of the same PVT point, circuit, grid and measurement setup (`comparison_setup` in [`diagnostics/tuning_continuity.py`](diagnostics/tuning_continuity.py)). The six 2026-12-07 records were taken with a manifest and a bench fragment whose hashes differ from the current `testbench/` files, so none of them pairs with a new half-step run. Both records of the check were taken on 2026-12-26 with the current inputs and under the compact evidence form, at ff transistors, low resistors, −40 °C, 3.63 V: [`20261226-105531-f244c2a`](records/20261226-105531-f244c2a.md) at the manifest's step, 3.125 ps, and [`20261226-121218-f244c2a`](records/20261226-121218-f244c2a.md) at half of it, 1.5625 ps (`--tmax-scale 0.5`). The comparison includes the tuning results at both steps. [Time-step comparison](tuning/20261226-105531-f244c2a__vs__20261226-121218-f244c2a.md)

**The baseline.** For coverage the full-step record is a duplicate, the corner being held by `20261207-010915-d87033f`, and it reads as that record does: top frequency 3.6599 GHz at code 0, lowest frequency without a gap 1.0134 GHz at code 27, three gaps, 235 points passing the counting rule outside the ratings ([its reading](tuning/20261226-105531-f244c2a__ff_res_min_-40c_3.63v.md)). Point for point, `harness.cli compare` finds no change between the two records: over the 1472 matched points the largest absolute change is 0 % on `clk_freq`, `clk_sustained`, `clk_t_first`, `clk_t_last`, `clk_vdiff_amp` and both loop-tail currents. Their frozen inputs differ in form only: the DUT netlist is byte for byte the same, the 2026-12-07 fragment carried the two bias mirrors that the current one takes from `design/netlist/vco_bias_mirrors.spice` (PR #38), and the manifest's `dut` and `stress.devices` entries say so. The 2026-12-07 jobs went in at the harness's then default of four workers and without `set num_threads=1`; this one with the line, at `--batch-workers 8`: fleet job `klt-sim-9eadc66cf083`, 1273 s on an `m6i.4xlarge` after a 70 s capacity wait, every deck finished.

**What halving the step changes.** At both steps, 789 points pass the provisional counting rule inside the device ratings. Using the retained ngspice frequencies before rounding, the largest shift at a point is 1.3571 MHz (381 ppm). The largest shift in a frequency difference between adjacent points of one code is about 219 kHz, compared with the 129 kHz used to assign a slope sign. The top frequency rises from 3.659904 GHz to 3.661241 GHz, 1.337 MHz, and the lowest frequency reached without a gap from 1.013363 GHz to 1.013381 GHz. The inferred lock ranges and sign changes use the same current samples at both steps. The two readings give three gaps, with the widest at 267.3815 MHz and 267.3855 MHz and the one under the top at 19.2007 MHz and 19.1955 MHz. The same 235 additional points pass the counting rule outside the PDK ratings at both steps, and their worst excursions stand: at both steps the take-off pair's drains reach 3.6383 to 3.6384 V and their |Vds| 3.6331 V, and the take-off load resistors' substrate nodes 3.6383 to 3.6384 V, against the 3.63 V supply, which is also the rating, and the tail junctions are forward-biased by 0.396 and 0.395 mV. The excursion above the supply persists at half the step. The half-step job, `klt-sim-9e15c9931f0f`, launched after a 447 s capacity wait (five attempts) and ran 2397 s on an `m6i.4xlarge` with `environment.max_workers: 8`; every deck finished.

#### Fast-corner ring-down

A replay of four samples at both time steps measured the decay directly. The decks used the recorded switched-PMOS schematic, ff transistors, low resistors, −40 °C, 3.63 V, ngspice-47, the pinned open_pdks and one simulator thread. To reproduce, use `harness.runner.compose_deck` with the recorded code and current and add the following measurements after `let h_clk_sig = v(clk_0) - v(clk_2)`. The table gives half the measured peak-to-peak differential voltage, following the bench's amplitude convention. [Measurements from the eight replay logs](tuning/20261226-fast-corner-ring-down.tsv)

```spice
meas tran early pp h_clk_sig from=20n to=30n
meas tran late  pp h_clk_sig from=80n to=90n
```

| Load code | Set tail current (µA) | 3.125 ps, early → late | 1.5625 ps, early → late |
|---|---:|---:|---:|
| 6 | 45.25483 | 1.716 mV → 0.190 µV | 1.715 mV → 0.189 µV |
| 21 | 28.50876 | 1.533 mV → 0.195 µV | 1.537 mV → 0.195 µV |
| 28 | 17.95939 | 1.595 mV → 0.512 µV | 1.596 mV → 0.512 µV |
| 30 (control) | 8 | 36.15 mV → 36.15 mV | 36.15 mV → 36.15 mV |

All four samples set `clk_sustained=1` at both steps. Code 6 completes its sixth crossing by 22.67 ns, then loses about a factor of 9,000 in amplitude between the two windows. Codes 21 and 28 also ring down below 1 µV. The control retains its amplitude. Each decaying sample supplies the first of just two points on its code’s apparent initial rising range. Removing those endpoints leaves one sample per range, at 50.79683, 32 and 20.15874 µA respectively. A single sample establishes neither a rising slope nor a reversal there. The 789 count includes all three under DR-004’s rule. Establishing physically usable ranges requires sustained-amplitude evidence at the currents that define them.

### ss transistors, high resistors, −40 °C, 2.97 V

Record [`20261207-012202-4ace1cb`](records/20261207-012202-4ace1cb.md), 1472 points, 3672 s on the fleet.

- Top frequency on a lock range: **1.6458 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2268 GHz**, at load code 29.
- Gaps: 1.
  - From 0.1984 GHz (code 30) up to 0.2268 GHz (code 29): 28.3928 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Every code from 0 to 30 has a lock range; 1158 points sustain the oscillation, the most of the nine corners. The top is 1.6458 GHz at code 0 and 512 µA (the top-frequency bench: 1.6458 GHz at 512 µA). Cold, the slow process oscillates from lower currents than hot: 36 µA for code 0 and 32 µA for codes 1 to 4, 8 and 9. The minima lie between 17.96 µA (code 30) and 161 µA (codes 0 to 2), the maxima between 45.25 µA (code 30) and 512 µA (code 0). Codes 30 and 29 leave a gap of 28.4 MHz, from 0.1984 to 0.2268 GHz, so the lowest frequency reached without a gap from the top is 0.2268 GHz, code 29's minimum. The 38 points outside the ratings are codes 22 to 30 at their highest currents, the tail and take-off-tail junctions forward-biased by up to 2.1 mV; counting them leaves the gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 35.91879 | 161.2699 | 1.0935 | 512 | 1.6458 | 1.0935 to 1.6458 | 0 | 1.093478 to 1.593838 | none |
| 1 | 32 | 161.2699 | 1.0531 | 456.1401 | 1.5938 | 1.0531 to 1.5938 | 0 | 1.053147 to 1.539003 | none |
| 2 | 32 | 161.2699 | 1.0102 | 456.1401 | 1.5390 | 1.0102 to 1.5390 | 0 | 1.010170 to 1.477320 | none |
| 3 | 32 | 143.6751 | 0.9638 | 456.1401 | 1.4773 | 0.9638 to 1.4773 | 0 | 0.963770 to 1.430656 | none |
| 4 | 32 | 143.6751 | 0.9287 | 406.3747 | 1.4307 | 0.9287 to 1.4307 | 0 | 0.928651 to 1.357339 | none |
| 5 | 28.50876 | 143.6751 | 0.8741 | 406.3747 | 1.3573 | 0.8741 to 1.3573 | 0 | 0.874101 to 1.277744 | none |
| 6 | 28.50876 | 128 | 0.8148 | 362.0387 | 1.2777 | 0.8148 to 1.2777 | 0 | 0.814767 to 1.189524 | none |
| 7 | 25.39842 | 128 | 0.7510 | 322.5398 | 1.1895 | 0.7510 to 1.1895 | 0 | 0.980194 to 1.189524 | none |
| 8 | 32 | 143.6751 | 0.9802 | 456.1401 | 1.4851 | 0.9802 to 1.4851 | 0 | 0.980194 to 1.417164 | none |
| 9 | 32 | 143.6751 | 0.9280 | 406.3747 | 1.4172 | 0.9280 to 1.4172 | 0 | 0.928023 to 1.339821 | none |
| 10 | 28.50876 | 143.6751 | 0.8742 | 362.0387 | 1.3398 | 0.8742 to 1.3398 | 0 | 0.874220 to 1.255533 | none |
| 11 | 28.50876 | 128 | 0.8134 | 362.0387 | 1.2555 | 0.8134 to 1.2555 | 0 | 0.813431 to 1.191666 | none |
| 12 | 25.39842 | 128 | 0.7714 | 322.5398 | 1.1917 | 0.7714 to 1.1917 | 0 | 0.771413 to 1.094563 | none |
| 13 | 25.39842 | 114.035 | 0.7020 | 287.3503 | 1.0946 | 0.7020 to 1.0946 | 0 | 0.702003 to 0.990980 | none |
| 14 | 22.62742 | 101.5937 | 0.6283 | 256 | 0.9910 | 0.6283 to 0.9910 | 0 | 0.628261 to 0.880748 | none |
| 15 | 20.15874 | 90.50967 | 0.5485 | 228.0701 | 0.8807 | 0.5485 to 0.8807 | 0 | 0.834798 to 0.880748 | none |
| 16 | 28.50876 | 128 | 0.8348 | 362.0387 | 1.2591 | 0.8348 to 1.2591 | 0 | 0.834798 to 1.166671 | none |
| 17 | 25.39842 | 128 | 0.7725 | 322.5398 | 1.1667 | 0.7725 to 1.1667 | 0 | 0.772530 to 1.066897 | none |
| 18 | 22.62742 | 114.035 | 0.7018 | 287.3503 | 1.0669 | 0.7018 to 1.0669 | 0 | 0.701762 to 0.960123 | none |
| 19 | 22.62742 | 101.5937 | 0.6269 | 256 | 0.9601 | 0.6269 to 0.9601 | 0 | 0.626907 to 0.880310 | none |
| 20 | 20.15874 | 90.50967 | 0.5746 | 228.0701 | 0.8803 | 0.5746 to 0.8803 | 0 | 0.574647 to 0.760548 | none |
| 21 | 17.95939 | 80.63495 | 0.4895 | 203.1873 | 0.7605 | 0.4895 to 0.7605 | 0 | 0.489457 to 0.637303 | none |
| 22 | 14.25438 | 64 | 0.3996 | 161.2699 | 0.6373 | 0.3996 to 0.6373 | 1 | 0.399616 to 0.502986 | none |
| 23 | 10.07937 | 50.79683 | 0.3036 | 128 | 0.5030 | 0.3036 to 0.5030 | 2 | none | 0.502986 to 0.653030 |
| 24 | 22.62742 | 101.5937 | 0.6530 | 256 | 0.9607 | 0.6530 to 0.9607 | 0 | 0.653030 to 0.845337 | none |
| 25 | 20.15874 | 90.50967 | 0.5732 | 228.0701 | 0.8453 | 0.5732 to 0.8453 | 0 | 0.573207 to 0.727547 | none |
| 26 | 16 | 80.63495 | 0.4889 | 181.0193 | 0.7275 | 0.4889 to 0.7275 | 0 | 0.488860 to 0.610800 | none |
| 27 | 14.25438 | 64 | 0.3955 | 143.6751 | 0.6000 | 0.3955 to 0.6108 | 1 | 0.395462 to 0.523756 | none |
| 28 | 11.31371 | 50.79683 | 0.3306 | 12.69921 | 0.5238 | 0.3306 to 0.5238 | 2 | 0.330601 to 0.386696 | none |
| 29 | 8 | 35.91879 | 0.2268 | 80.63495 | 0.3595 | 0.2268 to 0.3867 | 10 | none | 0.198402 to 0.226795 |
| 30 | 8 | 17.95939 | 0.1172 | 45.25483 | 0.1984 | 0.1172 to 0.1984 | 22 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, low resistors, 125 °C, 3.63 V

Record [`20261207-012201-4ace1cb`](records/20261207-012201-4ace1cb.md), 1472 points, 3655 s on the fleet. [Corrected lock ranges](tuning/20261207-012201-4ace1cb__ff_res_min_125c_3.63v__lock-ranges.md).

- Top frequency on a lock range: **3.0352 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **1.0241 GHz**, at load code 21.
- Gaps: 5.
  - From 0.2537 GHz (code 30) up to 0.4538 GHz (code 29): 200.0977 MHz that no code reaches on a lock range.
  - From 0.4925 GHz (code 29) up to 0.6417 GHz (code 28): 149.2358 MHz that no code reaches on a lock range.
  - From 0.7000 GHz (code 28) up to 0.7321 GHz (code 23): 32.1671 MHz that no code reaches on a lock range.
  - From 0.8318 GHz (code 27) up to 0.8806 GHz (code 22): 48.7854 MHz that no code reaches on a lock range.
  - From 0.9947 GHz (code 26) up to 1.0241 GHz (code 21): 29.3545 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Every code from 0 to 30 has a lock range; 920 points sustain the oscillation, the fewest of the nine corners, because hot the fast process needs the most current to start: 114 µA for code 0. The top is 3.0352 GHz at code 0 and 2048 µA, the grid's last current, where the frequency has not stopped rising (the top-frequency bench: 3.0352 GHz at 2048 µA); the nominal frequency is inside the interval. The minima lie between 143.7 µA (codes 13 and 17) and 203.2 µA (codes 0 and 1), and codes 0 to 4 have no maximum inside the grid. This corner is the one where the ratings bite hardest: 297 oscillating points of codes 14 to 30, from 161 µA up, are outside them, the take-off outputs reaching 3.6369 V, 7 mV above the supply. Excluding those points leaves five gaps. The highest runs from 994.7115 MHz (code 26) to 1024.066 MHz (code 21). Starting at the top, the lowest reachable frequency is therefore 1.024066 GHz at code 21 and 71.83757 µA. Counted, the spans meet all the way down to 0.1946 GHz with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 114.035 | 203.1873 | 2.1261 | -- | -- | 2.1261 to 3.0352 | 0 | 2.126107 to 2.959319 | none |
| 1 | 101.5937 | 203.1873 | 2.0651 | -- | -- | 2.0651 to 2.9593 | 0 | 2.065110 to 2.879212 | none |
| 2 | 101.5937 | 181.0193 | 1.9999 | -- | -- | 1.9999 to 2.8792 | 0 | 1.999932 to 2.794529 | none |
| 3 | 101.5937 | 181.0193 | 1.9284 | -- | -- | 1.9284 to 2.7945 | 0 | 1.928354 to 2.725234 | none |
| 4 | 90.50967 | 181.0193 | 1.8737 | -- | -- | 1.8737 to 2.7252 | 0 | 1.873742 to 2.630164 | none |
| 5 | 90.50967 | 181.0193 | 1.7933 | 812.7493 | 2.6238 | 1.7933 to 2.6302 | 0 | 1.793344 to 2.527724 | none |
| 6 | 80.63495 | 161.2699 | 1.7071 | 812.7493 | 2.5261 | 1.7071 to 2.5277 | 0 | 1.707118 to 2.422670 | none |
| 7 | 80.63495 | 161.2699 | 1.6118 | 724.0773 | 2.4227 | 1.6118 to 2.4227 | 0 | 1.880617 to 2.422670 | none |
| 8 | 90.50967 | 181.0193 | 1.8806 | 812.7493 | 2.7145 | 1.8806 to 2.7210 | 0 | 1.880617 to 2.623825 | none |
| 9 | 90.50967 | 181.0193 | 1.8017 | 812.7493 | 2.6222 | 1.8017 to 2.6238 | 0 | 1.801697 to 2.523373 | none |
| 10 | 80.63495 | 161.2699 | 1.7163 | 724.0773 | 2.5234 | 1.7163 to 2.5234 | 0 | 1.716312 to 2.416767 | none |
| 11 | 71.83757 | 161.2699 | 1.6228 | 724.0773 | 2.4168 | 1.6228 to 2.4168 | 0 | 1.622824 to 2.328188 | none |
| 12 | 71.83757 | 161.2699 | 1.5519 | 645.0796 | 2.3282 | 1.5519 to 2.3282 | 0 | 1.551862 to 2.203567 | none |
| 13 | 64 | 143.6751 | 1.4452 | 574.7006 | 2.2036 | 1.4452 to 2.2036 | 0 | 1.549532 to 2.068506 | 1.438950 to 1.445240 |
| 14 | 57.01752 | -- | -- | 574.7006 | 2.0685 | 1.3291 to 1.4389, 1.5495 to 2.0685 | 4 | 1.558558 to 1.922209 | 1.319272 to 1.329080, 1.438950 to 1.549532 |
| 15 | 50.79683 | -- | -- | 512 | 1.9222 | 1.2189 to 1.3193, 1.5586 to 1.9222 | 8 | 1.567611 to 1.922209 | 1.319272 to 1.558558 |
| 16 | 71.83757 | 161.2699 | 1.5676 | 645.0796 | 2.3218 | 1.5676 to 2.3218 | 0 | 1.567611 to 2.194578 | none |
| 17 | 64 | 143.6751 | 1.4625 | 574.7006 | 2.1946 | 1.4625 to 2.1946 | 0 | 1.462510 to 1.470427, 1.570998 to 2.054793 | none |
| 18 | 57.01752 | -- | -- | 512 | 2.0548 | 1.3488 to 1.4704, 1.5710 to 2.0548 | 4 | 1.348818 to 1.351175, 1.578057 to 1.903018 | 1.470427 to 1.570998 |
| 19 | 50.79683 | -- | -- | 456.1401 | 1.9030 | 1.2399 to 1.3512, 1.5781 to 1.9030 | 8 | 1.239880 to 1.247898, 1.613010 to 1.773684 | 1.351175 to 1.578057 |
| 20 | 45.25483 | -- | -- | 456.1401 | 1.7737 | 1.1511 to 1.2479, 1.6130 to 1.7737 | 10 | none | 1.123272 to 1.151078, 1.247898 to 1.534828, 1.600087 to 1.613010 |
| 21 | 40.31747 | -- | -- | -- | -- | 1.0241 to 1.1233, 1.5348 to 1.6001 | 13 | none | 0.960224 to 1.024066, 1.123272 to 1.346813, 1.360945 to 1.534828 |
| 22 | 32 | -- | -- | -- | -- | 0.8806 to 0.9602, 1.3468 to 1.3609 | 24 | none | 0.797693 to 0.880588, 0.960224 to 1.346813 |
| 23 | 25.39842 | -- | -- | -- | -- | 0.7321 to 0.7977 | 31 | none | 0.797693 to 1.176887, 1.282846 to 1.627377 |
| 24 | 45.25483 | -- | -- | 406.3747 | 1.7533 | 1.1769 to 1.2828, 1.6274 to 1.7533 | 10 | none | 1.151684 to 1.176887, 1.282846 to 1.503466, 1.567471 to 1.627377 |
| 25 | 40.31747 | -- | -- | -- | -- | 1.0523 to 1.1517, 1.5035 to 1.5675 | 14 | none | 0.994711 to 1.052254, 1.151684 to 1.313860, 1.318369 to 1.503466 |
| 26 | 32 | -- | -- | -- | -- | 0.9112 to 0.9947, 1.3139 to 1.3184 | 26 | none | 0.831803 to 0.911179, 0.994711 to 1.313860 |
| 27 | 25.39842 | -- | -- | -- | -- | 0.7652 to 0.8318 | 31 | none | 0.699958 to 0.765200 |
| 28 | 20.15874 | -- | -- | -- | -- | 0.6417 to 0.7000 | 33 | none | 0.492504 to 0.641740 |
| 29 | 12.69921 | -- | -- | 14.25438 | 0.4925 | 0.4538 to 0.4925 | 37 | none | 0.253691 to 0.453789 |
| 30 | 8 | -- | -- | -- | -- | 0.2451 to 0.2537 | 44 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, typical resistors, 125 °C, 2.97 V

Record [`20261207-012200-4ace1cb`](records/20261207-012200-4ace1cb.md), 1472 points, 3078 s on the fleet.

- Top frequency on a lock range: **1.8097 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2232 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2182 GHz (code 30) up to 0.2232 GHz (code 29): 4.9724 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Every code from 0 to 30 has a lock range; 1041 points sustain the oscillation. The top is 1.8097 GHz at code 0, whose maximum lies at 1625 µA (the top-frequency bench: 1.8097 GHz at 1625 µA). The minima lie between 12.7 µA (code 30) and 161 µA (codes 0 to 3), the maxima between 35.9 µA (code 30) and 1625 µA (code 0). As at the two slow corners, codes 30 and 29 do not meet: code 30's span ends at 0.2182 GHz and code 29's begins at 0.2232 GHz, a gap of 5.0 MHz, so the lowest frequency reached without a gap from the top is 0.2232 GHz, code 29's minimum. The 3 points outside the ratings are code 30's from 1290 µA up, the tail junction forward-biased by up to 0.19 mV; counting them leaves the gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 71.83757 | 161.2699 | 1.3554 | 1625.499 | 1.8097 | 1.3554 to 1.8097 | 0 | 1.355378 to 1.747809 | none |
| 1 | 64 | 161.2699 | 1.3030 | 1290.159 | 1.7478 | 1.3030 to 1.7478 | 0 | 1.302950 to 1.682364 | none |
| 2 | 64 | 161.2699 | 1.2476 | 912.2803 | 1.6823 | 1.2476 to 1.6824 | 0 | 1.247602 to 1.616314 | none |
| 3 | 57.01752 | 161.2699 | 1.1898 | 512 | 1.6163 | 1.1898 to 1.6163 | 0 | 1.189831 to 1.565932 | none |
| 4 | 57.01752 | 143.6751 | 1.1465 | 456.1401 | 1.5659 | 1.1465 to 1.5659 | 0 | 1.146499 to 1.492591 | none |
| 5 | 57.01752 | 143.6751 | 1.0802 | 406.3747 | 1.4926 | 1.0802 to 1.4926 | 0 | 1.080199 to 1.414180 | none |
| 6 | 50.79683 | 128 | 1.0119 | 406.3747 | 1.4142 | 1.0119 to 1.4142 | 0 | 1.011855 to 1.332014 | none |
| 7 | 45.25483 | 128 | 0.9364 | 362.0387 | 1.3320 | 0.9364 to 1.3320 | 0 | 1.173649 to 1.332014 | none |
| 8 | 57.01752 | 143.6751 | 1.1736 | 456.1401 | 1.5844 | 1.1736 to 1.5844 | 0 | 1.173649 to 1.510940 | none |
| 9 | 57.01752 | 143.6751 | 1.1093 | 406.3747 | 1.5109 | 1.1093 to 1.5109 | 0 | 1.109278 to 1.432093 | none |
| 10 | 50.79683 | 143.6751 | 1.0435 | 406.3747 | 1.4321 | 1.0435 to 1.4321 | 0 | 1.043489 to 1.349785 | none |
| 11 | 45.25483 | 128 | 0.9698 | 362.0387 | 1.3498 | 0.9698 to 1.3498 | 0 | 0.969808 to 1.285749 | none |
| 12 | 45.25483 | 128 | 0.9198 | 322.5398 | 1.2857 | 0.9198 to 1.2857 | 0 | 0.919789 to 1.193818 | none |
| 13 | 40.31747 | 114.035 | 0.8390 | 287.3503 | 1.1938 | 0.8390 to 1.1938 | 0 | 0.839002 to 1.097337 | none |
| 14 | 35.91879 | 101.5937 | 0.7551 | 256 | 1.0973 | 0.7551 to 1.0973 | 0 | 0.755063 to 0.997212 | none |
| 15 | 32 | 90.50967 | 0.6671 | 228.0701 | 0.9972 | 0.6671 to 0.9972 | 0 | 0.954743 to 0.997212 | none |
| 16 | 45.25483 | 128 | 0.9547 | 322.5398 | 1.3044 | 0.9547 to 1.3044 | 0 | 0.954743 to 1.211693 | none |
| 17 | 40.31747 | 114.035 | 0.8769 | 287.3503 | 1.2117 | 0.8769 to 1.2117 | 0 | 0.876865 to 1.115530 | none |
| 18 | 35.91879 | 101.5937 | 0.7956 | 287.3503 | 1.1155 | 0.7956 to 1.1155 | 0 | 0.795589 to 1.014999 | none |
| 19 | 32 | 90.50967 | 0.7094 | 256 | 1.0150 | 0.7094 to 1.0150 | 0 | 0.709440 to 0.938655 | none |
| 20 | 28.50876 | 80.63495 | 0.6491 | 228.0701 | 0.9387 | 0.6491 to 0.9387 | 0 | 0.649074 to 0.829332 | none |
| 21 | 25.39842 | 71.83757 | 0.5538 | 181.0193 | 0.8293 | 0.5538 to 0.8293 | 0 | 0.553769 to 0.715350 | none |
| 22 | 20.15874 | 57.01752 | 0.4570 | 161.2699 | 0.7154 | 0.4570 to 0.7154 | 0 | 0.456990 to 0.593092 | none |
| 23 | 14.25438 | 45.25483 | 0.3553 | 128 | 0.5931 | 0.3553 to 0.5931 | 0 | none | 0.593092 to 0.692033 |
| 24 | 32 | 90.50967 | 0.6920 | 228.0701 | 0.9581 | 0.6920 to 0.9581 | 0 | 0.692033 to 0.848456 | none |
| 25 | 25.39842 | 71.83757 | 0.6016 | 203.1873 | 0.8485 | 0.6015 to 0.8485 | 0 | 0.601531 to 0.735497 | none |
| 26 | 20.15874 | 64 | 0.5024 | 161.2699 | 0.7355 | 0.5024 to 0.7355 | 0 | 0.502446 to 0.614194 | none |
| 27 | 16 | 50.79683 | 0.4015 | 128 | 0.6142 | 0.4015 to 0.6142 | 0 | 0.401512 to 0.518287 | none |
| 28 | 12.69921 | 40.31747 | 0.3297 | 114.035 | 0.5183 | 0.3297 to 0.5183 | 0 | 0.329684 to 0.379435 | none |
| 29 | 8.979696 | 25.39842 | 0.2232 | 71.83757 | 0.3794 | 0.2232 to 0.3794 | 0 | none | 0.218212 to 0.223185 |
| 30 | 8 | 12.69921 | 0.1127 | 35.91879 | 0.2182 | 0.1127 to 0.2182 | 3 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, typical resistors, −40 °C, 2.97 V

Record [`20261226-160625-8f35a9e`](records/20261226-160625-8f35a9e.md), 1472 points, 1453 s on the fleet.

- Top frequency on a lock range: **2.2401 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.3026 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2838 GHz (code 30) up to 0.3026 GHz (code 29): 18.7884 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1107 points pass the provisional crossing and amplitude rule. The top is 2.2401 GHz at code 0 and 645 µA (the top-frequency bench: 2.2401 GHz at 645 µA). The minima lie between 20.2 µA (code 30) and 181 µA (code 0), the maxima lie between 57 µA (code 30) and 645 µA (code 0). The spans break once, so the lowest frequency reached without a gap from the top is 0.3026 GHz, at code 29 and 40.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 13.11 % under it. The 20 points outside the ratings are codes 29 and 30, from 228 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.43 mV; the take-off tail devices' junctions are forward-biased by up to 0.368 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 45.25483 | 181.0193 | 1.4581 | 645.0796 | 2.2401 | 1.4581 to 2.2401 | 0 | 1.458098 to 2.179627 | none |
| 1 | 40.31747 | 161.2699 | 1.4121 | 574.7006 | 2.1796 | 1.4121 to 2.1796 | 0 | 1.412102 to 2.112977 | none |
| 2 | 40.31747 | 161.2699 | 1.3609 | 574.7006 | 2.1130 | 1.3609 to 2.1130 | 0 | 1.360920 to 2.039628 | none |
| 3 | 40.31747 | 161.2699 | 1.3044 | 574.7006 | 2.0396 | 1.3044 to 2.0396 | 0 | 1.304368 to 1.985999 | none |
| 4 | 40.31747 | 161.2699 | 1.2643 | 512 | 1.9860 | 1.2643 to 1.9860 | 0 | 1.264339 to 1.901692 | none |
| 5 | 35.91879 | 161.2699 | 1.1992 | 512 | 1.9017 | 1.1992 to 1.9017 | 0 | 1.199202 to 1.808486 | none |
| 6 | 35.91879 | 143.6751 | 1.1283 | 456.1401 | 1.8085 | 1.1283 to 1.8085 | 0 | 1.128289 to 1.703630 | none |
| 7 | 32 | 143.6751 | 1.0481 | 456.1401 | 1.7036 | 1.0481 to 1.7036 | 0 | 1.309586 to 1.703630 | none |
| 8 | 40.31747 | 161.2699 | 1.3096 | 512 | 2.0339 | 1.3096 to 2.0339 | 0 | 1.309586 to 1.953553 | none |
| 9 | 35.91879 | 161.2699 | 1.2483 | 512 | 1.9536 | 1.2483 to 1.9536 | 0 | 1.248290 to 1.861332 | none |
| 10 | 35.91879 | 161.2699 | 1.1828 | 456.1401 | 1.8612 | 1.1828 to 1.8613 | 0 | 1.182847 to 1.762530 | none |
| 11 | 32 | 143.6751 | 1.1078 | 456.1401 | 1.7625 | 1.1078 to 1.7625 | 0 | 1.107798 to 1.684104 | none |
| 12 | 32 | 143.6751 | 1.0557 | 406.3747 | 1.6841 | 1.0557 to 1.6841 | 0 | 1.055685 to 1.561706 | none |
| 13 | 28.50876 | 128 | 0.9703 | 406.3747 | 1.5617 | 0.9703 to 1.5617 | 0 | 0.970277 to 1.429666 | none |
| 14 | 28.50876 | 114.035 | 0.8787 | 362.0387 | 1.4297 | 0.8787 to 1.4297 | 0 | 0.878713 to 1.285625 | none |
| 15 | 25.39842 | 101.5937 | 0.7778 | 287.3503 | 1.2856 | 0.7778 to 1.2856 | 0 | 1.116394 to 1.285625 | none |
| 16 | 32 | 143.6751 | 1.1164 | 456.1401 | 1.7444 | 1.1164 to 1.7444 | 0 | 1.116394 to 1.628322 | none |
| 17 | 32 | 143.6751 | 1.0384 | 406.3747 | 1.6283 | 1.0384 to 1.6283 | 0 | 1.038364 to 1.499889 | none |
| 18 | 28.50876 | 128 | 0.9483 | 362.0387 | 1.4999 | 0.9483 to 1.4999 | 0 | 0.948343 to 1.360157 | none |
| 19 | 25.39842 | 114.035 | 0.8525 | 322.5398 | 1.3602 | 0.8525 to 1.3602 | 0 | 0.852528 to 1.254933 | none |
| 20 | 25.39842 | 101.5937 | 0.7873 | 287.3503 | 1.2549 | 0.7873 to 1.2549 | 0 | 0.787311 to 1.096820 | none |
| 21 | 20.15874 | 90.50967 | 0.6758 | 256 | 1.0968 | 0.6758 to 1.0968 | 0 | 0.675759 to 0.930918 | none |
| 22 | 17.95939 | 80.63495 | 0.5596 | 203.1873 | 0.9309 | 0.5596 to 0.9309 | 0 | 0.559619 to 0.751688 | none |
| 23 | 14.25438 | 57.01752 | 0.4332 | 161.2699 | 0.7517 | 0.4332 to 0.7517 | 0 | none | 0.751688 to 0.864642 |
| 24 | 25.39842 | 114.035 | 0.8646 | 322.5398 | 1.3259 | 0.8646 to 1.3259 | 0 | 0.864642 to 1.171074 | none |
| 25 | 22.62742 | 101.5937 | 0.7604 | 256 | 1.1711 | 0.7604 to 1.1711 | 0 | 0.760440 to 1.011279 | none |
| 26 | 20.15874 | 90.50967 | 0.6496 | 228.0701 | 1.0113 | 0.6496 to 1.0113 | 0 | 0.649559 to 0.837912 | none |
| 27 | 16 | 71.83757 | 0.5257 | 181.0193 | 0.8379 | 0.5257 to 0.8379 | 0 | 0.525664 to 0.703769 | none |
| 28 | 14.25438 | 57.01752 | 0.4404 | 143.6751 | 0.7038 | 0.4404 to 0.7038 | 0 | 0.440448 to 0.508687 | none |
| 29 | 8.979696 | 40.31747 | 0.3026 | 101.5937 | 0.5087 | 0.3026 to 0.5087 | 3 | none | 0.283787 to 0.302576 |
| 30 | 8 | 20.15874 | 0.1564 | 57.01752 | 0.2838 | 0.1564 to 0.2838 | 17 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, typical resistors, −40 °C, 3.30 V

Record [`20261226-163043-8f35a9e`](records/20261226-163043-8f35a9e.md), 1472 points, 1560 s on the fleet.

- Top frequency on a lock range: **2.5227 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1803 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1092 points pass the provisional crossing and amplitude rule. The top is 2.5227 GHz at code 0 and 724 µA (the top-frequency bench: 2.5174 GHz at 813 µA). The minima lie between 22.6 µA (code 30) and 161 µA (codes 0 to 6, 8 to 11 and 16), the maxima lie between 71.8 µA (code 30) and 724 µA (codes 0 and 1). There is no gap: the codes' spans meet down to 0.1803 GHz, at code 30 and 22.6 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 2.15 % under it. The 13 points outside the ratings are code 30, from 362 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.26 mV; the take-off tail devices' junctions are forward-biased by up to 0.281 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 45.25483 | 161.2699 | 1.5599 | 724.0773 | 2.5227 | 1.5599 to 2.5227 | 0 | 1.559889 to 2.461559 | none |
| 1 | 45.25483 | 161.2699 | 1.5167 | 724.0773 | 2.4616 | 1.5167 to 2.4616 | 0 | 1.516685 to 2.396439 | none |
| 2 | 40.31747 | 161.2699 | 1.4686 | 645.0796 | 2.3964 | 1.4686 to 2.3964 | 0 | 1.468602 to 2.324064 | none |
| 3 | 40.31747 | 161.2699 | 1.4149 | 645.0796 | 2.3241 | 1.4149 to 2.3241 | 0 | 1.414887 to 2.267050 | none |
| 4 | 40.31747 | 161.2699 | 1.3752 | 645.0796 | 2.2671 | 1.3752 to 2.2671 | 0 | 1.375178 to 2.180575 | none |
| 5 | 35.91879 | 161.2699 | 1.3103 | 574.7006 | 2.1806 | 1.3103 to 2.1806 | 0 | 1.310311 to 2.087148 | none |
| 6 | 35.91879 | 161.2699 | 1.2384 | 574.7006 | 2.0871 | 1.2384 to 2.0871 | 0 | 1.238406 to 1.981115 | none |
| 7 | 35.91879 | 143.6751 | 1.1598 | 512 | 1.9811 | 1.1598 to 1.9811 | 0 | 1.420072 to 1.981115 | none |
| 8 | 40.31747 | 161.2699 | 1.4201 | 645.0796 | 2.3193 | 1.4201 to 2.3193 | 0 | 1.420072 to 2.235538 | none |
| 9 | 40.31747 | 161.2699 | 1.3604 | 645.0796 | 2.2355 | 1.3604 to 2.2355 | 0 | 1.360448 to 2.146307 | none |
| 10 | 35.91879 | 161.2699 | 1.2940 | 574.7006 | 2.1463 | 1.2940 to 2.1463 | 0 | 1.293953 to 2.043822 | none |
| 11 | 35.91879 | 161.2699 | 1.2209 | 574.7006 | 2.0438 | 1.2209 to 2.0438 | 0 | 1.220924 to 1.963824 | none |
| 12 | 32 | 143.6751 | 1.1670 | 512 | 1.9638 | 1.1670 to 1.9638 | 0 | 1.166978 to 1.836789 | none |
| 13 | 32 | 143.6751 | 1.0774 | 456.1401 | 1.8368 | 1.0774 to 1.8368 | 0 | 1.077445 to 1.695456 | none |
| 14 | 28.50876 | 128 | 0.9797 | 456.1401 | 1.6955 | 0.9797 to 1.6955 | 0 | 0.979670 to 1.536539 | none |
| 15 | 25.39842 | 114.035 | 0.8720 | 406.3747 | 1.5365 | 0.8720 to 1.5365 | 0 | 1.230136 to 1.536539 | none |
| 16 | 35.91879 | 161.2699 | 1.2301 | 512 | 2.0288 | 1.2301 to 2.0288 | 0 | 1.230136 to 1.910094 | none |
| 17 | 32 | 143.6751 | 1.1478 | 512 | 1.9101 | 1.1478 to 1.9101 | 0 | 1.147827 to 1.774886 | none |
| 18 | 32 | 143.6751 | 1.0584 | 456.1401 | 1.7749 | 1.0584 to 1.7749 | 0 | 1.058428 to 1.622214 | none |
| 19 | 28.50876 | 128 | 0.9562 | 406.3747 | 1.6222 | 0.9562 to 1.6222 | 0 | 0.956241 to 1.498993 | none |
| 20 | 25.39842 | 114.035 | 0.8829 | 362.0387 | 1.4990 | 0.8829 to 1.4990 | 0 | 0.882876 to 1.317658 | none |
| 21 | 22.62742 | 101.5937 | 0.7632 | 322.5398 | 1.3177 | 0.7632 to 1.3177 | 0 | 0.763173 to 1.123996 | none |
| 22 | 20.15874 | 90.50967 | 0.6352 | 256 | 1.1240 | 0.6352 to 1.1240 | 0 | 0.635211 to 0.913706 | none |
| 23 | 14.25438 | 64 | 0.4937 | 203.1873 | 0.9137 | 0.4937 to 0.9137 | 0 | none | 0.913706 to 0.969626 |
| 24 | 28.50876 | 128 | 0.9696 | 406.3747 | 1.5819 | 0.9696 to 1.5819 | 0 | 0.969626 to 1.403982 | none |
| 25 | 25.39842 | 114.035 | 0.8584 | 322.5398 | 1.4039 | 0.8584 to 1.4040 | 0 | 0.858427 to 1.219957 | none |
| 26 | 22.62742 | 101.5937 | 0.7378 | 287.3503 | 1.2200 | 0.7378 to 1.2200 | 0 | 0.737790 to 1.016419 | none |
| 27 | 17.95939 | 80.63495 | 0.6008 | 228.0701 | 1.0164 | 0.6008 to 1.0164 | 0 | 0.600797 to 0.851473 | none |
| 28 | 14.25438 | 64 | 0.5035 | 203.1873 | 0.8515 | 0.5035 to 0.8515 | 0 | 0.503540 to 0.619351 | none |
| 29 | 10.07937 | 45.25483 | 0.3471 | 128 | 0.6194 | 0.3471 to 0.6194 | 0 | 0.347100 to 0.349282 | none |
| 30 | 8 | 22.62742 | 0.1803 | 71.83757 | 0.3493 | 0.1803 to 0.3493 | 13 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, typical resistors, 25 °C, 3.63 V

Record [`20261226-171826-8f35a9e`](records/20261226-171826-8f35a9e.md), 1472 points, 2019 s on the fleet.

- Top frequency on a lock range: **2.5623 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.8530 GHz**, at load code 26.
- Gaps: 3.
  - From 0.4980 GHz (code 29) up to 0.6294 GHz (code 23): 131.4578 MHz that no code reaches on a lock range.
  - From 0.6922 GHz (code 23) up to 0.7346 GHz (code 27): 42.3596 MHz that no code reaches on a lock range.
  - From 0.8469 GHz (code 22) up to 0.8530 GHz (code 26): 6.1096 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 1036 points pass the provisional crossing and amplitude rule. The top is 2.5623 GHz at code 0 and 813 µA (the top-frequency bench: 2.5623 GHz at 813 µA). The minima lie at 161 µA (codes 0 to 6, 8 to 11 and 16), the maxima lie between 18 µA (code 28) and 813 µA (codes 0 and 1). Codes 7, 12 to 15 and 17 to 29 have no minimum inside the grid. Codes 21 to 23, 26, 27 and 29 have no maximum inside the grid. The spans break 3 times, so the lowest frequency reached without a gap from the top is 0.8530 GHz, at code 26 and 45.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 0.61 % under it. The 354 points outside the ratings are codes 7, 12 to 15 and 17 to 30, from 8.98 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.54 mV; the take-off pair's drains, the `clk` outputs, reach 3.6407 V, 0.0107 V above the 3.63 V supply, and their |Vds| reaches 3.6347 V; the worst excursions: xr3_vsub 3.6407 V, xr4_vsub 3.6407 V; counting them, the lowest frequency reached without a gap from the top is 0.1758 GHz, at code 30 and 22.6 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 161.2699 | 1.6551 | 812.7493 | 2.5623 | 1.6551 to 2.5623 | 0 | 1.655140 to 2.499628 | none |
| 1 | 57.01752 | 161.2699 | 1.6097 | 812.7493 | 2.4996 | 1.6097 to 2.4996 | 0 | 1.609694 to 2.433012 | none |
| 2 | 57.01752 | 161.2699 | 1.5596 | 724.0773 | 2.4330 | 1.5596 to 2.4330 | 0 | 1.559575 to 2.360177 | none |
| 3 | 50.79683 | 161.2699 | 1.5040 | 724.0773 | 2.3602 | 1.5040 to 2.3602 | 0 | 1.504035 to 2.300561 | none |
| 4 | 50.79683 | 161.2699 | 1.4612 | 724.0773 | 2.3006 | 1.4612 to 2.3006 | 0 | 1.461162 to 2.215757 | none |
| 5 | 50.79683 | 161.2699 | 1.3943 | 645.0796 | 2.2158 | 1.3943 to 2.2158 | 0 | 1.394271 to 2.123967 | none |
| 6 | 45.25483 | 161.2699 | 1.3195 | 645.0796 | 2.1240 | 1.3195 to 2.1240 | 0 | 1.319522 to 2.022129 | none |
| 7 | 45.25483 | -- | -- | 574.7006 | 2.0221 | 1.2399 to 2.0221 | 2 | 1.499245 to 2.022129 | none |
| 8 | 50.79683 | 161.2699 | 1.4992 | 724.0773 | 2.3418 | 1.4992 to 2.3418 | 0 | 1.499245 to 2.258032 | none |
| 9 | 50.79683 | 161.2699 | 1.4368 | 645.0796 | 2.2580 | 1.4368 to 2.2580 | 0 | 1.436817 to 2.169345 | none |
| 10 | 50.79683 | 161.2699 | 1.3671 | 645.0796 | 2.1693 | 1.3671 to 2.1693 | 0 | 1.367131 to 2.067885 | none |
| 11 | 45.25483 | 161.2699 | 1.2895 | 574.7006 | 2.0678 | 1.2895 to 2.0679 | 0 | 1.289530 to 1.986242 | none |
| 12 | 45.25483 | -- | -- | 574.7006 | 1.9862 | 1.2324 to 1.9862 | 3 | 1.232375 to 1.306118, 1.354314 to 1.865141 | none |
| 13 | 40.31747 | -- | -- | 512 | 1.8651 | 1.1685 to 1.3061, 1.3543 to 1.8651 | 7 | 1.168465 to 1.205205, 1.382712 to 1.729324 | 1.306118 to 1.354314 |
| 14 | 35.91879 | -- | -- | 456.1401 | 1.7293 | 1.0910 to 1.2052, 1.3827 to 1.7293 | 10 | 1.091018 to 1.097431, 1.382712 to 1.580210 | 1.205205 to 1.329987 |
| 15 | 32 | -- | -- | 406.3747 | 1.5802 | 1.0037 to 1.0974, 1.3300 to 1.5802 | 12 | 1.329987 to 1.580210 | 1.097431 to 1.285540 |
| 16 | 45.25483 | 161.2699 | 1.2855 | 574.7006 | 2.0371 | 1.2855 to 2.0371 | 0 | 1.285540 to 1.915897 | none |
| 17 | 40.31747 | -- | -- | 512 | 1.9159 | 1.2178 to 1.9159 | 5 | 1.217754 to 1.265041, 1.344304 to 1.784271 | none |
| 18 | 35.91879 | -- | -- | 512 | 1.7843 | 1.1446 to 1.2650, 1.3443 to 1.7843 | 8 | 1.144553 to 1.173221, 1.370902 to 1.637327 | 1.265041 to 1.344304 |
| 19 | 35.91879 | -- | -- | 456.1401 | 1.6373 | 1.0640 to 1.1732, 1.3709 to 1.6373 | 11 | 1.063986 to 1.105567, 1.414865 to 1.513673 | 1.173221 to 1.370902 |
| 20 | 32 | -- | -- | 406.3747 | 1.5137 | 0.9944 to 1.1056, 1.4149 to 1.5137 | 13 | none | 0.982138 to 0.994384, 1.105567 to 1.268220, 1.338483 to 1.414865 |
| 21 | 28.50876 | -- | -- | -- | -- | 0.8905 to 0.9821, 1.2682 to 1.3385 | 16 | none | 0.846901 to 0.890471, 0.982138 to 1.268220 |
| 22 | 22.62742 | -- | -- | -- | -- | 0.7657 to 0.8469 | 31 | none | 0.692196 to 0.765660 |
| 23 | 17.95939 | -- | -- | -- | -- | 0.6294 to 0.6922 | 34 | none | 0.692196 to 1.058304, 1.165631 to 1.374679 |
| 24 | 32 | -- | -- | 406.3747 | 1.5761 | 1.0583 to 1.1656, 1.3747 to 1.5761 | 11 | 1.374679 to 1.405893 | 1.055519 to 1.058304, 1.165631 to 1.327985 |
| 25 | 28.50876 | -- | -- | 362.0387 | 1.4059 | 0.9644 to 1.0555, 1.3280 to 1.4059 | 14 | none | 0.943644 to 0.964384, 1.055519 to 1.148964, 1.163511 to 1.327985 |
| 26 | 25.39842 | -- | -- | -- | -- | 0.8530 to 0.9436, 1.1490 to 1.1635 | 25 | none | 0.797117 to 0.853010, 0.943644 to 1.148964 |
| 27 | 20.15874 | -- | -- | -- | -- | 0.7346 to 0.7971 | 33 | none | 0.677750 to 0.734555 |
| 28 | 16 | -- | -- | 17.95939 | 0.6778 | 0.6305 to 0.6778 | 35 | none | 0.497970 to 0.630460 |
| 29 | 11.31371 | -- | -- | -- | -- | 0.4607 to 0.4980 | 39 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 45 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, typical resistors, −40 °C, 3.63 V

Record [`20261226-184751-9cf335f`](records/20261226-184751-9cf335f.md), 1472 points, 1971 s on the fleet.

- Top frequency on a lock range: **2.7720 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.9496 GHz**, at load code 26.
- Gaps: 3.
  - From 0.5819 GHz (code 29) up to 0.6980 GHz (code 23): 116.1410 MHz that no code reaches on a lock range.
  - From 0.7836 GHz (code 28) up to 0.8173 GHz (code 27): 33.7083 MHz that no code reaches on a lock range.
  - From 0.9268 GHz (code 22) up to 0.9496 GHz (code 26): 22.7686 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 1081 points pass the provisional crossing and amplitude rule. The top is 2.7720 GHz at code 0 and 813 µA (the top-frequency bench: 2.7720 GHz at 813 µA). The minima lie between 128 µA (code 0) and 161 µA (codes 3 to 6, 8 to 11 and 16), the maxima lie between 20.2 µA (code 27) and 813 µA (codes 0 and 1). Codes 7, 12 to 15 and 17 to 29 have no minimum inside the grid. Codes 22, 23, 28 and 29 have no maximum inside the grid. The spans break 3 times, so the lowest frequency reached without a gap from the top is 0.9496 GHz, at code 26 and 40.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 311 points outside the ratings are codes 7, 12 to 15 and 17 to 30, from 8.98 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.1 mV; the take-off tail devices' junctions are forward-biased by up to 0.136 mV; the take-off pair's drains, the `clk` outputs, reach 3.6414 V, 0.0114 V above the 3.63 V supply, and their |Vds| reaches 3.6368 V; the worst excursions: xr3_vsub 3.6414 V, xr4_vsub 3.6414 V; counting them, the lowest frequency reached without a gap from the top is 0.2022 GHz, at code 30 and 25.4 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 45.25483 | 128 | 1.6387 | 812.7493 | 2.7720 | 1.6387 to 2.7720 | 0 | 1.638745 to 2.713027 | none |
| 1 | 45.25483 | 143.6751 | 1.5995 | 812.7493 | 2.7130 | 1.5995 to 2.7130 | 0 | 1.599526 to 2.647352 | none |
| 2 | 40.31747 | 143.6751 | 1.5551 | 724.0773 | 2.6474 | 1.5551 to 2.6474 | 0 | 1.555133 to 2.578001 | none |
| 3 | 40.31747 | 161.2699 | 1.5043 | 724.0773 | 2.5780 | 1.5043 to 2.5780 | 0 | 1.504310 to 2.520169 | none |
| 4 | 40.31747 | 161.2699 | 1.4651 | 724.0773 | 2.5202 | 1.4651 to 2.5202 | 0 | 1.465099 to 2.431864 | none |
| 5 | 40.31747 | 161.2699 | 1.4024 | 724.0773 | 2.4319 | 1.4024 to 2.4319 | 0 | 1.402360 to 2.337002 | none |
| 6 | 35.91879 | 161.2699 | 1.3313 | 645.0796 | 2.3370 | 1.3313 to 2.3370 | 0 | 1.331306 to 2.230043 | none |
| 7 | 35.91879 | -- | -- | 645.0796 | 2.2300 | 1.2540 to 2.2300 | 1 | 1.509734 to 2.230043 | none |
| 8 | 40.31747 | 161.2699 | 1.5097 | 724.0773 | 2.5738 | 1.5097 to 2.5738 | 0 | 1.509734 to 2.491477 | none |
| 9 | 40.31747 | 161.2699 | 1.4527 | 724.0773 | 2.4915 | 1.4527 to 2.4915 | 0 | 1.452706 to 2.398184 | none |
| 10 | 40.31747 | 161.2699 | 1.3882 | 645.0796 | 2.3982 | 1.3882 to 2.3982 | 0 | 1.388189 to 2.299054 | none |
| 11 | 35.91879 | 161.2699 | 1.3153 | 645.0796 | 2.2991 | 1.3153 to 2.2991 | 0 | 1.315268 to 2.212286 | none |
| 12 | 35.91879 | -- | -- | 645.0796 | 2.2123 | 1.2615 to 2.2123 | 1 | 1.261506 to 2.088118 | none |
| 13 | 32 | -- | -- | 574.7006 | 2.0881 | 1.1994 to 2.0881 | 6 | 1.199413 to 1.269106, 1.361241 to 1.943709 | none |
| 14 | 32 | -- | -- | 512 | 1.9437 | 1.1238 to 1.2691, 1.3612 to 1.9437 | 9 | 1.123772 to 1.173003, 1.361241 to 1.778163 | 1.269106 to 1.306653 |
| 15 | 28.50876 | -- | -- | 456.1401 | 1.7782 | 1.0376 to 1.1730, 1.3067 to 1.7782 | 11 | 1.324434 to 1.778163 | 1.173003 to 1.306653 |
| 16 | 35.91879 | 161.2699 | 1.3244 | 645.0796 | 2.2868 | 1.3244 to 2.2868 | 0 | 1.324434 to 2.165749 | none |
| 17 | 35.91879 | -- | -- | 574.7006 | 2.1657 | 1.2517 to 2.1657 | 3 | 1.251717 to 2.025658 | none |
| 18 | 32 | -- | -- | 574.7006 | 2.0257 | 1.1910 to 2.0257 | 7 | 1.191048 to 1.247291, 1.360493 to 1.867577 | none |
| 19 | 28.50876 | -- | -- | 512 | 1.8676 | 1.1140 to 1.2473, 1.3605 to 1.8676 | 10 | 1.113977 to 1.181140, 1.360493 to 1.731324 | 1.247291 to 1.321421 |
| 20 | 28.50876 | -- | -- | 456.1401 | 1.7313 | 1.0638 to 1.1811, 1.3214 to 1.7313 | 12 | 1.352426 to 1.529432 | 1.063470 to 1.063785, 1.181140 to 1.321421 |
| 21 | 25.39842 | -- | -- | 406.3747 | 1.5294 | 0.9640 to 1.0635, 1.3524 to 1.5294 | 15 | none | 0.926844 to 0.964028, 1.063470 to 1.232972, 1.314458 to 1.352426 |
| 22 | 20.15874 | -- | -- | -- | -- | 0.8396 to 0.9268, 1.2330 to 1.3145 | 18 | none | 0.760406 to 0.839637, 0.926844 to 1.232972 |
| 23 | 16 | -- | -- | -- | -- | 0.6980 to 0.7604 | 35 | none | 0.760406 to 1.126018, 1.266955 to 1.378575 |
| 24 | 28.50876 | -- | -- | 456.1401 | 1.8285 | 1.1260 to 1.2670, 1.3786 to 1.8285 | 10 | 1.126018 to 1.156293, 1.378575 to 1.638561 | 1.266955 to 1.321504 |
| 25 | 25.39842 | -- | -- | 406.3747 | 1.6386 | 1.0379 to 1.1563, 1.3215 to 1.6386 | 12 | 1.037885 to 1.044644, 1.336667 to 1.424821 | 1.156293 to 1.321504 |
| 26 | 22.62742 | -- | -- | 362.0387 | 1.4248 | 0.9496 to 1.0446, 1.3367 to 1.4248 | 16 | none | 0.893687 to 0.949612, 1.044644 to 1.116545, 1.133121 to 1.336667 |
| 27 | 17.95939 | -- | -- | 20.15874 | 0.8937 | 0.8173 to 0.8937, 1.1165 to 1.1331 | 26 | none | 0.783608 to 0.817316, 0.893687 to 1.116545 |
| 28 | 16 | -- | -- | -- | -- | 0.7146 to 0.7836 | 35 | none | 0.581878 to 0.714589 |
| 29 | 11.31371 | -- | -- | -- | -- | 0.5377 to 0.5819 | 39 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 45 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, typical resistors, 25 °C, 2.97 V

Record [`20261226-192158-9cf335f`](records/20261226-192158-9cf335f.md), 1472 points, 1375 s on the fleet.

- Top frequency on a lock range: **2.0408 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2641 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2490 GHz (code 30) up to 0.2641 GHz (code 29): 15.1037 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1074 points pass the provisional crossing and amplitude rule. The top is 2.0408 GHz at code 0 and 575 µA (the top-frequency bench: 2.0408 GHz at 645 µA). The minima lie between 16 µA (code 30) and 181 µA (codes 0 and 1), the maxima lie between 45.3 µA (code 30) and 575 µA (codes 0 to 2). The spans break once, so the lowest frequency reached without a gap from the top is 0.2641 GHz, at code 29 and 32 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 20.84 % under it. The 12 points outside the ratings are code 30, from 406 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.857 mV; the take-off tail devices' junctions are forward-biased by up to 0.219 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 181.0193 | 1.4377 | 574.7006 | 2.0408 | 1.4377 to 2.0408 | 0 | 1.437741 to 1.978834 | none |
| 1 | 50.79683 | 181.0193 | 1.3869 | 574.7006 | 1.9788 | 1.3869 to 1.9788 | 0 | 1.386939 to 1.911807 | none |
| 2 | 50.79683 | 161.2699 | 1.3319 | 574.7006 | 1.9118 | 1.3319 to 1.9118 | 0 | 1.331929 to 1.840373 | none |
| 3 | 50.79683 | 161.2699 | 1.2708 | 512 | 1.8404 | 1.2708 to 1.8404 | 0 | 1.270819 to 1.785460 | none |
| 4 | 45.25483 | 161.2699 | 1.2274 | 512 | 1.7855 | 1.2274 to 1.7855 | 0 | 1.227378 to 1.703261 | none |
| 5 | 45.25483 | 161.2699 | 1.1595 | 456.1401 | 1.7033 | 1.1595 to 1.7033 | 0 | 1.159485 to 1.612349 | none |
| 6 | 40.31747 | 143.6751 | 1.0848 | 406.3747 | 1.6123 | 1.0848 to 1.6123 | 0 | 1.084755 to 1.515332 | none |
| 7 | 40.31747 | 143.6751 | 1.0052 | 406.3747 | 1.5153 | 1.0052 to 1.5153 | 0 | 1.267275 to 1.515332 | none |
| 8 | 45.25483 | 161.2699 | 1.2673 | 512 | 1.8223 | 1.2673 to 1.8223 | 0 | 1.267275 to 1.740930 | none |
| 9 | 45.25483 | 161.2699 | 1.2021 | 456.1401 | 1.7409 | 1.2021 to 1.7409 | 0 | 1.202077 to 1.651480 | none |
| 10 | 40.31747 | 143.6751 | 1.1326 | 456.1401 | 1.6515 | 1.1326 to 1.6515 | 0 | 1.132581 to 1.556271 | none |
| 11 | 40.31747 | 143.6751 | 1.0548 | 406.3747 | 1.5563 | 1.0548 to 1.5563 | 0 | 1.054838 to 1.481994 | none |
| 12 | 35.91879 | 128 | 1.0035 | 362.0387 | 1.4820 | 1.0034 to 1.4820 | 0 | 1.003420 to 1.370964 | none |
| 13 | 35.91879 | 128 | 0.9149 | 322.5398 | 1.3710 | 0.9149 to 1.3710 | 0 | 0.914904 to 1.254729 | none |
| 14 | 32 | 114.035 | 0.8225 | 322.5398 | 1.2547 | 0.8225 to 1.2547 | 0 | 0.822492 to 1.131674 | none |
| 15 | 28.50876 | 101.5937 | 0.7246 | 256 | 1.1317 | 0.7246 to 1.1317 | 0 | 1.054115 to 1.131674 | none |
| 16 | 40.31747 | 143.6751 | 1.0541 | 406.3747 | 1.5231 | 1.0541 to 1.5231 | 0 | 1.054115 to 1.415991 | none |
| 17 | 35.91879 | 128 | 0.9715 | 362.0387 | 1.4160 | 0.9715 to 1.4160 | 0 | 0.971517 to 1.301346 | none |
| 18 | 32 | 114.035 | 0.8847 | 322.5398 | 1.3013 | 0.8847 to 1.3013 | 0 | 0.884685 to 1.179501 | none |
| 19 | 28.50876 | 101.5937 | 0.7910 | 287.3503 | 1.1795 | 0.7910 to 1.1795 | 0 | 0.790979 to 1.088595 | none |
| 20 | 25.39842 | 101.5937 | 0.7233 | 256 | 1.0886 | 0.7233 to 1.0886 | 0 | 0.723251 to 0.953688 | none |
| 21 | 22.62742 | 80.63495 | 0.6193 | 228.0701 | 0.9537 | 0.6193 to 0.9537 | 0 | 0.619348 to 0.814617 | none |
| 22 | 17.95939 | 71.83757 | 0.5090 | 181.0193 | 0.8146 | 0.5090 to 0.8146 | 0 | 0.508962 to 0.664216 | none |
| 23 | 14.25438 | 50.79683 | 0.3941 | 143.6751 | 0.6642 | 0.3941 to 0.6642 | 0 | none | 0.664216 to 0.789280 |
| 24 | 28.50876 | 101.5937 | 0.7893 | 256 | 1.1352 | 0.7893 to 1.1352 | 0 | 0.789280 to 1.005077 | none |
| 25 | 25.39842 | 90.50967 | 0.6871 | 228.0701 | 1.0051 | 0.6871 to 1.0051 | 0 | 0.687105 to 0.864509 | none |
| 26 | 20.15874 | 80.63495 | 0.5817 | 203.1873 | 0.8645 | 0.5817 to 0.8645 | 0 | 0.581704 to 0.718530 | none |
| 27 | 16 | 64 | 0.4672 | 161.2699 | 0.7185 | 0.4672 to 0.7185 | 0 | 0.467238 to 0.607634 | none |
| 28 | 14.25438 | 50.79683 | 0.3862 | 128 | 0.6076 | 0.3862 to 0.6076 | 0 | 0.386208 to 0.439076 | none |
| 29 | 8.979696 | 32 | 0.2641 | 90.50967 | 0.4391 | 0.2641 to 0.4391 | 0 | none | 0.249016 to 0.264120 |
| 30 | 8 | 16 | 0.1345 | 45.25483 | 0.2490 | 0.1345 to 0.2490 | 12 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, typical resistors, 125 °C, 3.30 V

Record [`20261226-195720-7d3b7f4`](records/20261226-195720-7d3b7f4.md), 1472 points, 1607 s on the fleet.

- Top frequency on a lock range: **2.0683 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1309 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1013 points pass the provisional crossing and amplitude rule. The top is 2.0683 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.0683 GHz at 2048 µA). The minima lie between 14.3 µA (code 30) and 181 µA (code 0), the maxima lie between 50.8 µA (code 30) and 1625 µA (code 3). Codes 1 and 2 have no maximum inside the grid. There is no gap: the codes' spans meet down to 0.1309 GHz, at code 30 and 14.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 19.77 % under it. No oscillating point is outside the ratings.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 71.83757 | 181.0193 | 1.4918 | 80.63495 | 1.5820 | 1.4918 to 2.0683 | 0 | 1.491811 to 2.006718 | none |
| 1 | 71.83757 | 161.2699 | 1.4417 | -- | -- | 1.4417 to 2.0067 | 0 | 1.441688 to 1.940727 | none |
| 2 | 71.83757 | 161.2699 | 1.3869 | -- | -- | 1.3869 to 1.9407 | 0 | 1.386877 to 1.870336 | none |
| 3 | 64 | 161.2699 | 1.3281 | 1625.499 | 1.8703 | 1.3281 to 1.8703 | 0 | 1.328071 to 1.815399 | none |
| 4 | 64 | 161.2699 | 1.2843 | 574.7006 | 1.8154 | 1.2843 to 1.8154 | 0 | 1.284291 to 1.739952 | none |
| 5 | 57.01752 | 161.2699 | 1.2188 | 512 | 1.7400 | 1.2188 to 1.7400 | 0 | 1.218809 to 1.659376 | none |
| 6 | 57.01752 | 143.6751 | 1.1469 | 512 | 1.6594 | 1.1469 to 1.6594 | 0 | 1.146853 to 1.572763 | none |
| 7 | 50.79683 | 143.6751 | 1.0699 | 456.1401 | 1.5728 | 1.0699 to 1.5728 | 0 | 1.308762 to 1.572763 | none |
| 8 | 64 | 161.2699 | 1.3088 | 574.7006 | 1.8335 | 1.3088 to 1.8335 | 0 | 1.308762 to 1.757931 | none |
| 9 | 57.01752 | 161.2699 | 1.2454 | 512 | 1.7579 | 1.2454 to 1.7579 | 0 | 1.245377 to 1.676714 | none |
| 10 | 57.01752 | 143.6751 | 1.1760 | 512 | 1.6767 | 1.1760 to 1.6767 | 0 | 1.176040 to 1.589734 | none |
| 11 | 50.79683 | 143.6751 | 1.1014 | 456.1401 | 1.5897 | 1.1014 to 1.5897 | 0 | 1.101353 to 1.518017 | none |
| 12 | 50.79683 | 128 | 1.0472 | 406.3747 | 1.5180 | 1.0472 to 1.5180 | 0 | 1.047162 to 1.417882 | none |
| 13 | 45.25483 | 128 | 0.9616 | 406.3747 | 1.4179 | 0.9616 to 1.4179 | 0 | 0.961642 to 1.311745 | none |
| 14 | 40.31747 | 114.035 | 0.8713 | 362.0387 | 1.3117 | 0.8713 to 1.3117 | 0 | 0.871265 to 1.198226 | none |
| 15 | 35.91879 | 101.5937 | 0.7749 | 322.5398 | 1.1982 | 0.7749 to 1.1982 | 0 | 1.081521 to 1.198226 | none |
| 16 | 50.79683 | 143.6751 | 1.0815 | 406.3747 | 1.5361 | 1.0815 to 1.5361 | 0 | 1.081521 to 1.435133 | none |
| 17 | 45.25483 | 128 | 0.9986 | 406.3747 | 1.4351 | 0.9986 to 1.4351 | 0 | 0.998640 to 1.328497 | none |
| 18 | 40.31747 | 114.035 | 0.9116 | 362.0387 | 1.3285 | 0.9116 to 1.3285 | 0 | 0.911608 to 1.214729 | none |
| 19 | 35.91879 | 101.5937 | 0.8184 | 322.5398 | 1.2147 | 0.8184 to 1.2147 | 0 | 0.818356 to 1.123817 | none |
| 20 | 32 | 101.5937 | 0.7489 | 287.3503 | 1.1238 | 0.7489 to 1.1238 | 0 | 0.748865 to 0.996828 | none |
| 21 | 28.50876 | 80.63495 | 0.6440 | 256 | 0.9968 | 0.6440 to 0.9968 | 0 | 0.643982 to 0.865228 | none |
| 22 | 22.62742 | 71.83757 | 0.5336 | 203.1873 | 0.8652 | 0.5336 to 0.8652 | 0 | 0.533561 to 0.722661 | none |
| 23 | 17.95939 | 50.79683 | 0.4185 | 161.2699 | 0.7227 | 0.4185 to 0.7227 | 0 | none | 0.722661 to 0.792942 |
| 24 | 35.91879 | 101.5937 | 0.7929 | 287.3503 | 1.1411 | 0.7929 to 1.1411 | 0 | 0.792942 to 1.014299 | none |
| 25 | 28.50876 | 90.50967 | 0.6911 | 256 | 1.0143 | 0.6911 to 1.0143 | 0 | 0.691111 to 0.882320 | none |
| 26 | 22.62742 | 71.83757 | 0.5817 | 203.1873 | 0.8823 | 0.5817 to 0.8823 | 0 | 0.581671 to 0.739774 | none |
| 27 | 17.95939 | 57.01752 | 0.4665 | 161.2699 | 0.7398 | 0.4665 to 0.7398 | 0 | 0.466500 to 0.623977 | none |
| 28 | 14.25438 | 45.25483 | 0.3829 | 143.6751 | 0.6240 | 0.3829 to 0.6240 | 0 | 0.382893 to 0.459255 | none |
| 29 | 10.07937 | 32 | 0.2585 | 90.50967 | 0.4593 | 0.2585 to 0.4593 | 0 | 0.258497 to 0.266608 | none |
| 30 | 8 | 14.25438 | 0.1309 | 50.79683 | 0.2666 | 0.1309 to 0.2666 | 0 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

#### Hot first-pass replay

Code 0's first pass at this corner, at 71.83757 µA, is a decaying transient: its six crossings finish by 23.35 ns and it rings down. A replay of that point and the next, at tt transistors, typical resistors, 125 °C, 3.30 V, load code 0, the recorded switched-PMOS schematic, ngspice-47, the pinned open_pdks, one simulator thread and a 3.125 ps maximum time step, gives half the peak-to-peak differential voltage in two windows. [Measurements](tuning/20261226-hot-first-pass-replay.tsv). The host's ngspice did not resolve `nf` inside the netlist's `ad`/`as`/`pd`/`ps` expressions, so the replay's copies of the two netlists had each instance's `nf` value written into them; both replayed frequencies equal the recorded ones to all printed digits.

| Set tail current (µA) | 20–30 ns | 80–90 ns |
|---:|---:|---:|
| 71.83757 | 1.265 mV | 37.9 nV |
| 80.63495 | 136.1 mV | 136.1 mV |

The record stands as measured, and its tables above apply DR-004's rule as written. The 71.83757 µA point is one of just two samples on code 0's apparent initial rising range (71.83757 to 80.63495 µA). Without it one sample is left, so neither that rising slope nor the maximum read at 80.63495 µA, the reversal into the falling range, has sustained-amplitude support. Other first passes were not replayed.

### tt transistors, typical resistors, 125 °C, 3.63 V

Record [`20261226-202522-7d3b7f4`](records/20261226-202522-7d3b7f4.md), 1472 points, 1204 s on the fleet.

- Top frequency on a lock range: **2.3039 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.6889 GHz**, at load code 22.
- Gaps: 3.
  - From 0.4024 GHz (code 29) up to 0.5211 GHz (code 28): 118.7192 MHz that no code reaches on a lock range.
  - From 0.6103 GHz (code 23) up to 0.6195 GHz (code 27): 9.1532 MHz that no code reaches on a lock range.
  - From 0.6635 GHz (code 27) up to 0.6889 GHz (code 22): 25.4370 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 985 points pass the provisional crossing and amplitude rule. The top is 2.3039 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.3039 GHz at 2048 µA). The minima lie between 144 µA (codes 7, 11 and 16) and 181 µA (codes 0 and 1), the maxima lie between 18 µA (code 28) and 724 µA (codes 3, 4 and 8). Codes 12 to 15 and 17 to 29 have no minimum inside the grid. Codes 0, 1, 20 to 23, 25 and 29 have no maximum inside the grid. The spans break 3 times, so the lowest frequency reached without a gap from the top is 0.6889 GHz, at code 22 and 40.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 10.64 % under it. The 388 points outside the ratings are codes 12 to 30, from 8.98 to 2048 µA, where the take-off pair's drains, the `clk` outputs, reach 3.6396 V, 9.64 mV above the 3.63 V supply, and their |Vds| reaches 3.6319 V; the worst excursions: xr3_vsub 3.6396 V, xr4_vsub 3.6396 V; counting them, the lowest frequency reached without a gap from the top is 0.1490 GHz, at code 30 and 18 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 80.63495 | 181.0193 | 1.6102 | -- | -- | 1.6102 to 2.3039 | 0 | 1.610152 to 2.242816 | none |
| 1 | 80.63495 | 181.0193 | 1.5617 | -- | -- | 1.5617 to 2.2428 | 0 | 1.561653 to 2.177754 | none |
| 2 | 71.83757 | 161.2699 | 1.5094 | 80.63495 | 1.5918 | 1.5094 to 2.1778 | 0 | 1.509412 to 2.108088 | none |
| 3 | 71.83757 | 161.2699 | 1.4522 | 724.0773 | 2.1023 | 1.4522 to 2.1081 | 0 | 1.452176 to 2.049842 | none |
| 4 | 71.83757 | 161.2699 | 1.4079 | 724.0773 | 2.0472 | 1.4079 to 2.0498 | 0 | 1.407888 to 1.971856 | none |
| 5 | 64 | 161.2699 | 1.3422 | 645.0796 | 1.9719 | 1.3422 to 1.9719 | 0 | 1.342192 to 1.889804 | none |
| 6 | 64 | 161.2699 | 1.2712 | 645.0796 | 1.8898 | 1.2712 to 1.8898 | 0 | 1.271214 to 1.802012 | none |
| 7 | 57.01752 | 143.6751 | 1.1940 | 574.7006 | 1.8020 | 1.1940 to 1.8020 | 0 | 1.429712 to 1.802012 | none |
| 8 | 71.83757 | 161.2699 | 1.4297 | 724.0773 | 2.0642 | 1.4297 to 2.0643 | 0 | 1.429712 to 1.988927 | none |
| 9 | 64 | 161.2699 | 1.3662 | 645.0796 | 1.9889 | 1.3662 to 1.9889 | 0 | 1.366207 to 1.906291 | none |
| 10 | 64 | 161.2699 | 1.2976 | 574.7006 | 1.9063 | 1.2976 to 1.9063 | 0 | 1.297605 to 1.817837 | none |
| 11 | 57.01752 | 143.6751 | 1.2231 | 574.7006 | 1.8178 | 1.2231 to 1.8178 | 0 | 1.223093 to 1.275496, 1.279720 to 1.742347 | none |
| 12 | 57.01752 | -- | -- | 512 | 1.7423 | 1.1642 to 1.2755, 1.2797 to 1.7423 | 3 | 1.164206 to 1.200784, 1.287994 to 1.637058 | 1.275496 to 1.279720 |
| 13 | 50.79683 | -- | -- | 456.1401 | 1.6371 | 1.0875 to 1.2008, 1.2880 to 1.6371 | 6 | 1.087457 to 1.114249, 1.307996 to 1.523672 | 1.200784 to 1.287994 |
| 14 | 45.25483 | -- | -- | 456.1401 | 1.5237 | 1.0109 to 1.1142, 1.3080 to 1.5237 | 9 | 1.010942 to 1.015389, 1.342700 to 1.401003 | 1.114249 to 1.307996 |
| 15 | 40.31747 | -- | -- | 406.3747 | 1.4010 | 0.9278 to 1.0154, 1.3427 to 1.4010 | 12 | 1.342700 to 1.401003 | 1.015389 to 1.196487 |
| 16 | 57.01752 | 143.6751 | 1.1965 | 512 | 1.7595 | 1.1965 to 1.7595 | 1 | 1.196487 to 1.236829, 1.315573 to 1.652991 | none |
| 17 | 50.79683 | -- | -- | 456.1401 | 1.6530 | 1.1231 to 1.2368, 1.3156 to 1.6530 | 6 | 1.123089 to 1.149739, 1.332407 to 1.538223 | 1.236829 to 1.315573 |
| 18 | 45.25483 | -- | -- | 456.1401 | 1.5382 | 1.0502 to 1.1497, 1.3324 to 1.5382 | 9 | 1.050166 to 1.054877, 1.355707 to 1.414517 | 1.149739 to 1.332407 |
| 19 | 40.31747 | -- | -- | 406.3747 | 1.4145 | 0.9568 to 1.0549, 1.3557 to 1.4145 | 11 | 0.956776 to 0.973149 | 1.054877 to 1.254360, 1.301985 to 1.355707 |
| 20 | 35.91879 | -- | -- | -- | -- | 0.9021 to 0.9731, 1.2544 to 1.3020 | 15 | none | 0.871395 to 0.902080, 0.973149 to 1.254360 |
| 21 | 32 | -- | -- | -- | -- | 0.7882 to 0.8714 | 28 | none | 0.743084 to 0.788168 |
| 22 | 25.39842 | -- | -- | -- | -- | 0.6889 to 0.7431 | 31 | none | 0.610323 to 0.688926 |
| 23 | 20.15874 | -- | -- | -- | -- | 0.5546 to 0.6103 | 33 | none | 0.610323 to 0.934588, 1.018619 to 1.264286 |
| 24 | 35.91879 | -- | -- | 40.31747 | 1.0186 | 0.9346 to 1.0186, 1.2643 to 1.3155 | 14 | none | 0.915757 to 0.934588, 1.018619 to 1.264286 |
| 25 | 32 | -- | -- | -- | -- | 0.8408 to 0.9158 | 28 | none | 0.796144 to 0.840819 |
| 26 | 25.39842 | -- | -- | 28.50876 | 0.7961 | 0.7323 to 0.7961 | 30 | none | 0.663489 to 0.732251 |
| 27 | 20.15874 | -- | -- | 22.62742 | 0.6635 | 0.6195 to 0.6635 | 33 | none | 0.561950 to 0.619476 |
| 28 | 16 | -- | -- | 17.95939 | 0.5620 | 0.5211 to 0.5620 | 35 | none | 0.402401 to 0.521120 |
| 29 | 11.31371 | -- | -- | -- | -- | 0.3713 to 0.4024 | 39 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 45 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, high resistors, 25 °C, 3.30 V

Record [`20261226-214427-01682fd`](records/20261226-214427-01682fd.md), 1472 points, 1192 s on the fleet.

- Top frequency on a lock range: **1.7260 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2306 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2170 GHz (code 30) up to 0.2306 GHz (code 29): 13.5326 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1110 points pass the provisional crossing and amplitude rule. The top is 1.7260 GHz at code 0 and 575 µA (the top-frequency bench: 1.7249 GHz at 645 µA). The minima lie between 18 µA (code 30) and 181 µA (code 0), the maxima lie between 45.3 µA (code 30) and 575 µA (codes 0 and 1). The spans break once, so the lowest frequency reached without a gap from the top is 0.2306 GHz, at code 29 and 35.9 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 33.05 % under it. The 18 points outside the ratings are codes 29 and 30, from 256 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.31 mV; the take-off tail devices' junctions are forward-biased by up to 0.495 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 45.25483 | 181.0193 | 1.1870 | 574.7006 | 1.7260 | 1.1870 to 1.7260 | 0 | 1.186964 to 1.673464 | none |
| 1 | 45.25483 | 161.2699 | 1.1446 | 574.7006 | 1.6735 | 1.1446 to 1.6735 | 0 | 1.144630 to 1.616956 | none |
| 2 | 40.31747 | 161.2699 | 1.0974 | 512 | 1.6170 | 1.0974 to 1.6170 | 0 | 1.097400 to 1.556038 | none |
| 3 | 40.31747 | 161.2699 | 1.0461 | 512 | 1.5560 | 1.0461 to 1.5560 | 0 | 1.046098 to 1.506179 | none |
| 4 | 40.31747 | 161.2699 | 1.0086 | 456.1401 | 1.5062 | 1.0086 to 1.5062 | 0 | 1.008585 to 1.435387 | none |
| 5 | 35.91879 | 143.6751 | 0.9510 | 456.1401 | 1.4354 | 0.9510 to 1.4354 | 0 | 0.951011 to 1.356857 | none |
| 6 | 35.91879 | 143.6751 | 0.8861 | 406.3747 | 1.3569 | 0.8861 to 1.3569 | 0 | 0.886062 to 1.269770 | none |
| 7 | 32 | 128 | 0.8181 | 362.0387 | 1.2698 | 0.8181 to 1.2698 | 0 | 1.055609 to 1.269770 | none |
| 8 | 40.31747 | 161.2699 | 1.0556 | 512 | 1.5543 | 1.0556 to 1.5543 | 0 | 1.055609 to 1.485612 | none |
| 9 | 40.31747 | 161.2699 | 1.0020 | 456.1401 | 1.4856 | 1.0020 to 1.4856 | 0 | 1.002021 to 1.408532 | none |
| 10 | 35.91879 | 143.6751 | 0.9424 | 456.1401 | 1.4085 | 0.9424 to 1.4085 | 0 | 0.942383 to 1.326357 | none |
| 11 | 35.91879 | 143.6751 | 0.8781 | 406.3747 | 1.3264 | 0.8781 to 1.3264 | 0 | 0.878131 to 1.259182 | none |
| 12 | 32 | 128 | 0.8308 | 362.0387 | 1.2592 | 0.8308 to 1.2592 | 0 | 0.830760 to 1.162376 | none |
| 13 | 28.50876 | 128 | 0.7580 | 322.5398 | 1.1624 | 0.7580 to 1.1624 | 0 | 0.758049 to 1.059252 | none |
| 14 | 25.39842 | 114.035 | 0.6780 | 287.3503 | 1.0593 | 0.6780 to 1.0593 | 0 | 0.677995 to 0.950608 | none |
| 15 | 22.62742 | 101.5937 | 0.5941 | 256 | 0.9506 | 0.5941 to 0.9506 | 0 | 0.891543 to 0.950608 | none |
| 16 | 35.91879 | 143.6751 | 0.8915 | 406.3747 | 1.3163 | 0.8915 to 1.3163 | 0 | 0.891543 to 1.223673 | none |
| 17 | 32 | 128 | 0.8221 | 362.0387 | 1.2237 | 0.8221 to 1.2237 | 0 | 0.822118 to 1.123721 | none |
| 18 | 28.50876 | 114.035 | 0.7489 | 322.5398 | 1.1237 | 0.7489 to 1.1237 | 0 | 0.748857 to 1.016916 | none |
| 19 | 25.39842 | 101.5937 | 0.6692 | 287.3503 | 1.0169 | 0.6692 to 1.0169 | 0 | 0.669221 to 0.932698 | none |
| 20 | 22.62742 | 101.5937 | 0.6097 | 256 | 0.9327 | 0.6097 to 0.9327 | 0 | 0.609690 to 0.813065 | none |
| 21 | 20.15874 | 80.63495 | 0.5190 | 228.0701 | 0.8131 | 0.5190 to 0.8131 | 0 | 0.518988 to 0.689350 | none |
| 22 | 16 | 71.83757 | 0.4251 | 181.0193 | 0.6893 | 0.4251 to 0.6893 | 0 | 0.425087 to 0.554667 | none |
| 23 | 12.69921 | 50.79683 | 0.3223 | 143.6751 | 0.5547 | 0.3223 to 0.5547 | 0 | none | 0.554667 to 0.686635 |
| 24 | 25.39842 | 101.5937 | 0.6866 | 287.3503 | 0.9993 | 0.6866 to 0.9993 | 0 | 0.686635 to 0.883535 | none |
| 25 | 22.62742 | 90.50967 | 0.5998 | 228.0701 | 0.8835 | 0.5998 to 0.8835 | 0 | 0.599764 to 0.764433 | none |
| 26 | 20.15874 | 80.63495 | 0.5071 | 203.1873 | 0.7644 | 0.5071 to 0.7644 | 0 | 0.507080 to 0.635801 | none |
| 27 | 16 | 64 | 0.4091 | 161.2699 | 0.6358 | 0.4091 to 0.6358 | 0 | 0.409139 to 0.531593 | none |
| 28 | 12.69921 | 50.79683 | 0.3382 | 128 | 0.5316 | 0.3382 to 0.5316 | 0 | 0.338244 to 0.384823 | none |
| 29 | 8 | 35.91879 | 0.2306 | 90.50967 | 0.3848 | 0.2306 to 0.3848 | 2 | none | 0.217022 to 0.230554 |
| 30 | 8 | 17.95939 | 0.1180 | 45.25483 | 0.2170 | 0.1180 to 0.2170 | 16 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, high resistors, 25 °C, 2.97 V

Record [`20261226-220451-01682fd`](records/20261226-220451-01682fd.md), 1472 points, 1157 s on the fleet.

- Top frequency on a lock range: **1.4954 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1982 GHz**, at load code 29.
- Gaps: 1.
  - From 0.1738 GHz (code 30) up to 0.1982 GHz (code 29): 24.4174 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1132 points pass the provisional crossing and amplitude rule. The top is 1.4954 GHz at code 0 and 512 µA (the top-frequency bench: 1.4954 GHz at 512 µA). The minima lie between 14.3 µA (code 30) and 161 µA (codes 0 to 2), the maxima lie between 12.7 µA (code 28) and 512 µA (code 0). The spans break once, so the lowest frequency reached without a gap from the top is 0.1982 GHz, at code 29 and 28.5 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 42.00 % under it. The 28 points outside the ratings are codes 23 and 28 to 30, from 161 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.47 mV; the take-off tail devices' junctions are forward-biased by up to 0.51 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 45.25483 | 161.2699 | 1.0779 | 512 | 1.4954 | 1.0779 to 1.4954 | 0 | 1.077882 to 1.443336 | none |
| 1 | 40.31747 | 161.2699 | 1.0331 | 456.1401 | 1.4433 | 1.0331 to 1.4433 | 0 | 1.033090 to 1.386174 | none |
| 2 | 40.31747 | 161.2699 | 0.9862 | 406.3747 | 1.3862 | 0.9862 to 1.3862 | 0 | 0.986184 to 1.325463 | none |
| 3 | 40.31747 | 143.6751 | 0.9359 | 406.3747 | 1.3255 | 0.9359 to 1.3255 | 0 | 0.935923 to 1.277634 | none |
| 4 | 35.91879 | 143.6751 | 0.8981 | 362.0387 | 1.2776 | 0.8981 to 1.2776 | 0 | 0.898124 to 1.207786 | none |
| 5 | 35.91879 | 143.6751 | 0.8425 | 362.0387 | 1.2078 | 0.8425 to 1.2078 | 0 | 0.842524 to 1.133282 | none |
| 6 | 32 | 128 | 0.7796 | 322.5398 | 1.1333 | 0.7796 to 1.1333 | 0 | 0.779596 to 1.053453 | none |
| 7 | 28.50876 | 114.035 | 0.7159 | 287.3503 | 1.0535 | 0.7159 to 1.0535 | 0 | 0.946317 to 1.053453 | none |
| 8 | 35.91879 | 143.6751 | 0.9463 | 406.3747 | 1.3227 | 0.9463 to 1.3227 | 0 | 0.946317 to 1.255241 | none |
| 9 | 35.91879 | 143.6751 | 0.8912 | 362.0387 | 1.2552 | 0.8912 to 1.2552 | 0 | 0.891174 to 1.181447 | none |
| 10 | 32 | 128 | 0.8353 | 322.5398 | 1.1814 | 0.8353 to 1.1814 | 0 | 0.835318 to 1.103220 | none |
| 11 | 32 | 128 | 0.7720 | 322.5398 | 1.1032 | 0.7720 to 1.1032 | 0 | 0.771989 to 1.045156 | none |
| 12 | 28.50876 | 114.035 | 0.7292 | 287.3503 | 1.0452 | 0.7292 to 1.0452 | 0 | 0.729198 to 0.959718 | none |
| 13 | 28.50876 | 114.035 | 0.6617 | 256 | 0.9597 | 0.6617 to 0.9597 | 0 | 0.661747 to 0.870090 | none |
| 14 | 25.39842 | 101.5937 | 0.5890 | 228.0701 | 0.8701 | 0.5890 to 0.8701 | 0 | 0.588994 to 0.775906 | none |
| 15 | 20.15874 | 80.63495 | 0.5127 | 203.1873 | 0.7759 | 0.5127 to 0.7759 | 0 | none | 0.775906 to 0.785924 |
| 16 | 32 | 128 | 0.7859 | 287.3503 | 1.0957 | 0.7859 to 1.0957 | 0 | 0.785924 to 1.012420 | none |
| 17 | 28.50876 | 114.035 | 0.7207 | 287.3503 | 1.0124 | 0.7207 to 1.0124 | 0 | 0.720729 to 0.924904 | none |
| 18 | 25.39842 | 101.5937 | 0.6523 | 256 | 0.9249 | 0.6523 to 0.9249 | 0 | 0.652339 to 0.832632 | none |
| 19 | 22.62742 | 90.50967 | 0.5789 | 228.0701 | 0.8326 | 0.5789 to 0.8326 | 0 | 0.578923 to 0.763852 | none |
| 20 | 22.62742 | 80.63495 | 0.5286 | 203.1873 | 0.7639 | 0.5286 to 0.7639 | 0 | 0.528618 to 0.663591 | none |
| 21 | 17.95939 | 71.83757 | 0.4460 | 161.2699 | 0.6636 | 0.4460 to 0.6636 | 0 | 0.446027 to 0.558374 | none |
| 22 | 14.25438 | 57.01752 | 0.3627 | 143.6751 | 0.5584 | 0.3627 to 0.5584 | 0 | 0.362746 to 0.446330 | none |
| 23 | 11.31371 | 45.25483 | 0.2757 | 101.5937 | 0.4463 | 0.2757 to 0.4463 | 1 | none | 0.446330 to 0.595952 |
| 24 | 22.62742 | 90.50967 | 0.5960 | 228.0701 | 0.8211 | 0.5960 to 0.8211 | 0 | 0.595952 to 0.725804 | none |
| 25 | 20.15874 | 80.63495 | 0.5173 | 181.0193 | 0.7258 | 0.5173 to 0.7258 | 0 | 0.517343 to 0.630788 | none |
| 26 | 17.95939 | 71.83757 | 0.4375 | 161.2699 | 0.6227 | 0.4375 to 0.6308 | 0 | 0.437539 to 0.527955 | none |
| 27 | 14.25438 | 57.01752 | 0.3513 | 128 | 0.5152 | 0.3513 to 0.5280 | 0 | 0.351303 to 0.445634 | none |
| 28 | 11.31371 | 45.25483 | 0.2894 | 12.69921 | 0.4456 | 0.2894 to 0.4456 | 1 | 0.289394 to 0.324839 | none |
| 29 | 8 | 28.50876 | 0.1982 | 71.83757 | 0.3106 | 0.1982 to 0.3248 | 6 | none | 0.173786 to 0.198204 |
| 30 | 8 | 14.25438 | 0.1010 | 35.91879 | 0.1738 | 0.1010 to 0.1738 | 20 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, high resistors, 25 °C, 3.63 V

Record [`20261226-222420-01682fd`](records/20261226-222420-01682fd.md), 1472 points, 1210 s on the fleet.

- Top frequency on a lock range: **1.9340 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.7776 GHz**, at load code 15.
- Gaps: 4.
  - From 0.4024 GHz (code 29) up to 0.4784 GHz (code 23): 76.0385 MHz that no code reaches on a lock range.
  - From 0.5548 GHz (code 28) up to 0.5875 GHz (code 27): 32.7427 MHz that no code reaches on a lock range.
  - From 0.6520 GHz (code 22) up to 0.6948 GHz (code 26): 42.8153 MHz that no code reaches on a lock range.
  - From 0.7728 GHz (code 21) up to 0.7776 GHz (code 15): 4.7937 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 1092 points pass the provisional crossing and amplitude rule. The top is 1.9340 GHz at code 0 and 645 µA (the top-frequency bench: 1.9340 GHz at 645 µA). The minima lie at 161 µA (codes 0 to 4, 8 and 9), the maxima lie between 10.1 µA (code 29) and 645 µA (codes 0 to 2). Codes 5 to 7 and 10 to 29 have no minimum inside the grid. Codes 15, 20 to 22, 25 and 28 have no maximum inside the grid. The spans break 4 times, so the lowest frequency reached without a gap from the top is 0.7776 GHz, at code 15 and 45.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 24.98 % under it. The 474 points outside the ratings are codes 5 to 7 and 10 to 30, from 8 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.15 mV; the take-off tail devices' junctions are forward-biased by up to 0.425 mV; the take-off pair's drains, the `clk` outputs, reach 3.6440 V, 0.0140 V above the 3.63 V supply, and their |Vds| reaches 3.6386 V; the worst excursions: xr3_vsub 3.6440 V, xr4_vsub 3.6440 V; counting them, the lowest frequency reached without a gap from the top is 0.2625 GHz, at code 29 and 40.3 µA.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 45.25483 | 161.2699 | 1.2762 | 645.0796 | 1.9340 | 1.2762 to 1.9340 | 0 | 1.276211 to 1.881941 | none |
| 1 | 45.25483 | 161.2699 | 1.2357 | 645.0796 | 1.8819 | 1.2357 to 1.8819 | 0 | 1.235654 to 1.824900 | none |
| 2 | 45.25483 | 161.2699 | 1.1909 | 645.0796 | 1.8249 | 1.1909 to 1.8249 | 0 | 1.190916 to 1.763567 | none |
| 3 | 45.25483 | 161.2699 | 1.1412 | 574.7006 | 1.7636 | 1.1412 to 1.7636 | 0 | 1.141207 to 1.713525 | none |
| 4 | 40.31747 | 161.2699 | 1.1025 | 574.7006 | 1.7135 | 1.1025 to 1.7135 | 0 | 1.102528 to 1.640762 | none |
| 5 | 40.31747 | -- | -- | 574.7006 | 1.6408 | 1.0559 to 1.6408 | 4 | 1.055937 to 1.123738, 1.158440 to 1.562658 | none |
| 6 | 35.91879 | -- | -- | 512 | 1.5627 | 1.0113 to 1.1237, 1.1584 to 1.5627 | 7 | 1.011317 to 1.071370, 1.120461 to 1.123738, 1.158440 to 1.474597 | none |
| 7 | 35.91879 | -- | -- | 456.1401 | 1.4746 | 0.9513 to 1.0714, 1.1205 to 1.4746 | 8 | 1.149666 to 1.474597 | 1.071370 to 1.120461 |
| 8 | 40.31747 | 161.2699 | 1.1497 | 574.7006 | 1.7629 | 1.1497 to 1.7629 | 0 | 1.149666 to 1.693951 | none |
| 9 | 40.31747 | 161.2699 | 1.0955 | 574.7006 | 1.6940 | 1.0955 to 1.6940 | 0 | 1.095496 to 1.618152 | none |
| 10 | 40.31747 | -- | -- | 512 | 1.6182 | 1.0474 to 1.6182 | 4 | 1.047428 to 1.120110, 1.159231 to 1.533186 | none |
| 11 | 35.91879 | -- | -- | 512 | 1.5332 | 1.0017 to 1.1201, 1.1592 to 1.5332 | 7 | 1.001714 to 1.080659, 1.159231 to 1.462133 | 1.120110 to 1.131788 |
| 12 | 35.91879 | -- | -- | 456.1401 | 1.4621 | 0.9624 to 1.0807, 1.1318 to 1.4621 | 8 | 0.962440 to 1.015113, 1.164649 to 1.359980 | 1.080659 to 1.131788 |
| 13 | 32 | -- | -- | 406.3747 | 1.3600 | 0.9094 to 1.0151, 1.1646 to 1.3600 | 11 | 0.909367 to 0.929149, 1.194881 to 1.247735 | 1.015113 to 1.164649 |
| 14 | 28.50876 | -- | -- | 362.0387 | 1.2477 | 0.8488 to 0.9291, 1.1949 to 1.2477 | 14 | none | 0.843800 to 0.848844, 0.929149 to 1.070451, 1.120494 to 1.194881 |
| 15 | 25.39842 | -- | -- | -- | -- | 0.7776 to 0.8438, 1.0705 to 1.1205 | 17 | 1.070451 to 1.120494 | 0.843800 to 1.013492, 1.134876 to 1.172073 |
| 16 | 35.91879 | -- | -- | 456.1401 | 1.5233 | 1.0135 to 1.1349, 1.1721 to 1.5233 | 7 | 1.013492 to 1.069513, 1.133889 to 1.134876, 1.172073 to 1.425586 | none |
| 17 | 32 | -- | -- | 456.1401 | 1.4256 | 0.9655 to 1.0695, 1.1339 to 1.4256 | 9 | 0.965465 to 1.006879, 1.164168 to 1.317875 | 1.069513 to 1.133889 |
| 18 | 32 | -- | -- | 406.3747 | 1.3179 | 0.9121 to 1.0069, 1.1642 to 1.3179 | 12 | 0.912088 to 0.931406, 1.164168 to 1.199708 | 1.006879 to 1.142927 |
| 19 | 28.50876 | -- | -- | 362.0387 | 1.1997 | 0.8363 to 0.9314, 1.1429 to 1.1997 | 14 | 0.836256 to 0.863322 | 0.931406 to 1.042520, 1.075991 to 1.142927 |
| 20 | 25.39842 | -- | -- | -- | -- | 0.7944 to 0.8633, 1.0425 to 1.0760 | 19 | none | 0.772799 to 0.794385, 0.863322 to 1.042520 |
| 21 | 22.62742 | -- | -- | -- | -- | 0.6953 to 0.7728 | 31 | none | 0.651999 to 0.695324 |
| 22 | 17.95939 | -- | -- | -- | -- | 0.6070 to 0.6520 | 34 | none | 0.529431 to 0.606960 |
| 23 | 12.69921 | -- | -- | 14.25438 | 0.5294 | 0.4784 to 0.5294 | 36 | none | 0.529431 to 0.853302, 0.948767 to 1.116419 |
| 24 | 28.50876 | -- | -- | 362.0387 | 1.1753 | 0.8533 to 0.9488, 1.1164 to 1.1753 | 14 | 0.853302 to 0.861568 | 0.948767 to 1.116419 |
| 25 | 25.39842 | -- | -- | -- | -- | 0.7816 to 0.8616 | 30 | none | 0.756289 to 0.781622 |
| 26 | 20.15874 | -- | -- | 22.62742 | 0.7563 | 0.6948 to 0.7563 | 32 | none | 0.645666 to 0.694815 |
| 27 | 16 | -- | -- | 17.95939 | 0.6457 | 0.5875 to 0.6457 | 34 | none | 0.554802 to 0.587545 |
| 28 | 14.25438 | -- | -- | -- | -- | 0.5041 to 0.5548 | 36 | none | 0.402357 to 0.504087 |
| 29 | 8.979696 | -- | -- | 10.07937 | 0.4024 | 0.3694 to 0.4024 | 40 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 46 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, high resistors, −40 °C, 3.30 V

Record [`20261226-231927-01682fd`](records/20261226-231927-01682fd.md), 1472 points, 1179 s on the fleet.

- Top frequency on a lock range: **1.8830 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2646 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2490 GHz (code 30) up to 0.2646 GHz (code 29): 15.5767 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1146 points pass the provisional crossing and amplitude rule. The top is 1.8830 GHz at code 0 and 575 µA (the top-frequency bench: 1.8809 GHz at 645 µA). The minima lie between 20.2 µA (code 30) and 161 µA (codes 0 to 4, 8 and 9), the maxima lie between 57 µA (code 30) and 575 µA (codes 0 to 2). The spans break once, so the lowest frequency reached without a gap from the top is 0.2646 GHz, at code 29 and 40.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 26.96 % under it. The 24 points outside the ratings are codes 29 and 30, from 181 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.94 mV; the take-off tail devices' junctions are forward-biased by up to 0.617 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 35.91879 | 161.2699 | 1.1868 | 574.7006 | 1.8830 | 1.1868 to 1.8830 | 0 | 1.186812 to 1.832139 | none |
| 1 | 35.91879 | 161.2699 | 1.1482 | 574.7006 | 1.8321 | 1.1482 to 1.8321 | 0 | 1.148190 to 1.775666 | none |
| 2 | 35.91879 | 161.2699 | 1.1056 | 574.7006 | 1.7757 | 1.1056 to 1.7757 | 0 | 1.105571 to 1.714772 | none |
| 3 | 32 | 161.2699 | 1.0588 | 512 | 1.7148 | 1.0588 to 1.7148 | 0 | 1.058843 to 1.667063 | none |
| 4 | 32 | 161.2699 | 1.0249 | 512 | 1.6671 | 1.0249 to 1.6671 | 0 | 1.024878 to 1.593243 | none |
| 5 | 32 | 143.6751 | 0.9706 | 512 | 1.5932 | 0.9706 to 1.5932 | 0 | 0.970554 to 1.513656 | none |
| 6 | 28.50876 | 143.6751 | 0.9086 | 456.1401 | 1.5137 | 0.9086 to 1.5137 | 0 | 0.908600 to 1.422480 | none |
| 7 | 28.50876 | 128 | 0.8433 | 406.3747 | 1.4225 | 0.8433 to 1.4225 | 0 | 1.074758 to 1.422480 | none |
| 8 | 32 | 161.2699 | 1.0748 | 512 | 1.7247 | 1.0748 to 1.7247 | 0 | 1.074758 to 1.656628 | none |
| 9 | 32 | 161.2699 | 1.0257 | 512 | 1.6566 | 1.0257 to 1.6566 | 0 | 1.025697 to 1.579985 | none |
| 10 | 28.50876 | 143.6751 | 0.9705 | 456.1401 | 1.5800 | 0.9705 to 1.5800 | 0 | 0.970500 to 1.494626 | none |
| 11 | 28.50876 | 143.6751 | 0.9089 | 456.1401 | 1.4946 | 0.9089 to 1.4946 | 0 | 0.908907 to 1.425032 | none |
| 12 | 28.50876 | 128 | 0.8659 | 406.3747 | 1.4250 | 0.8659 to 1.4250 | 0 | 0.865886 to 1.319192 | none |
| 13 | 25.39842 | 128 | 0.7918 | 362.0387 | 1.3192 | 0.7918 to 1.3192 | 0 | 0.791819 to 1.202656 | none |
| 14 | 22.62742 | 114.035 | 0.7126 | 322.5398 | 1.2027 | 0.7126 to 1.2027 | 0 | 0.712555 to 1.076841 | none |
| 15 | 20.15874 | 101.5937 | 0.6259 | 287.3503 | 1.0768 | 0.6259 to 1.0768 | 0 | 0.930215 to 1.076841 | none |
| 16 | 28.50876 | 143.6751 | 0.9302 | 456.1401 | 1.4998 | 0.9302 to 1.4998 | 0 | 0.930215 to 1.401558 | none |
| 17 | 28.50876 | 128 | 0.8664 | 406.3747 | 1.4016 | 0.8664 to 1.4016 | 0 | 0.866370 to 1.291323 | none |
| 18 | 25.39842 | 128 | 0.7932 | 362.0387 | 1.2913 | 0.7932 to 1.2913 | 0 | 0.793246 to 1.170099 | none |
| 19 | 22.62742 | 114.035 | 0.7130 | 322.5398 | 1.1701 | 0.7130 to 1.1701 | 0 | 0.712976 to 1.073226 | none |
| 20 | 20.15874 | 101.5937 | 0.6546 | 287.3503 | 1.0732 | 0.6546 to 1.0732 | 0 | 0.654558 to 0.933385 | none |
| 21 | 17.95939 | 90.50967 | 0.5609 | 256 | 0.9334 | 0.5609 to 0.9334 | 0 | 0.560906 to 0.786478 | none |
| 22 | 16 | 71.83757 | 0.4611 | 203.1873 | 0.7865 | 0.4611 to 0.7865 | 0 | 0.461060 to 0.625830 | none |
| 23 | 11.31371 | 57.01752 | 0.3509 | 161.2699 | 0.6258 | 0.3509 to 0.6258 | 0 | none | 0.625830 to 0.740869 |
| 24 | 22.62742 | 114.035 | 0.7409 | 322.5398 | 1.1682 | 0.7409 to 1.1682 | 0 | 0.740869 to 1.033929 | none |
| 25 | 20.15874 | 101.5937 | 0.6551 | 287.3503 | 1.0339 | 0.6551 to 1.0339 | 0 | 0.655137 to 0.892725 | none |
| 26 | 17.95939 | 90.50967 | 0.5615 | 228.0701 | 0.8927 | 0.5615 to 0.8927 | 0 | 0.561531 to 0.738227 | none |
| 27 | 14.25438 | 71.83757 | 0.4581 | 181.0193 | 0.7382 | 0.4581 to 0.7382 | 0 | 0.458086 to 0.619045 | none |
| 28 | 12.69921 | 57.01752 | 0.3846 | 161.2699 | 0.6190 | 0.3846 to 0.6190 | 0 | 0.384557 to 0.443961 | none |
| 29 | 8.979696 | 40.31747 | 0.2646 | 114.035 | 0.4440 | 0.2646 to 0.4440 | 5 | none | 0.248989 to 0.264566 |
| 30 | 8 | 20.15874 | 0.1379 | 57.01752 | 0.2490 | 0.1379 to 0.2490 | 19 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, high resistors, 125 °C, 3.30 V

Record [`20261227-005917-904b495`](records/20261227-005917-904b495.md), 1472 points, 1399 s on the fleet.

- Top frequency on a lock range: **1.5361 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1957 GHz**, at load code 29.
- Gaps: 1.
  - From 0.1885 GHz (code 30) up to 0.1957 GHz (code 29): 7.2911 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1071 points pass the provisional crossing and amplitude rule. The top is 1.5361 GHz at code 0 and 1290 µA (the top-frequency bench: 1.5361 GHz at 1290 µA). The minima lie between 14.3 µA (code 30) and 161 µA (codes 0 to 2), the maxima lie between 40.3 µA (code 30) and 1290 µA (code 0). The spans break once, so the lowest frequency reached without a gap from the top is 0.1957 GHz, at code 29 and 28.5 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 40.42 % under it. The 9 points outside the ratings are code 30, from 575 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.559 mV; the take-off tail devices' junctions are forward-biased by up to 0.276 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 161.2699 | 1.1371 | 1290.159 | 1.5361 | 1.1371 to 1.5361 | 0 | 1.137145 to 1.484252 | none |
| 1 | 57.01752 | 161.2699 | 1.0935 | 1024 | 1.4843 | 1.0935 to 1.4843 | 0 | 1.093504 to 1.430971 | none |
| 2 | 57.01752 | 161.2699 | 1.0470 | 512 | 1.4310 | 1.0470 to 1.4310 | 0 | 1.047027 to 1.374509 | none |
| 3 | 50.79683 | 143.6751 | 0.9983 | 456.1401 | 1.3745 | 0.9982 to 1.3745 | 0 | 0.998231 to 1.328653 | none |
| 4 | 50.79683 | 143.6751 | 0.9596 | 456.1401 | 1.3287 | 0.9596 to 1.3287 | 0 | 0.959609 to 1.264867 | none |
| 5 | 45.25483 | 143.6751 | 0.9028 | 406.3747 | 1.2649 | 0.9028 to 1.2649 | 0 | 0.902775 to 1.195936 | none |
| 6 | 45.25483 | 128 | 0.8432 | 362.0387 | 1.1959 | 0.8432 to 1.1959 | 0 | 0.843190 to 1.122131 | none |
| 7 | 40.31747 | 128 | 0.7781 | 362.0387 | 1.1221 | 0.7781 to 1.1221 | 0 | 0.995333 to 1.122131 | none |
| 8 | 50.79683 | 143.6751 | 0.9953 | 456.1401 | 1.3580 | 0.9953 to 1.3580 | 0 | 0.995333 to 1.294763 | none |
| 9 | 45.25483 | 143.6751 | 0.9406 | 406.3747 | 1.2948 | 0.9406 to 1.2948 | 0 | 0.940576 to 1.225904 | none |
| 10 | 45.25483 | 143.6751 | 0.8841 | 406.3747 | 1.2259 | 0.8841 to 1.2259 | 0 | 0.884104 to 1.153998 | none |
| 11 | 40.31747 | 128 | 0.8212 | 362.0387 | 1.1540 | 0.8212 to 1.1540 | 0 | 0.821156 to 1.095499 | none |
| 12 | 40.31747 | 128 | 0.7762 | 322.5398 | 1.0955 | 0.7762 to 1.0955 | 0 | 0.776169 to 1.014469 | none |
| 13 | 35.91879 | 114.035 | 0.7060 | 287.3503 | 1.0145 | 0.7060 to 1.0145 | 0 | 0.706025 to 0.929208 | none |
| 14 | 32 | 101.5937 | 0.6327 | 256 | 0.9292 | 0.6327 to 0.9292 | 0 | 0.632654 to 0.840162 | none |
| 15 | 25.39842 | 90.50967 | 0.5556 | 228.0701 | 0.8402 | 0.5556 to 0.8402 | 0 | 0.819914 to 0.840162 | none |
| 16 | 40.31747 | 128 | 0.8199 | 322.5398 | 1.1277 | 0.8199 to 1.1277 | 0 | 0.819914 to 1.046969 | none |
| 17 | 35.91879 | 114.035 | 0.7541 | 322.5398 | 1.0470 | 0.7541 to 1.0470 | 0 | 0.754140 to 0.963045 | none |
| 18 | 32 | 101.5937 | 0.6846 | 287.3503 | 0.9630 | 0.6846 to 0.9630 | 0 | 0.684647 to 0.874489 | none |
| 19 | 28.50876 | 90.50967 | 0.6099 | 256 | 0.8745 | 0.6099 to 0.8745 | 0 | 0.609911 to 0.803924 | none |
| 20 | 25.39842 | 90.50967 | 0.5542 | 228.0701 | 0.8039 | 0.5542 to 0.8039 | 0 | 0.554150 to 0.706814 | none |
| 21 | 22.62742 | 71.83757 | 0.4708 | 181.0193 | 0.7068 | 0.4708 to 0.7068 | 0 | 0.470803 to 0.605732 | none |
| 22 | 17.95939 | 57.01752 | 0.3858 | 161.2699 | 0.6057 | 0.3858 to 0.6057 | 0 | 0.385795 to 0.496748 | none |
| 23 | 12.69921 | 45.25483 | 0.2956 | 128 | 0.4967 | 0.2956 to 0.4967 | 0 | none | 0.496748 to 0.607888 |
| 24 | 28.50876 | 90.50967 | 0.6079 | 228.0701 | 0.8409 | 0.6079 to 0.8409 | 0 | 0.607888 to 0.745456 | none |
| 25 | 25.39842 | 80.63495 | 0.5275 | 203.1873 | 0.7455 | 0.5275 to 0.7455 | 0 | 0.527538 to 0.643831 | none |
| 26 | 20.15874 | 64 | 0.4446 | 161.2699 | 0.6438 | 0.4446 to 0.6438 | 0 | 0.444616 to 0.538238 | none |
| 27 | 16 | 50.79683 | 0.3561 | 143.6751 | 0.5382 | 0.3561 to 0.5382 | 0 | 0.356057 to 0.451956 | none |
| 28 | 12.69921 | 40.31747 | 0.2917 | 114.035 | 0.4520 | 0.2917 to 0.4520 | 0 | 0.291650 to 0.328673 | none |
| 29 | 8 | 28.50876 | 0.1957 | 80.63495 | 0.3287 | 0.1957 to 0.3287 | 0 | none | 0.188450 to 0.195741 |
| 30 | 8 | 14.25438 | 0.0994 | 40.31747 | 0.1885 | 0.0994 to 0.1885 | 9 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, high resistors, −40 °C, 3.63 V

Record [`20261227-010208-904b495`](records/20261227-010208-904b495.md), 1472 points, 1480 s on the fleet.

- Top frequency on a lock range: **2.0930 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.7572 GHz**, at load code 21.
- Gaps: 3.
  - From 0.4707 GHz (code 29) up to 0.5346 GHz (code 23): 63.8867 MHz that no code reaches on a lock range.
  - From 0.6338 GHz (code 28) up to 0.6542 GHz (code 22): 20.3729 MHz that no code reaches on a lock range.
  - From 0.7246 GHz (code 27) up to 0.7572 GHz (code 21): 32.5633 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 1135 points pass the provisional crossing and amplitude rule. The top is 2.0930 GHz at code 0 and 645 µA (the top-frequency bench: 2.0930 GHz at 645 µA). The minima lie at 161 µA (codes 0 to 4, 8 and 9), the maxima lie between 10.1 µA (code 29) and 645 µA (codes 0 to 3 and 8). Codes 5 to 7 and 10 to 29 have no minimum inside the grid. Codes 21, 23, 26 and 27 have no maximum inside the grid. The spans break 3 times, so the lowest frequency reached without a gap from the top is 0.7572 GHz, at code 21 and 35.9 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 18.82 % under it. The 421 points outside the ratings are codes 5 to 7 and 10 to 30, from 8 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.75 mV; the take-off tail devices' junctions are forward-biased by up to 0.599 mV; the take-off pair's drains, the `clk` outputs, reach 3.6449 V, 0.0149 V above the 3.63 V supply, and their |Vds| reaches 3.6404 V; the worst excursions: xr3_vsub 3.6447 V, xr4_vsub 3.6449 V; counting them, the lowest frequency reached without a gap from the top is 0.1568 GHz, at code 30 and 22.6 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 35.91879 | 161.2699 | 1.2612 | 645.0796 | 2.0930 | 1.2612 to 2.0930 | 0 | 1.261212 to 2.044399 | none |
| 1 | 35.91879 | 161.2699 | 1.2248 | 645.0796 | 2.0444 | 1.2248 to 2.0444 | 0 | 1.224772 to 1.989258 | none |
| 2 | 35.91879 | 161.2699 | 1.1841 | 645.0796 | 1.9893 | 1.1841 to 1.9893 | 0 | 1.184122 to 1.927142 | none |
| 3 | 32 | 161.2699 | 1.1387 | 645.0796 | 1.9271 | 1.1387 to 1.9271 | 0 | 1.138711 to 1.877501 | none |
| 4 | 32 | 161.2699 | 1.1037 | 574.7006 | 1.8775 | 1.1037 to 1.8775 | 0 | 1.103683 to 1.805102 | none |
| 5 | 32 | -- | -- | 574.7006 | 1.8051 | 1.0598 to 1.8051 | 3 | 1.059840 to 1.721929 | none |
| 6 | 28.50876 | -- | -- | 574.7006 | 1.7219 | 1.0181 to 1.7219 | 6 | 1.018119 to 1.632601 | none |
| 7 | 28.50876 | -- | -- | 512 | 1.6326 | 0.9730 to 1.6326 | 8 | 1.154338 to 1.632601 | none |
| 8 | 32 | 161.2699 | 1.1543 | 645.0796 | 1.9376 | 1.1543 to 1.9376 | 0 | 1.154338 to 1.870461 | none |
| 9 | 32 | 161.2699 | 1.1054 | 574.7006 | 1.8705 | 1.1054 to 1.8705 | 0 | 1.105351 to 1.794507 | none |
| 10 | 32 | -- | -- | 574.7006 | 1.7945 | 1.0610 to 1.7945 | 3 | 1.060956 to 1.708910 | none |
| 11 | 28.50876 | -- | -- | 512 | 1.7089 | 1.0189 to 1.7089 | 6 | 1.018859 to 1.636489 | none |
| 12 | 28.50876 | -- | -- | 512 | 1.6365 | 0.9943 to 1.6365 | 8 | 0.994321 to 1.058930, 1.145615 to 1.529509 | none |
| 13 | 25.39842 | -- | -- | 456.1401 | 1.5295 | 0.9458 to 1.0589, 1.1456 to 1.5295 | 11 | 0.945753 to 0.991960, 1.145615 to 1.406900 | 1.058930 to 1.106922 |
| 14 | 25.39842 | -- | -- | 406.3747 | 1.4069 | 0.8896 to 0.9920, 1.1069 to 1.4069 | 13 | 0.889554 to 0.908518, 1.150124 to 1.268604 | 0.991960 to 1.106922 |
| 15 | 22.62742 | -- | -- | 362.0387 | 1.2686 | 0.8060 to 0.9085, 1.1501 to 1.2686 | 15 | 1.150124 to 1.268604 | 0.908518 to 1.039707 |
| 16 | 28.50876 | -- | -- | 512 | 1.7172 | 1.0397 to 1.7172 | 6 | 1.039707 to 1.616120 | none |
| 17 | 28.50876 | -- | -- | 512 | 1.6161 | 0.9959 to 1.6161 | 8 | 0.995879 to 1.058477, 1.153779 to 1.502704 | none |
| 18 | 25.39842 | -- | -- | 456.1401 | 1.5027 | 0.9468 to 1.0585, 1.1538 to 1.5027 | 11 | 0.946842 to 0.991046, 1.153779 to 1.372749 | 1.058477 to 1.114260 |
| 19 | 25.39842 | -- | -- | 406.3747 | 1.3727 | 0.8901 to 0.9910, 1.1143 to 1.3727 | 13 | 0.890069 to 0.938771, 1.159507 to 1.261404 | 0.991046 to 1.114260 |
| 20 | 22.62742 | -- | -- | 362.0387 | 1.2614 | 0.8377 to 0.9388, 1.1595 to 1.2614 | 15 | 0.837661 to 0.842055 | 0.938771 to 1.040926, 1.102399 to 1.159507 |
| 21 | 20.15874 | -- | -- | -- | -- | 0.7572 to 0.8421, 1.0409 to 1.1024 | 18 | none | 0.719007 to 0.757194, 0.842055 to 1.040926 |
| 22 | 16 | -- | -- | 17.95939 | 0.7190 | 0.6542 to 0.7190 | 34 | none | 0.579799 to 0.654183 |
| 23 | 12.69921 | -- | -- | -- | -- | 0.5346 to 0.5798 | 37 | none | 0.579799 to 0.904998, 1.020037 to 1.134750 |
| 24 | 25.39842 | -- | -- | 406.3747 | 1.3688 | 0.9050 to 1.0200, 1.1348 to 1.3688 | 12 | 0.904998 to 0.941326, 1.152670 to 1.218280 | 1.020037 to 1.134750 |
| 25 | 22.62742 | -- | -- | 362.0387 | 1.2183 | 0.8395 to 0.9413, 1.1527 to 1.2183 | 15 | 0.839475 to 0.842931 | 0.941326 to 0.996063, 1.023042 to 1.152670 |
| 26 | 20.15874 | -- | -- | -- | -- | 0.7584 to 0.8429, 0.9961 to 1.0230 | 22 | none | 0.724631 to 0.758351, 0.842931 to 0.996063 |
| 27 | 16 | -- | -- | -- | -- | 0.6705 to 0.7246 | 35 | none | 0.633810 to 0.670476 |
| 28 | 12.69921 | -- | -- | 14.25438 | 0.6338 | 0.5724 to 0.6338 | 36 | none | 0.470746 to 0.572389 |
| 29 | 8.979696 | -- | -- | 10.07937 | 0.4707 | 0.4324 to 0.4707 | 40 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 46 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, high resistors, 125 °C, 3.63 V

Record [`20261227-012355-904b495`](records/20261227-012355-904b495.md), 1472 points, 1489 s on the fleet.

- Top frequency on a lock range: **1.7352 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.6820 GHz**, at load code 25.
- Gaps: 4.
  - From 0.3258 GHz (code 29) up to 0.4155 GHz (code 28): 89.7084 MHz that no code reaches on a lock range.
  - From 0.4650 GHz (code 23) up to 0.4946 GHz (code 27): 29.5552 MHz that no code reaches on a lock range.
  - From 0.5729 GHz (code 22) up to 0.5964 GHz (code 26): 23.4800 MHz that no code reaches on a lock range.
  - From 0.6805 GHz (code 21) up to 0.6820 GHz (code 25): 1.5249 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 1046 points pass the provisional crossing and amplitude rule. The top is 1.7352 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 1.7352 GHz at 2048 µA). The minima lie at 161 µA (codes 0 to 4 and 8), the maxima lie between 10.1 µA (code 29) and 1625 µA (code 1). Codes 5 to 7 and 9 to 29 have no minimum inside the grid. Codes 0, 14, 18, 19, 21, 22, 24 and 26 to 28 have no maximum inside the grid. The spans break 4 times, so the lowest frequency reached without a gap from the top is 0.6820 GHz, at code 25 and 45.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 32.70 % under it. The 530 points outside the ratings are codes 5 to 7 and 9 to 30, from 8 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.401 mV; the take-off tail devices' junctions are forward-biased by up to 0.134 mV; the take-off pair's drains, the `clk` outputs, reach 3.6427 V, 0.0127 V above the 3.63 V supply, and their |Vds| reaches 3.6347 V; the worst excursions: xr3_vsub 3.6427 V, xr4_vsub 3.6427 V; counting them, the lowest frequency reached without a gap from the top is 0.1135 GHz, at code 30 and 16 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 64 | 161.2699 | 1.2405 | -- | -- | 1.2405 to 1.7352 | 0 | 1.240487 to 1.683961 | none |
| 1 | 64 | 161.2699 | 1.1986 | 1625.499 | 1.6840 | 1.1986 to 1.6840 | 0 | 1.198634 to 1.629064 | none |
| 2 | 57.01752 | 161.2699 | 1.1533 | 1290.159 | 1.6291 | 1.1533 to 1.6291 | 0 | 1.153262 to 1.571854 | none |
| 3 | 57.01752 | 161.2699 | 1.1041 | 574.7006 | 1.5719 | 1.1041 to 1.5719 | 0 | 1.104112 to 1.524367 | none |
| 4 | 50.79683 | 161.2699 | 1.0658 | 574.7006 | 1.5244 | 1.0658 to 1.5244 | 0 | 1.065816 to 1.460025 | none |
| 5 | 50.79683 | -- | -- | 512 | 1.4600 | 1.0103 to 1.4600 | 3 | 1.010265 to 1.055626, 1.110857 to 1.389618 | none |
| 6 | 45.25483 | -- | -- | 456.1401 | 1.3896 | 0.9618 to 1.0556, 1.1109 to 1.3896 | 6 | 0.961794 to 1.002925, 1.135683 to 1.313196 | 1.055626 to 1.110857 |
| 7 | 45.25483 | -- | -- | 456.1401 | 1.3132 | 0.9026 to 1.0029, 1.1357 to 1.3132 | 8 | 1.135683 to 1.313196 | 1.002925 to 1.098888 |
| 8 | 57.01752 | 161.2699 | 1.0989 | 574.7006 | 1.5534 | 1.0989 to 1.5534 | 0 | 1.098888 to 1.489838 | none |
| 9 | 50.79683 | -- | -- | 512 | 1.4898 | 1.0459 to 1.4898 | 1 | 1.045858 to 1.095942, 1.138831 to 1.419679 | none |
| 10 | 50.79683 | -- | -- | 456.1401 | 1.4197 | 0.9929 to 1.0959, 1.1388 to 1.4197 | 5 | 0.992906 to 1.042558, 1.161207 to 1.344882 | 1.095942 to 1.138831 |
| 11 | 45.25483 | -- | -- | 456.1401 | 1.3449 | 0.9461 to 1.0426, 1.1612 to 1.3449 | 8 | 0.946132 to 0.991371, 1.161207 to 1.280712 | 1.042558 to 1.133696 |
| 12 | 40.31747 | -- | -- | 406.3747 | 1.2807 | 0.9059 to 0.9914, 1.1337 to 1.2807 | 9 | 0.905936 to 0.929166, 1.154518 to 1.193300 | 0.991371 to 1.133696 |
| 13 | 40.31747 | -- | -- | 362.0387 | 1.1933 | 0.8410 to 0.9292, 1.1545 to 1.1933 | 11 | 0.840967 to 0.857262 | 0.929166 to 1.057097, 1.086547 to 1.154518 |
| 14 | 35.91879 | -- | -- | -- | -- | 0.7817 to 0.8573, 1.0571 to 1.0865 | 16 | none | 0.773015 to 0.781748, 0.857262 to 1.057097 |
| 15 | 28.50876 | -- | -- | 32 | 0.7730 | 0.7006 to 0.7730 | 28 | none | 0.773015 to 0.940053, 1.039072 to 1.160905 |
| 16 | 45.25483 | -- | -- | 406.3747 | 1.3136 | 0.9401 to 1.0391, 1.1609 to 1.3136 | 8 | 0.940053 to 0.975231, 1.184477 to 1.226149 | 1.039072 to 1.160905 |
| 17 | 40.31747 | -- | -- | 406.3747 | 1.2261 | 0.8909 to 0.9752, 1.1845 to 1.2261 | 11 | 0.890857 to 0.897749 | 0.975231 to 1.089486, 1.133873 to 1.184477 |
| 18 | 35.91879 | -- | -- | -- | -- | 0.8236 to 0.8977, 1.0895 to 1.1339 | 13 | none | 0.821885 to 0.823613, 0.897749 to 1.089486 |
| 19 | 32 | -- | -- | -- | -- | 0.7616 to 0.8219 | 28 | 0.761607 to 0.761913 | none |
| 20 | 28.50876 | -- | -- | 32 | 0.7619 | 0.7049 to 0.7619 | 29 | none | 0.680482 to 0.704903 |
| 21 | 25.39842 | -- | -- | -- | -- | 0.6248 to 0.6805 | 31 | none | 0.572875 to 0.624773 |
| 22 | 20.15874 | -- | -- | -- | -- | 0.5303 to 0.5729 | 33 | none | 0.465035 to 0.530303 |
| 23 | 14.25438 | -- | -- | 16 | 0.4650 | 0.4300 to 0.4650 | 36 | none | 0.465035 to 0.754799 |
| 24 | 32 | -- | -- | -- | -- | 0.7548 to 0.8297 | 28 | none | 0.739973 to 0.754799 |
| 25 | 25.39842 | -- | -- | 28.50876 | 0.7400 | 0.6820 to 0.7400 | 30 | none | 0.645673 to 0.682007 |
| 26 | 22.62742 | -- | -- | -- | -- | 0.5964 to 0.6457 | 32 | none | 0.539097 to 0.596355 |
| 27 | 17.95939 | -- | -- | -- | -- | 0.4946 to 0.5391 | 34 | none | 0.451132 to 0.494590 |
| 28 | 14.25438 | -- | -- | -- | -- | 0.4155 to 0.4511 | 36 | none | 0.325830 to 0.415538 |
| 29 | 8.979696 | -- | -- | 10.07937 | 0.3258 | 0.2965 to 0.3258 | 40 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 46 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, low resistors, −40 °C, 2.97 V

Record [`20261227-012950-904b495`](records/20261227-012950-904b495.md), 1472 points, 1976 s on the fleet.

- Top frequency on a lock range: **3.0387 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2087 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1045 points pass the provisional crossing and amplitude rule. The top is 3.0387 GHz at code 0 and 724 µA (the top-frequency bench: 3.0346 GHz at 813 µA). The minima lie between 22.6 µA (code 30) and 161 µA (codes 1 to 12 and 16), the maxima lie between 64 µA (code 30) and 724 µA (codes 0 to 2). There is no gap: the codes' spans meet down to 0.2087 GHz, at code 30 and 22.6 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 9 points outside the ratings are code 30, from 575 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.827 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 143.6751 | 1.9615 | 724.0773 | 3.0387 | 1.9614 to 3.0387 | 0 | 1.961425 to 2.963100 | none |
| 1 | 50.79683 | 161.2699 | 1.9077 | 724.0773 | 2.9631 | 1.9077 to 2.9631 | 0 | 1.907747 to 2.879783 | none |
| 2 | 50.79683 | 161.2699 | 1.8484 | 724.0773 | 2.8798 | 1.8484 to 2.8798 | 0 | 1.848369 to 2.791165 | none |
| 3 | 50.79683 | 161.2699 | 1.7824 | 645.0796 | 2.7912 | 1.7824 to 2.7912 | 0 | 1.782367 to 2.725855 | none |
| 4 | 50.79683 | 161.2699 | 1.7354 | 645.0796 | 2.7259 | 1.7353 to 2.7259 | 0 | 1.735323 to 2.621717 | none |
| 5 | 45.25483 | 161.2699 | 1.6560 | 645.0796 | 2.6217 | 1.6560 to 2.6217 | 0 | 1.656043 to 2.510102 | none |
| 6 | 45.25483 | 161.2699 | 1.5673 | 574.7006 | 2.5101 | 1.5673 to 2.5101 | 0 | 1.567293 to 2.386318 | none |
| 7 | 40.31747 | 161.2699 | 1.4688 | 574.7006 | 2.3863 | 1.4688 to 2.3863 | 0 | 1.771831 to 2.386318 | none |
| 8 | 50.79683 | 161.2699 | 1.7718 | 645.0796 | 2.7643 | 1.7718 to 2.7643 | 0 | 1.771831 to 2.662333 | none |
| 9 | 45.25483 | 161.2699 | 1.6970 | 645.0796 | 2.6623 | 1.6970 to 2.6623 | 0 | 1.696964 to 2.551216 | none |
| 10 | 45.25483 | 161.2699 | 1.6133 | 574.7006 | 2.5512 | 1.6133 to 2.5512 | 0 | 1.613266 to 2.429612 | none |
| 11 | 45.25483 | 161.2699 | 1.5201 | 574.7006 | 2.4296 | 1.5201 to 2.4296 | 0 | 1.520126 to 2.335440 | none |
| 12 | 40.31747 | 161.2699 | 1.4550 | 512 | 2.3354 | 1.4550 to 2.3354 | 0 | 1.454980 to 2.187750 | none |
| 13 | 40.31747 | 143.6751 | 1.3464 | 512 | 2.1878 | 1.3464 to 2.1878 | 0 | 1.346440 to 2.025590 | none |
| 14 | 35.91879 | 143.6751 | 1.2263 | 456.1401 | 2.0256 | 1.2263 to 2.0256 | 0 | 1.226350 to 1.845205 | none |
| 15 | 32 | 128 | 1.0938 | 406.3747 | 1.8452 | 1.0938 to 1.8452 | 0 | 1.509633 to 1.845205 | none |
| 16 | 40.31747 | 161.2699 | 1.5096 | 512 | 2.3799 | 1.5096 to 2.3799 | 0 | 1.509633 to 2.236067 | none |
| 17 | 40.31747 | 143.6751 | 1.4080 | 512 | 2.2361 | 1.4080 to 2.2361 | 0 | 1.407963 to 2.074945 | none |
| 18 | 35.91879 | 143.6751 | 1.2919 | 456.1401 | 2.0749 | 1.2919 to 2.0749 | 0 | 1.291908 to 1.896380 | none |
| 19 | 32 | 128 | 1.1666 | 406.3747 | 1.8964 | 1.1666 to 1.8964 | 0 | 1.166620 to 1.760572 | none |
| 20 | 32 | 128 | 1.0817 | 362.0387 | 1.7606 | 1.0817 to 1.7606 | 0 | 1.081669 to 1.554572 | none |
| 21 | 28.50876 | 101.5937 | 0.9357 | 322.5398 | 1.5546 | 0.9357 to 1.5546 | 0 | 0.935661 to 1.333866 | none |
| 22 | 22.62742 | 90.50967 | 0.7773 | 256 | 1.3339 | 0.7773 to 1.3339 | 0 | 0.777270 to 1.097488 | none |
| 23 | 17.95939 | 71.83757 | 0.6101 | 203.1873 | 1.0975 | 0.6101 to 1.0975 | 0 | none | 1.097488 to 1.155785 |
| 24 | 32 | 128 | 1.1558 | 362.0387 | 1.8090 | 1.1558 to 1.8090 | 0 | 1.155785 to 1.609219 | none |
| 25 | 28.50876 | 114.035 | 1.0168 | 322.5398 | 1.6092 | 1.0168 to 1.6092 | 0 | 1.016763 to 1.388925 | none |
| 26 | 25.39842 | 90.50967 | 0.8684 | 287.3503 | 1.3889 | 0.8684 to 1.3889 | 0 | 0.868379 to 1.157592 | none |
| 27 | 20.15874 | 80.63495 | 0.7022 | 228.0701 | 1.1576 | 0.7022 to 1.1576 | 0 | 0.702175 to 0.982421 | none |
| 28 | 16 | 64 | 0.5878 | 181.0193 | 0.9824 | 0.5878 to 0.9824 | 0 | 0.587775 to 0.713360 | none |
| 29 | 11.31371 | 45.25483 | 0.4041 | 128 | 0.7134 | 0.4041 to 0.7134 | 0 | 0.404104 to 0.406044 | none |
| 30 | 8 | 22.62742 | 0.2087 | 64 | 0.4060 | 0.2087 to 0.4060 | 9 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, low resistors, −40 °C, 3.30 V

Record [`20261227-015224-904b495`](records/20261227-015224-904b495.md), 1472 points, 1490 s on the fleet.

- Top frequency on a lock range: **3.3707 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2367 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1032 points pass the provisional crossing and amplitude rule. The top is 3.3707 GHz at code 0 and 813 µA (the top-frequency bench: 3.3707 GHz at 813 µA). The minima lie between 25.4 µA (code 30) and 161 µA (codes 4 to 7, 9 to 13, 16 and 17), the maxima lie between 80.6 µA (code 30) and 813 µA (codes 0 to 3 and 8). There is no gap: the codes' spans meet down to 0.2367 GHz, at code 30 and 25.4 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 5 points outside the ratings are code 30, from 912 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.66 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 143.6751 | 2.0718 | 812.7493 | 3.3707 | 2.0718 to 3.3707 | 0 | 2.071813 to 3.299209 | none |
| 1 | 57.01752 | 143.6751 | 2.0221 | 812.7493 | 3.2992 | 2.0221 to 3.2992 | 0 | 2.022089 to 3.218591 | none |
| 2 | 50.79683 | 143.6751 | 1.9671 | 812.7493 | 3.2186 | 1.9671 to 3.2186 | 0 | 1.967085 to 3.128269 | none |
| 3 | 50.79683 | 143.6751 | 1.9059 | 812.7493 | 3.1283 | 1.9059 to 3.1283 | 0 | 1.905896 to 3.059698 | none |
| 4 | 50.79683 | 161.2699 | 1.8606 | 724.0773 | 3.0597 | 1.8606 to 3.0597 | 0 | 1.860650 to 2.957397 | none |
| 5 | 50.79683 | 161.2699 | 1.7850 | 724.0773 | 2.9574 | 1.7850 to 2.9574 | 0 | 1.784959 to 2.840920 | none |
| 6 | 45.25483 | 161.2699 | 1.6993 | 724.0773 | 2.8409 | 1.6993 to 2.8409 | 0 | 1.699338 to 2.715818 | none |
| 7 | 45.25483 | 161.2699 | 1.6022 | 645.0796 | 2.7158 | 1.6022 to 2.7158 | 0 | 1.896592 to 2.715818 | none |
| 8 | 50.79683 | 143.6751 | 1.8966 | 812.7493 | 3.0995 | 1.8966 to 3.0995 | 0 | 1.896592 to 3.000747 | none |
| 9 | 50.79683 | 161.2699 | 1.8261 | 724.0773 | 3.0007 | 1.8261 to 3.0007 | 0 | 1.826150 to 2.887888 | none |
| 10 | 45.25483 | 161.2699 | 1.7460 | 724.0773 | 2.8879 | 1.7460 to 2.8879 | 0 | 1.745988 to 2.763083 | none |
| 11 | 45.25483 | 161.2699 | 1.6552 | 645.0796 | 2.7631 | 1.6552 to 2.7631 | 0 | 1.655233 to 2.667008 | none |
| 12 | 45.25483 | 161.2699 | 1.5881 | 645.0796 | 2.6670 | 1.5881 to 2.6670 | 0 | 1.588058 to 2.515627 | none |
| 13 | 40.31747 | 161.2699 | 1.4775 | 574.7006 | 2.5156 | 1.4775 to 2.5156 | 0 | 1.477544 to 2.343880 | none |
| 14 | 35.91879 | 143.6751 | 1.3533 | 574.7006 | 2.3439 | 1.3533 to 2.3439 | 0 | 1.353339 to 2.152442 | none |
| 15 | 35.91879 | 128 | 1.2167 | 512 | 2.1524 | 1.2167 to 2.1524 | 0 | 1.644990 to 2.152442 | none |
| 16 | 45.25483 | 161.2699 | 1.6450 | 645.0796 | 2.7200 | 1.6450 to 2.7200 | 0 | 1.644990 to 2.567169 | none |
| 17 | 40.31747 | 161.2699 | 1.5414 | 574.7006 | 2.5670 | 1.5414 to 2.5672 | 0 | 1.541377 to 2.402124 | none |
| 18 | 40.31747 | 143.6751 | 1.4259 | 574.7006 | 2.4021 | 1.4259 to 2.4021 | 0 | 1.425901 to 2.213085 | none |
| 19 | 35.91879 | 143.6751 | 1.2946 | 512 | 2.2131 | 1.2946 to 2.2131 | 0 | 1.294631 to 2.060297 | none |
| 20 | 32 | 128 | 1.1995 | 456.1401 | 2.0603 | 1.1995 to 2.0603 | 0 | 1.199510 to 1.828461 | none |
| 21 | 28.50876 | 114.035 | 1.0436 | 406.3747 | 1.8285 | 1.0436 to 1.8285 | 0 | 1.043644 to 1.580189 | none |
| 22 | 25.39842 | 101.5937 | 0.8732 | 322.5398 | 1.5802 | 0.8732 to 1.5802 | 0 | 0.873166 to 1.307378 | none |
| 23 | 20.15874 | 80.63495 | 0.6873 | 256 | 1.3074 | 0.6873 to 1.3074 | 0 | 1.285841 to 1.307378 | none |
| 24 | 32 | 143.6751 | 1.2858 | 456.1401 | 2.1218 | 1.2858 to 2.1218 | 0 | 1.285841 to 1.895428 | none |
| 25 | 28.50876 | 128 | 1.1380 | 406.3747 | 1.8954 | 1.1380 to 1.8954 | 0 | 1.138022 to 1.643120 | none |
| 26 | 25.39842 | 101.5937 | 0.9747 | 362.0387 | 1.6431 | 0.9747 to 1.6431 | 0 | 0.974741 to 1.378145 | none |
| 27 | 20.15874 | 90.50967 | 0.7948 | 287.3503 | 1.3781 | 0.7948 to 1.3781 | 0 | 0.794837 to 1.167709 | none |
| 28 | 17.95939 | 71.83757 | 0.6639 | 228.0701 | 1.1677 | 0.6639 to 1.1677 | 0 | 0.663950 to 0.852660 | none |
| 29 | 12.69921 | 50.79683 | 0.4578 | 161.2699 | 0.8527 | 0.4578 to 0.8527 | 0 | 0.457801 to 0.490497 | none |
| 30 | 8 | 25.39842 | 0.2367 | 80.63495 | 0.4905 | 0.2367 to 0.4905 | 5 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, low resistors, 25 °C, 2.97 V

Record [`20261227-015601-904b495`](records/20261227-015601-904b495.md), 1472 points, 1343 s on the fleet.

- Top frequency on a lock range: **2.7624 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1790 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1008 points pass the provisional crossing and amplitude rule. The top is 2.7624 GHz at code 0 and 724 µA (the top-frequency bench: 2.7614 GHz at 2048 µA). The minima lie between 18 µA (code 30) and 181 µA (codes 0 to 4 and 8), the maxima lie between 57 µA (code 30) and 724 µA (codes 0 and 1). There is no gap: the codes' spans meet down to 0.1790 GHz, at code 30 and 18 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 3 points outside the ratings are code 30, from 1290 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.313 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 71.83757 | 181.0193 | 1.9298 | 724.0773 | 2.7624 | 1.9298 to 2.7624 | 0 | 1.929840 to 2.684901 | none |
| 1 | 71.83757 | 181.0193 | 1.8687 | 724.0773 | 2.6849 | 1.8687 to 2.6849 | 0 | 1.868665 to 2.602464 | none |
| 2 | 64 | 181.0193 | 1.8021 | 645.0796 | 2.6025 | 1.8021 to 2.6025 | 0 | 1.802143 to 2.515508 | none |
| 3 | 64 | 181.0193 | 1.7298 | 645.0796 | 2.5155 | 1.7298 to 2.5155 | 0 | 1.729761 to 2.449752 | none |
| 4 | 64 | 181.0193 | 1.6783 | 645.0796 | 2.4498 | 1.6783 to 2.4498 | 0 | 1.678262 to 2.351133 | none |
| 5 | 57.01752 | 161.2699 | 1.5957 | 574.7006 | 2.3511 | 1.5957 to 2.3511 | 0 | 1.595691 to 2.243341 | none |
| 6 | 57.01752 | 161.2699 | 1.5034 | 574.7006 | 2.2433 | 1.5034 to 2.2433 | 0 | 1.503363 to 2.128015 | none |
| 7 | 50.79683 | 161.2699 | 1.4041 | 512 | 2.1280 | 1.4041 to 2.1280 | 0 | 1.707119 to 2.128015 | none |
| 8 | 64 | 181.0193 | 1.7071 | 645.0796 | 2.4737 | 1.7071 to 2.4737 | 0 | 1.707119 to 2.375176 | none |
| 9 | 57.01752 | 161.2699 | 1.6272 | 574.7006 | 2.3752 | 1.6272 to 2.3752 | 0 | 1.627247 to 2.266781 | none |
| 10 | 57.01752 | 161.2699 | 1.5386 | 574.7006 | 2.2668 | 1.5386 to 2.2668 | 0 | 1.538574 to 2.151114 | none |
| 11 | 50.79683 | 161.2699 | 1.4430 | 512 | 2.1511 | 1.4430 to 2.1511 | 0 | 1.442957 to 2.059276 | none |
| 12 | 50.79683 | 161.2699 | 1.3774 | 456.1401 | 2.0593 | 1.3774 to 2.0593 | 0 | 1.377407 to 1.924563 | none |
| 13 | 45.25483 | 143.6751 | 1.2661 | 456.1401 | 1.9246 | 1.2661 to 1.9246 | 0 | 1.266070 to 1.779177 | none |
| 14 | 40.31747 | 128 | 1.1489 | 406.3747 | 1.7792 | 1.1489 to 1.7792 | 0 | 1.148914 to 1.622239 | none |
| 15 | 35.91879 | 114.035 | 1.0231 | 362.0387 | 1.6222 | 1.0231 to 1.6222 | 0 | 1.419916 to 1.622239 | none |
| 16 | 50.79683 | 161.2699 | 1.4199 | 456.1401 | 2.0836 | 1.4199 to 2.0836 | 0 | 1.419916 to 1.948617 | none |
| 17 | 45.25483 | 143.6751 | 1.3132 | 456.1401 | 1.9486 | 1.3132 to 1.9486 | 0 | 1.313156 to 1.802764 | none |
| 18 | 40.31747 | 128 | 1.2009 | 406.3747 | 1.8028 | 1.2009 to 1.8028 | 0 | 1.200861 to 1.645793 | none |
| 19 | 35.91879 | 128 | 1.0794 | 362.0387 | 1.6458 | 1.0794 to 1.6458 | 0 | 1.079365 to 1.528029 | none |
| 20 | 35.91879 | 114.035 | 0.9913 | 322.5398 | 1.5280 | 0.9913 to 1.5280 | 0 | 0.991267 to 1.352075 | none |
| 21 | 28.50876 | 101.5937 | 0.8559 | 287.3503 | 1.3521 | 0.8559 to 1.3521 | 0 | 0.855938 to 1.168538 | none |
| 22 | 25.39842 | 80.63495 | 0.7084 | 228.0701 | 1.1685 | 0.7084 to 1.1685 | 0 | 0.708432 to 0.970280 | none |
| 23 | 17.95939 | 64 | 0.5560 | 181.0193 | 0.9703 | 0.5560 to 0.9703 | 0 | none | 0.970280 to 1.050199 |
| 24 | 35.91879 | 114.035 | 1.0502 | 322.5398 | 1.5524 | 1.0502 to 1.5524 | 0 | 1.050199 to 1.377325 | none |
| 25 | 32 | 101.5937 | 0.9160 | 287.3503 | 1.3773 | 0.9160 to 1.3773 | 0 | 0.916039 to 1.190493 | none |
| 26 | 25.39842 | 80.63495 | 0.7754 | 228.0701 | 1.1905 | 0.7754 to 1.1905 | 0 | 0.775402 to 0.993867 | none |
| 27 | 20.15874 | 64 | 0.6239 | 203.1873 | 0.9939 | 0.6239 to 0.9939 | 0 | 0.623905 to 0.845997 | none |
| 28 | 16 | 57.01752 | 0.5165 | 161.2699 | 0.8460 | 0.5165 to 0.8460 | 0 | 0.516519 to 0.617075 | none |
| 29 | 10.07937 | 35.91879 | 0.3516 | 114.035 | 0.6171 | 0.3516 to 0.6171 | 0 | 0.351576 to 0.355740 | none |
| 30 | 8 | 17.95939 | 0.1790 | 57.01752 | 0.3557 | 0.1790 to 0.3557 | 3 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, low resistors, 25 °C, 3.30 V

Record [`20261227-015602-904b495`](records/20261227-015602-904b495.md), 1472 points, 1377 s on the fleet.

- Top frequency on a lock range: **3.0885 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2045 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 990 points pass the provisional crossing and amplitude rule. The top is 3.0885 GHz at code 0 and 813 µA (the top-frequency bench: 3.0885 GHz at 813 µA). The minima lie between 20.2 µA (code 30) and 181 µA (codes 2 to 5), the maxima lie between 71.8 µA (code 30) and 813 µA (codes 0 to 2). There is no gap: the codes' spans meet down to 0.2045 GHz, at code 30 and 20.2 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 1 point outside the ratings is code 30, at 2048 µA, where the tail devices' junctions are forward-biased by up to 0.0534 mV; counting it changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 71.83757 | 161.2699 | 2.0682 | 812.7493 | 3.0885 | 2.0682 to 3.0885 | 0 | 2.068210 to 3.011674 | none |
| 1 | 71.83757 | 161.2699 | 2.0102 | 812.7493 | 3.0117 | 2.0102 to 3.0117 | 0 | 2.010180 to 2.928060 | none |
| 2 | 71.83757 | 181.0193 | 1.9467 | 812.7493 | 2.9281 | 1.9467 to 2.9281 | 0 | 1.946728 to 2.838459 | none |
| 3 | 64 | 181.0193 | 1.8772 | 724.0773 | 2.8385 | 1.8772 to 2.8385 | 0 | 1.877191 to 2.770904 | none |
| 4 | 64 | 181.0193 | 1.8260 | 724.0773 | 2.7709 | 1.8260 to 2.7709 | 0 | 1.825963 to 2.669282 | none |
| 5 | 64 | 181.0193 | 1.7444 | 724.0773 | 2.6693 | 1.7444 to 2.6693 | 0 | 1.744374 to 2.560093 | none |
| 6 | 57.01752 | 161.2699 | 1.6543 | 645.0796 | 2.5601 | 1.6543 to 2.5601 | 0 | 1.654345 to 2.441151 | none |
| 7 | 57.01752 | 161.2699 | 1.5540 | 645.0796 | 2.4412 | 1.5540 to 2.4412 | 0 | 1.854128 to 2.441151 | none |
| 8 | 64 | 161.2699 | 1.8541 | 724.0773 | 2.7967 | 1.8541 to 2.7967 | 0 | 1.854128 to 2.695656 | none |
| 9 | 64 | 161.2699 | 1.7758 | 724.0773 | 2.6957 | 1.7758 to 2.6957 | 0 | 1.775764 to 2.586484 | none |
| 10 | 57.01752 | 161.2699 | 1.6891 | 645.0796 | 2.5865 | 1.6891 to 2.5865 | 0 | 1.689108 to 2.467289 | none |
| 11 | 57.01752 | 161.2699 | 1.5931 | 645.0796 | 2.4673 | 1.5931 to 2.4673 | 0 | 1.593146 to 2.372414 | none |
| 12 | 50.79683 | 161.2699 | 1.5225 | 574.7006 | 2.3724 | 1.5225 to 2.3724 | 0 | 1.522539 to 2.228779 | none |
| 13 | 50.79683 | 161.2699 | 1.4115 | 574.7006 | 2.2288 | 1.4115 to 2.2288 | 0 | 1.411492 to 2.074119 | none |
| 14 | 45.25483 | 143.6751 | 1.2865 | 512 | 2.0741 | 1.2865 to 2.0741 | 0 | 1.286488 to 1.903338 | none |
| 15 | 40.31747 | 128 | 1.1518 | 456.1401 | 1.9033 | 1.1518 to 1.9033 | 0 | 1.566354 to 1.903338 | none |
| 16 | 50.79683 | 161.2699 | 1.5664 | 574.7006 | 2.4007 | 1.5664 to 2.4007 | 0 | 1.566354 to 2.256354 | none |
| 17 | 50.79683 | 161.2699 | 1.4597 | 574.7006 | 2.2564 | 1.4597 to 2.2564 | 0 | 1.459674 to 2.100948 | none |
| 18 | 45.25483 | 143.6751 | 1.3403 | 512 | 2.1009 | 1.3403 to 2.1009 | 0 | 1.340294 to 1.929624 | none |
| 19 | 40.31747 | 128 | 1.2116 | 456.1401 | 1.9296 | 1.2116 to 1.9296 | 0 | 1.211604 to 1.793702 | none |
| 20 | 35.91879 | 128 | 1.1168 | 406.3747 | 1.7937 | 1.1168 to 1.7937 | 0 | 1.116783 to 1.594368 | none |
| 21 | 32 | 114.035 | 0.9687 | 362.0387 | 1.5944 | 0.9687 to 1.5944 | 0 | 0.968734 to 1.385476 | none |
| 22 | 25.39842 | 90.50967 | 0.8054 | 287.3503 | 1.3855 | 0.8054 to 1.3855 | 0 | 0.805352 to 1.156979 | none |
| 23 | 20.15874 | 71.83757 | 0.6339 | 228.0701 | 1.1570 | 0.6339 to 1.1570 | 0 | none | 1.156979 to 1.179916 |
| 24 | 40.31747 | 128 | 1.1799 | 406.3747 | 1.8214 | 1.1799 to 1.8214 | 0 | 1.179916 to 1.622523 | none |
| 25 | 32 | 114.035 | 1.0352 | 362.0387 | 1.6225 | 1.0352 to 1.6225 | 0 | 1.035249 to 1.410417 | none |
| 26 | 28.50876 | 90.50967 | 0.8807 | 287.3503 | 1.4104 | 0.8807 to 1.4104 | 0 | 0.880669 to 1.182530 | none |
| 27 | 22.62742 | 80.63495 | 0.7108 | 256 | 1.1825 | 0.7108 to 1.1825 | 0 | 0.710773 to 1.004207 | none |
| 28 | 17.95939 | 64 | 0.5878 | 203.1873 | 1.0042 | 0.5878 to 1.0042 | 0 | 0.587840 to 0.737106 | none |
| 29 | 11.31371 | 40.31747 | 0.4020 | 143.6751 | 0.7371 | 0.4020 to 0.7371 | 0 | 0.402028 to 0.429137 | none |
| 30 | 8 | 20.15874 | 0.2045 | 71.83757 | 0.4291 | 0.2045 to 0.4291 | 1 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, low resistors, 25 °C, 3.63 V

Record [`20261227-020445-904b495`](records/20261227-020445-904b495.md), 1472 points, 1371 s on the fleet.

- Top frequency on a lock range: **3.3784 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.9959 GHz**, at load code 22.
- Gaps: 4.
  - From 0.3217 GHz (code 30) up to 0.5621 GHz (code 29): 240.4517 MHz that no code reaches on a lock range.
  - From 0.6085 GHz (code 29) up to 0.7763 GHz (code 28): 167.8766 MHz that no code reaches on a lock range.
  - From 0.9038 GHz (code 23) up to 0.9084 GHz (code 27): 4.5698 MHz that no code reaches on a lock range.
  - From 0.9897 GHz (code 27) up to 0.9959 GHz (code 22): 6.2162 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 971 points pass the provisional crossing and amplitude rule. The top is 3.3784 GHz at code 0 and 912 µA (the top-frequency bench: 3.3772 GHz at 1024 µA). The minima lie at 161 µA (codes 0 to 13, 16 and 17), the maxima lie between 14.3 µA (code 29) and 912 µA (codes 0 to 3). Codes 14, 15 and 18 to 30 have no minimum inside the grid. Codes 22, 23, 26 to 28 and 30 have no maximum inside the grid. The spans break 4 times, so the lowest frequency reached without a gap from the top is 0.9959 GHz, at code 22 and 50.8 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 274 points outside the ratings are codes 14, 15 and 18 to 30, from 10.1 to 2048 µA, where the take-off pair's drains, the `clk` outputs, reach 3.6377 V, 7.73 mV above the 3.63 V supply, and their |Vds| reaches 3.6319 V; the worst excursions: xr3_vsub 3.6377 V, xr4_vsub 3.6377 V; counting them, the lowest frequency reached without a gap from the top is 0.2288 GHz, at code 30 and 22.6 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 80.63495 | 161.2699 | 2.1824 | 912.2803 | 3.3784 | 2.1824 to 3.3784 | 0 | 2.182369 to 3.304247 | none |
| 1 | 71.83757 | 161.2699 | 2.1267 | 912.2803 | 3.3042 | 2.1267 to 3.3042 | 0 | 2.126673 to 3.222065 | none |
| 2 | 71.83757 | 161.2699 | 2.0659 | 912.2803 | 3.2221 | 2.0659 to 3.2221 | 0 | 2.065882 to 3.131676 | none |
| 3 | 71.83757 | 161.2699 | 1.9992 | 912.2803 | 3.1317 | 1.9992 to 3.1317 | 0 | 1.999214 to 3.060760 | none |
| 4 | 71.83757 | 161.2699 | 1.9485 | 812.7493 | 3.0608 | 1.9485 to 3.0608 | 0 | 1.948484 to 2.959114 | none |
| 5 | 64 | 161.2699 | 1.8695 | 812.7493 | 2.9591 | 1.8695 to 2.9591 | 0 | 1.869509 to 2.846465 | none |
| 6 | 64 | 161.2699 | 1.7816 | 812.7493 | 2.8465 | 1.7816 to 2.8465 | 0 | 1.781590 to 2.727252 | none |
| 7 | 57.01752 | 161.2699 | 1.6832 | 724.0773 | 2.7273 | 1.6832 to 2.7273 | 0 | 1.976212 to 2.727252 | none |
| 8 | 71.83757 | 161.2699 | 1.9762 | 812.7493 | 3.0872 | 1.9762 to 3.0872 | 0 | 1.976212 to 2.987495 | none |
| 9 | 64 | 161.2699 | 1.9005 | 812.7493 | 2.9875 | 1.9005 to 2.9875 | 0 | 1.900529 to 2.875753 | none |
| 10 | 64 | 161.2699 | 1.8165 | 812.7493 | 2.8758 | 1.8165 to 2.8758 | 0 | 1.816513 to 2.756627 | none |
| 11 | 57.01752 | 161.2699 | 1.7227 | 724.0773 | 2.7566 | 1.7227 to 2.7566 | 0 | 1.722747 to 2.656232 | none |
| 12 | 57.01752 | 161.2699 | 1.6506 | 724.0773 | 2.6562 | 1.6506 to 2.6562 | 0 | 1.650564 to 2.513359 | none |
| 13 | 50.79683 | 161.2699 | 1.5370 | 645.0796 | 2.5134 | 1.5370 to 2.5134 | 0 | 1.537042 to 2.351817 | none |
| 14 | 45.25483 | -- | -- | 574.7006 | 2.3518 | 1.4195 to 2.3518 | 4 | 1.419463 to 1.441843, 1.643217 to 2.171894 | none |
| 15 | 40.31747 | -- | -- | 512 | 2.1719 | 1.2993 to 1.4418, 1.6432 to 2.1719 | 8 | 1.695095 to 2.171894 | 1.441843 to 1.643217 |
| 16 | 57.01752 | 161.2699 | 1.6951 | 724.0773 | 2.6887 | 1.6951 to 2.6887 | 0 | 1.695095 to 2.545137 | none |
| 17 | 50.79683 | 161.2699 | 1.5873 | 645.0796 | 2.5451 | 1.5873 to 2.5451 | 0 | 1.587262 to 2.381770 | none |
| 18 | 50.79683 | -- | -- | 574.7006 | 2.3818 | 1.4681 to 2.3818 | 3 | 1.468095 to 1.503544, 1.595041 to 2.199586 | none |
| 19 | 45.25483 | -- | -- | 512 | 2.1996 | 1.3618 to 1.5035, 1.5950 to 2.1996 | 7 | 1.361843 to 1.418315, 1.633004 to 2.046124 | 1.503544 to 1.595041 |
| 20 | 40.31747 | -- | -- | 512 | 2.0461 | 1.2871 to 1.4183, 1.6330 to 2.0461 | 10 | 1.655850 to 1.831966 | 1.262448 to 1.287136, 1.418315 to 1.633004 |
| 21 | 35.91879 | -- | -- | 406.3747 | 1.8320 | 1.1531 to 1.2624, 1.6559 to 1.8320 | 13 | none | 1.096925 to 1.153059, 1.262448 to 1.507014, 1.598665 to 1.655850 |
| 22 | 28.50876 | -- | -- | -- | -- | 0.9959 to 1.0969, 1.5070 to 1.5987 | 16 | none | 0.903789 to 0.995885, 1.096925 to 1.507014 |
| 23 | 22.62742 | -- | -- | -- | -- | 0.8269 to 0.9038 | 32 | none | 0.903789 to 1.339029, 1.481316 to 1.682138 |
| 24 | 40.31747 | -- | -- | 512 | 2.0789 | 1.3390 to 1.4813, 1.6821 to 2.0789 | 9 | 1.339029 to 1.341583, 1.694525 to 1.859416 | 1.481316 to 1.682138 |
| 25 | 35.91879 | -- | -- | 456.1401 | 1.8594 | 1.2116 to 1.3416, 1.6945 to 1.8594 | 12 | none | 1.170391 to 1.211621, 1.341583 to 1.534187, 1.631179 to 1.694525 |
| 26 | 32 | -- | -- | -- | -- | 1.0642 to 1.1704, 1.5342 to 1.6312 | 15 | none | 0.989669 to 1.064238, 1.170391 to 1.534187 |
| 27 | 25.39842 | -- | -- | -- | -- | 0.9084 to 0.9897 | 31 | none | 0.852294 to 0.908359 |
| 28 | 20.15874 | -- | -- | -- | -- | 0.7763 to 0.8523 | 33 | none | 0.608462 to 0.776339 |
| 29 | 12.69921 | -- | -- | 14.25438 | 0.6085 | 0.5621 to 0.6085 | 37 | none | 0.321689 to 0.562141 |
| 30 | 8 | -- | -- | -- | -- | 0.3116 to 0.3217 | 44 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, low resistors, 125 °C, 2.97 V

Record [`20261227-020654-904b495`](records/20261227-020654-904b495.md), 1472 points, 1340 s on the fleet.

- Top frequency on a lock range: **2.4491 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1511 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 974 points pass the provisional crossing and amplitude rule. The top is 2.4491 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.4491 GHz at 2048 µA). The minima lie between 14.3 µA (code 30) and 181 µA (codes 0 to 2), the maxima lie between 45.3 µA (code 30) and 1290 µA (code 4). Codes 1 to 3 have no maximum inside the grid. There is no gap: the codes' spans meet down to 0.1511 GHz, at code 30 and 14.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 5.01 % under it. No oscillating point is outside the ratings.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 90.50967 | 181.0193 | 1.8148 | 101.5937 | 1.9104 | 1.8148 to 2.4491 | 0 | 1.814774 to 2.374248 | none |
| 1 | 90.50967 | 181.0193 | 1.7502 | -- | -- | 1.7502 to 2.3742 | 0 | 1.750168 to 2.294786 | none |
| 2 | 90.50967 | 181.0193 | 1.6823 | -- | -- | 1.6823 to 2.2948 | 0 | 1.682303 to 2.210090 | none |
| 3 | 80.63495 | 161.2699 | 1.6100 | -- | -- | 1.6100 to 2.2101 | 0 | 1.609966 to 2.145006 | none |
| 4 | 80.63495 | 161.2699 | 1.5566 | 1290.159 | 2.1450 | 1.5566 to 2.1450 | 0 | 1.556633 to 2.056804 | none |
| 5 | 71.83757 | 161.2699 | 1.4758 | 574.7006 | 2.0568 | 1.4758 to 2.0568 | 0 | 1.475771 to 1.963981 | none |
| 6 | 71.83757 | 143.6751 | 1.3906 | 512 | 1.9640 | 1.3906 to 1.9640 | 0 | 1.390597 to 1.864743 | none |
| 7 | 64 | 143.6751 | 1.2979 | 456.1401 | 1.8647 | 1.2979 to 1.8647 | 0 | 1.569800 to 1.864743 | none |
| 8 | 80.63495 | 161.2699 | 1.5698 | 574.7006 | 2.1481 | 1.5698 to 2.1481 | 0 | 1.569800 to 2.058753 | none |
| 9 | 71.83757 | 161.2699 | 1.4910 | 512 | 2.0588 | 1.4910 to 2.0588 | 0 | 1.490962 to 1.964409 | none |
| 10 | 64 | 143.6751 | 1.4071 | 512 | 1.9644 | 1.4071 to 1.9644 | 0 | 1.407085 to 1.863836 | none |
| 11 | 64 | 143.6751 | 1.3166 | 456.1401 | 1.8638 | 1.3166 to 1.8638 | 0 | 1.316636 to 1.784184 | none |
| 12 | 57.01752 | 128 | 1.2539 | 406.3747 | 1.7842 | 1.2539 to 1.7842 | 0 | 1.253945 to 1.671626 | none |
| 13 | 50.79683 | 128 | 1.1528 | 406.3747 | 1.6716 | 1.1528 to 1.6716 | 0 | 1.152828 to 1.552183 | none |
| 14 | 45.25483 | 114.035 | 1.0470 | 362.0387 | 1.5522 | 1.0470 to 1.5522 | 0 | 1.046957 to 1.425202 | none |
| 15 | 40.31747 | 101.5937 | 0.9351 | 322.5398 | 1.4252 | 0.9351 to 1.4252 | 0 | 1.276260 to 1.425202 | none |
| 16 | 57.01752 | 128 | 1.2763 | 406.3747 | 1.7839 | 1.2763 to 1.7839 | 0 | 1.276260 to 1.667336 | none |
| 17 | 50.79683 | 128 | 1.1773 | 362.0387 | 1.6673 | 1.1773 to 1.6673 | 0 | 1.177299 to 1.545777 | none |
| 18 | 45.25483 | 114.035 | 1.0732 | 362.0387 | 1.5458 | 1.0732 to 1.5458 | 0 | 1.073188 to 1.416975 | none |
| 19 | 40.31747 | 101.5937 | 0.9630 | 322.5398 | 1.4170 | 0.9630 to 1.4170 | 0 | 0.963042 to 1.318486 | none |
| 20 | 35.91879 | 90.50967 | 0.8860 | 287.3503 | 1.3185 | 0.8860 to 1.3185 | 0 | 0.886042 to 1.175697 | none |
| 21 | 32 | 80.63495 | 0.7633 | 256 | 1.1757 | 0.7633 to 1.1757 | 0 | 0.763283 to 1.027427 | none |
| 22 | 25.39842 | 71.83757 | 0.6377 | 203.1873 | 1.0274 | 0.6377 to 1.0274 | 0 | 0.637705 to 0.866784 | none |
| 23 | 20.15874 | 50.79683 | 0.5042 | 161.2699 | 0.8668 | 0.5042 to 0.8668 | 0 | none | 0.866784 to 0.917817 |
| 24 | 35.91879 | 90.50967 | 0.9178 | 287.3503 | 1.3097 | 0.9178 to 1.3097 | 0 | 0.917817 to 1.166241 | none |
| 25 | 32 | 80.63495 | 0.7959 | 228.0701 | 1.1662 | 0.7959 to 1.1662 | 0 | 0.795853 to 1.016261 | none |
| 26 | 25.39842 | 71.83757 | 0.6690 | 203.1873 | 1.0163 | 0.6690 to 1.0163 | 0 | 0.668983 to 0.854816 | none |
| 27 | 20.15874 | 57.01752 | 0.5357 | 161.2699 | 0.8548 | 0.5357 to 0.8548 | 0 | 0.535676 to 0.726787 | none |
| 28 | 16 | 45.25483 | 0.4407 | 128 | 0.7268 | 0.4407 to 0.7268 | 0 | 0.440699 to 0.537746 | none |
| 29 | 10.07937 | 28.50876 | 0.2976 | 90.50967 | 0.5377 | 0.2976 to 0.5377 | 0 | 0.297590 to 0.315571 | none |
| 30 | 8 | 14.25438 | 0.1511 | 45.25483 | 0.3156 | 0.1511 to 0.3156 | 0 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, low resistors, 125 °C, 3.30 V

Record [`20261227-022002-904b495`](records/20261227-022002-904b495.md), 1472 points, 1513 s on the fleet.

- Top frequency on a lock range: **2.7541 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1726 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 947 points pass the provisional crossing and amplitude rule. The top is 2.7541 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.7541 GHz at 2048 µA). The minima lie between 16 µA (code 30) and 203 µA (code 0), the maxima lie between 57 µA (code 30) and 724 µA (codes 5 and 8). Codes 0 to 4 have no maximum inside the grid. There is no gap: the codes' spans meet down to 0.1726 GHz, at code 30 and 16 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. No oscillating point is outside the ratings.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 101.5937 | 203.1873 | 1.9806 | -- | -- | 1.9806 to 2.7541 | 0 | 1.980613 to 2.678801 | none |
| 1 | 101.5937 | 181.0193 | 1.9174 | -- | -- | 1.9174 to 2.6788 | 0 | 1.917367 to 2.599257 | none |
| 2 | 90.50967 | 181.0193 | 1.8493 | -- | -- | 1.8493 to 2.5993 | 0 | 1.849303 to 2.514779 | none |
| 3 | 90.50967 | 181.0193 | 1.7770 | -- | -- | 1.7770 to 2.5148 | 0 | 1.777013 to 2.447293 | none |
| 4 | 90.50967 | 181.0193 | 1.7238 | -- | -- | 1.7238 to 2.4473 | 0 | 1.723816 to 2.351640 | none |
| 5 | 80.63495 | 161.2699 | 1.6429 | 724.0773 | 2.3496 | 1.6429 to 2.3516 | 0 | 1.642932 to 2.254289 | none |
| 6 | 71.83757 | 161.2699 | 1.5547 | 645.0796 | 2.2543 | 1.5547 to 2.2543 | 0 | 1.554739 to 2.151767 | none |
| 7 | 71.83757 | 161.2699 | 1.4616 | 574.7006 | 2.1518 | 1.4616 to 2.1518 | 0 | 1.734020 to 2.151767 | none |
| 8 | 80.63495 | 181.0193 | 1.7340 | 724.0773 | 2.4414 | 1.7340 to 2.4444 | 0 | 1.734020 to 2.350273 | none |
| 9 | 80.63495 | 161.2699 | 1.6540 | 645.0796 | 2.3503 | 1.6540 to 2.3503 | 0 | 1.654001 to 2.252743 | none |
| 10 | 71.83757 | 161.2699 | 1.5678 | 645.0796 | 2.2527 | 1.5678 to 2.2527 | 0 | 1.567773 to 2.148568 | none |
| 11 | 71.83757 | 161.2699 | 1.4768 | 574.7006 | 2.1486 | 1.4768 to 2.1486 | 0 | 1.476845 to 2.062811 | none |
| 12 | 64 | 143.6751 | 1.4079 | 512 | 2.0628 | 1.4079 to 2.0628 | 0 | 1.407858 to 1.943253 | none |
| 13 | 57.01752 | 143.6751 | 1.3039 | 512 | 1.9433 | 1.3039 to 1.9433 | 0 | 1.303872 to 1.814698 | none |
| 14 | 50.79683 | 128 | 1.1911 | 456.1401 | 1.8147 | 1.1911 to 1.8147 | 0 | 1.191067 to 1.676113 | none |
| 15 | 45.25483 | 114.035 | 1.0709 | 406.3747 | 1.6761 | 1.0709 to 1.6761 | 0 | 1.426800 to 1.676113 | none |
| 16 | 64 | 143.6751 | 1.4268 | 512 | 2.0598 | 1.4268 to 2.0598 | 0 | 1.426800 to 1.935384 | none |
| 17 | 57.01752 | 143.6751 | 1.3252 | 456.1401 | 1.9354 | 1.3252 to 1.9354 | 0 | 1.325204 to 1.803416 | none |
| 18 | 50.79683 | 128 | 1.2142 | 456.1401 | 1.8034 | 1.2142 to 1.8034 | 0 | 1.214197 to 1.661683 | none |
| 19 | 45.25483 | 114.035 | 1.0960 | 406.3747 | 1.6617 | 1.0960 to 1.6617 | 0 | 1.096001 to 1.547833 | none |
| 20 | 40.31747 | 101.5937 | 1.0104 | 362.0387 | 1.5478 | 1.0104 to 1.5478 | 0 | 1.010419 to 1.386931 | none |
| 21 | 35.91879 | 90.50967 | 0.8760 | 322.5398 | 1.3869 | 0.8760 to 1.3869 | 0 | 0.875973 to 1.218645 | none |
| 22 | 28.50876 | 80.63495 | 0.7336 | 256 | 1.2186 | 0.7336 to 1.2186 | 0 | 0.733644 to 1.034746 | none |
| 23 | 22.62742 | 64 | 0.5839 | 203.1873 | 1.0347 | 0.5839 to 1.0347 | 0 | none | 1.034746 to 1.039714 |
| 24 | 40.31747 | 101.5937 | 1.0397 | 362.0387 | 1.5315 | 1.0397 to 1.5315 | 0 | 1.039714 to 1.369981 | none |
| 25 | 35.91879 | 90.50967 | 0.9068 | 287.3503 | 1.3700 | 0.9068 to 1.3700 | 0 | 0.906801 to 1.198208 | none |
| 26 | 28.50876 | 80.63495 | 0.7646 | 256 | 1.1982 | 0.7646 to 1.1982 | 0 | 0.764634 to 1.013090 | none |
| 27 | 22.62742 | 64 | 0.6143 | 203.1873 | 1.0131 | 0.6143 to 1.0131 | 0 | 0.614296 to 0.860042 | none |
| 28 | 17.95939 | 50.79683 | 0.5048 | 161.2699 | 0.8600 | 0.5048 to 0.8600 | 0 | 0.504815 to 0.640257 | none |
| 29 | 11.31371 | 32 | 0.3424 | 114.035 | 0.6403 | 0.3424 to 0.6403 | 0 | 0.342370 to 0.379372 | none |
| 30 | 8 | 16 | 0.1726 | 57.01752 | 0.3794 | 0.1726 to 0.3794 | 0 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, low resistors, −40 °C, 2.97 V

Record [`20261227-033259-22d3943`](records/20261227-033259-22d3943.md), 1472 points, 1366 s on the fleet.

- Top frequency on a lock range: **2.3405 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.3078 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2838 GHz (code 30) up to 0.3078 GHz (code 29): 23.9975 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1071 points pass the provisional crossing and amplitude rule. The top is 2.3405 GHz at code 0 and 645 µA (the top-frequency bench: 2.3405 GHz at 645 µA). The minima lie between 20.2 µA (code 30) and 203 µA (codes 0 to 3 and 8), the maxima lie between 57 µA (code 30) and 645 µA (codes 0 and 1). The spans break once, so the lowest frequency reached without a gap from the top is 0.3078 GHz, at code 29 and 40.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 9.22 % under it. The 20 points outside the ratings are codes 29 and 30, from 228 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.46 mV; the take-off tail devices' junctions are forward-biased by up to 0.345 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 50.79683 | 203.1873 | 1.6436 | 645.0796 | 2.3405 | 1.6436 to 2.3405 | 0 | 1.643613 to 2.267866 | none |
| 1 | 50.79683 | 203.1873 | 1.5831 | 645.0796 | 2.2679 | 1.5831 to 2.2679 | 0 | 1.583100 to 2.189115 | none |
| 2 | 50.79683 | 203.1873 | 1.5172 | 574.7006 | 2.1891 | 1.5172 to 2.1891 | 0 | 1.517201 to 2.106429 | none |
| 3 | 45.25483 | 203.1873 | 1.4464 | 574.7006 | 2.1064 | 1.4464 to 2.1064 | 0 | 1.446373 to 2.041594 | none |
| 4 | 45.25483 | 181.0193 | 1.3974 | 574.7006 | 2.0416 | 1.3974 to 2.0416 | 0 | 1.397411 to 1.945158 | none |
| 5 | 45.25483 | 181.0193 | 1.3136 | 512 | 1.9452 | 1.3136 to 1.9452 | 0 | 1.313563 to 1.836452 | none |
| 6 | 40.31747 | 181.0193 | 1.2266 | 456.1401 | 1.8365 | 1.2266 to 1.8365 | 0 | 1.226592 to 1.720689 | none |
| 7 | 40.31747 | 161.2699 | 1.1298 | 456.1401 | 1.7207 | 1.1298 to 1.7207 | 0 | 1.452874 to 1.720689 | none |
| 8 | 45.25483 | 203.1873 | 1.4529 | 574.7006 | 2.0957 | 1.4529 to 2.0957 | 0 | 1.452874 to 2.000195 | none |
| 9 | 45.25483 | 181.0193 | 1.3756 | 512 | 2.0002 | 1.3756 to 2.0002 | 0 | 1.375634 to 1.895068 | none |
| 10 | 40.31747 | 181.0193 | 1.2914 | 512 | 1.8951 | 1.2914 to 1.8951 | 0 | 1.291391 to 1.783080 | none |
| 11 | 40.31747 | 161.2699 | 1.2031 | 456.1401 | 1.7831 | 1.2031 to 1.7831 | 0 | 1.203064 to 1.693889 | none |
| 12 | 35.91879 | 161.2699 | 1.1384 | 406.3747 | 1.6939 | 1.1384 to 1.6939 | 0 | 1.138367 to 1.565218 | none |
| 13 | 35.91879 | 143.6751 | 1.0379 | 406.3747 | 1.5652 | 1.0379 to 1.5652 | 0 | 1.037870 to 1.428257 | none |
| 14 | 32 | 128 | 0.9306 | 362.0387 | 1.4283 | 0.9306 to 1.4283 | 0 | 0.930643 to 1.281685 | none |
| 15 | 28.50876 | 114.035 | 0.8149 | 322.5398 | 1.2817 | 0.8149 to 1.2817 | 0 | 1.212986 to 1.281685 | none |
| 16 | 40.31747 | 161.2699 | 1.2130 | 456.1401 | 1.7591 | 1.2130 to 1.7591 | 0 | 1.212986 to 1.633872 | none |
| 17 | 35.91879 | 161.2699 | 1.1171 | 406.3747 | 1.6339 | 1.1171 to 1.6339 | 0 | 1.117105 to 1.499475 | none |
| 18 | 32 | 143.6751 | 1.0123 | 362.0387 | 1.4995 | 1.0123 to 1.4995 | 0 | 1.012343 to 1.356833 | none |
| 19 | 28.50876 | 128 | 0.9018 | 322.5398 | 1.3568 | 0.9018 to 1.3568 | 0 | 0.901832 to 1.250135 | none |
| 20 | 28.50876 | 114.035 | 0.8260 | 287.3503 | 1.2501 | 0.8260 to 1.2501 | 0 | 0.826039 to 1.092825 | none |
| 21 | 22.62742 | 101.5937 | 0.7039 | 256 | 1.0928 | 0.7039 to 1.0928 | 0 | 0.703948 to 0.927358 | none |
| 22 | 20.15874 | 80.63495 | 0.5756 | 203.1873 | 0.9274 | 0.5756 to 0.9274 | 0 | 0.575598 to 0.749707 | none |
| 23 | 14.25438 | 64 | 0.4421 | 161.2699 | 0.7497 | 0.4421 to 0.7497 | 0 | none | 0.749707 to 0.916328 |
| 24 | 28.50876 | 128 | 0.9163 | 322.5398 | 1.3218 | 0.9163 to 1.3218 | 0 | 0.916328 to 1.165774 | none |
| 25 | 25.39842 | 114.035 | 0.7999 | 287.3503 | 1.1658 | 0.7999 to 1.1658 | 0 | 0.799929 to 1.007576 | none |
| 26 | 22.62742 | 90.50967 | 0.6740 | 228.0701 | 1.0076 | 0.6740 to 1.0076 | 0 | 0.674029 to 0.835232 | none |
| 27 | 17.95939 | 71.83757 | 0.5426 | 181.0193 | 0.8352 | 0.5426 to 0.8352 | 0 | 0.542564 to 0.702048 | none |
| 28 | 14.25438 | 64 | 0.4524 | 161.2699 | 0.7020 | 0.4524 to 0.7020 | 0 | 0.452427 to 0.508076 | none |
| 29 | 10.07937 | 40.31747 | 0.3078 | 101.5937 | 0.5081 | 0.3078 to 0.5081 | 3 | none | 0.283768 to 0.307766 |
| 30 | 8 | 20.15874 | 0.1578 | 57.01752 | 0.2838 | 0.1578 to 0.2838 | 17 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, low resistors, −40 °C, 3.63 V

Record [`20261227-033339-22d3943`](records/20261227-033339-22d3943.md), 1472 points, 1386 s on the fleet.

- Top frequency on a lock range: **2.9238 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **1.1322 GHz**, at load code 15.
- Gaps: 4.
  - From 0.5903 GHz (code 29) up to 0.7173 GHz (code 23): 127.0266 MHz that no code reaches on a lock range.
  - From 0.8127 GHz (code 28) up to 0.8729 GHz (code 27): 60.1837 MHz that no code reaches on a lock range.
  - From 0.9786 GHz (code 22) up to 1.0069 GHz (code 26): 28.3140 MHz that no code reaches on a lock range.
  - From 1.1294 GHz (code 21) up to 1.1322 GHz (code 15): 2.7661 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 1041 points pass the provisional crossing and amplitude rule. The top is 2.9238 GHz at code 0 and 912 µA (the top-frequency bench: 2.9164 GHz at 813 µA). The minima lie between 144 µA (codes 0 and 1) and 203 µA (code 5), the maxima lie between 12.7 µA (code 29) and 912 µA (code 0). Codes 6, 7 and 11 to 29 have no minimum inside the grid. Codes 21 to 23, 26 and 28 have no maximum inside the grid. The spans break 4 times, so the lowest frequency reached without a gap from the top is 1.1322 GHz, at code 15 and 64 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 400 points outside the ratings are codes 6, 7 and 11 to 30, from 8.98 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.14 mV; the take-off tail devices' junctions are forward-biased by up to 0.0967 mV; the take-off pair's drains, the `clk` outputs, reach 3.6415 V, 0.0115 V above the 3.63 V supply, and their |Vds| reaches 3.6360 V; the worst excursions: xr3_vsub 3.6415 V, xr4_vsub 3.6415 V; counting them, the lowest frequency reached without a gap from the top is 0.2050 GHz, at code 30 and 25.4 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 143.6751 | 1.8722 | 912.2803 | 2.9238 | 1.8722 to 2.9238 | 0 | 1.872163 to 2.850585 | none |
| 1 | 57.01752 | 143.6751 | 1.8218 | 812.7493 | 2.8506 | 1.8218 to 2.8506 | 0 | 1.821836 to 2.774601 | none |
| 2 | 50.79683 | 161.2699 | 1.7655 | 812.7493 | 2.7746 | 1.7655 to 2.7746 | 0 | 1.765488 to 2.688786 | none |
| 3 | 50.79683 | 181.0193 | 1.7012 | 812.7493 | 2.6888 | 1.7012 to 2.6888 | 0 | 1.701181 to 2.618284 | none |
| 4 | 50.79683 | 181.0193 | 1.6511 | 812.7493 | 2.6183 | 1.6511 to 2.6183 | 0 | 1.651094 to 2.519841 | none |
| 5 | 45.25483 | 203.1873 | 1.5708 | 724.0773 | 2.5198 | 1.5708 to 2.5198 | 0 | 1.570766 to 2.410209 | none |
| 6 | 45.25483 | -- | -- | 724.0773 | 2.4102 | 1.4869 to 2.4102 | 3 | 1.486931 to 1.556157, 1.559894 to 2.289838 | none |
| 7 | 40.31747 | -- | -- | 645.0796 | 2.2898 | 1.4057 to 1.5562, 1.5599 to 2.2898 | 6 | 1.707091 to 2.289838 | 1.556157 to 1.559894 |
| 8 | 50.79683 | 181.0193 | 1.7071 | 812.7493 | 2.6810 | 1.7071 to 2.6810 | 0 | 1.707091 to 2.582843 | none |
| 9 | 50.79683 | 181.0193 | 1.6344 | 724.0773 | 2.5828 | 1.6344 to 2.5828 | 0 | 1.634438 to 2.480214 | none |
| 10 | 45.25483 | 181.0193 | 1.5524 | 724.0773 | 2.4802 | 1.5524 to 2.4802 | 0 | 1.552447 to 2.359420 | none |
| 11 | 45.25483 | -- | -- | 724.0773 | 2.3594 | 1.4731 to 2.3594 | 5 | 1.473086 to 1.571223, 1.574098 to 2.264823 | none |
| 12 | 40.31747 | -- | -- | 645.0796 | 2.2648 | 1.4135 to 1.5712, 1.5741 to 2.2648 | 6 | 1.413535 to 1.477241, 1.607947 to 2.120668 | 1.571223 to 1.574098 |
| 13 | 40.31747 | -- | -- | 574.7006 | 2.1207 | 1.3286 to 1.4772, 1.6079 to 2.1207 | 9 | 1.328628 to 1.378440, 1.649967 to 1.958150 | 1.477241 to 1.607947 |
| 14 | 35.91879 | -- | -- | 512 | 1.9581 | 1.2363 to 1.3784, 1.6500 to 1.9581 | 12 | 1.236264 to 1.259660, 1.649967 to 1.780516 | 1.378440 to 1.593466 |
| 15 | 32 | -- | -- | 456.1401 | 1.7805 | 1.1322 to 1.2597, 1.5935 to 1.7805 | 14 | 1.593466 to 1.780516 | 1.259660 to 1.483057 |
| 16 | 45.25483 | -- | -- | 645.0796 | 2.3424 | 1.4831 to 2.3424 | 5 | 1.483057 to 1.561383, 1.666156 to 2.201227 | none |
| 17 | 40.31747 | -- | -- | 645.0796 | 2.2012 | 1.4028 to 1.5614, 1.6662 to 2.2012 | 8 | 1.402770 to 1.452851, 1.666156 to 2.047496 | 1.561383 to 1.606826 |
| 18 | 35.91879 | -- | -- | 574.7006 | 2.0475 | 1.3174 to 1.4529, 1.6068 to 2.0475 | 10 | 1.317425 to 1.345723, 1.644477 to 1.874734 | 1.452851 to 1.606826 |
| 19 | 32 | -- | -- | 512 | 1.8747 | 1.2237 to 1.3457, 1.6445 to 1.8747 | 13 | 1.223654 to 1.270408, 1.644477 to 1.730312 | 1.345723 to 1.596405 |
| 20 | 32 | -- | -- | 456.1401 | 1.7303 | 1.1447 to 1.2704, 1.5964 to 1.7303 | 14 | none | 1.129409 to 1.144706, 1.270408 to 1.433392, 1.491531 to 1.596405 |
| 21 | 28.50876 | -- | -- | -- | -- | 1.0241 to 1.1294, 1.4334 to 1.4915 | 19 | none | 0.978594 to 1.024106, 1.129409 to 1.433392 |
| 22 | 22.62742 | -- | -- | -- | -- | 0.8980 to 0.9786 | 32 | none | 0.791545 to 0.898047 |
| 23 | 17.95939 | -- | -- | -- | -- | 0.7173 to 0.7915 | 34 | none | 0.791545 to 1.238308, 1.358745 to 1.655876 |
| 24 | 32 | -- | -- | 512 | 1.8229 | 1.2383 to 1.3587, 1.6559 to 1.8229 | 13 | none | 1.237023 to 1.238308, 1.358745 to 1.532376, 1.630378 to 1.655876 |
| 25 | 28.50876 | -- | -- | 32 | 1.2370 | 1.1324 to 1.2370, 1.5324 to 1.6304 | 16 | none | 1.110532 to 1.132412, 1.237023 to 1.532376 |
| 26 | 25.39842 | -- | -- | -- | -- | 1.0069 to 1.1105 | 30 | none | 0.933584 to 1.006908 |
| 27 | 20.15874 | -- | -- | 22.62742 | 0.9336 | 0.8729 to 0.9336 | 33 | none | 0.812685 to 0.872869 |
| 28 | 17.95939 | -- | -- | -- | -- | 0.7558 to 0.8127 | 35 | none | 0.590254 to 0.755797 |
| 29 | 11.31371 | -- | -- | 12.69921 | 0.5903 | 0.5432 to 0.5903 | 38 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 45 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, low resistors, 25 °C, 2.97 V

Record [`20261227-033359-22d3943`](records/20261227-033359-22d3943.md), 1472 points, 1785 s on the fleet.

- Top frequency on a lock range: **2.0991 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2670 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2490 GHz (code 30) up to 0.2670 GHz (code 29): 18.0115 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1040 points pass the provisional crossing and amplitude rule. The top is 2.0991 GHz at code 0 and 645 µA (the top-frequency bench: 2.0991 GHz at 645 µA). The minima lie between 16 µA (code 30) and 203 µA (codes 0 to 3), the maxima lie between 45.3 µA (code 30) and 645 µA (code 0). The spans break once, so the lowest frequency reached without a gap from the top is 0.2670 GHz, at code 29 and 35.9 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 18.58 % under it. The 13 points outside the ratings are code 30, from 362 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.88 mV; the take-off tail devices' junctions are forward-biased by up to 0.198 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 64 | 203.1873 | 1.5785 | 645.0796 | 2.0991 | 1.5785 to 2.0991 | 0 | 1.578521 to 2.028274 | none |
| 1 | 64 | 203.1873 | 1.5142 | 574.7006 | 2.0283 | 1.5142 to 2.0283 | 0 | 1.514179 to 1.952047 | none |
| 2 | 64 | 203.1873 | 1.4456 | 574.7006 | 1.9520 | 1.4456 to 1.9520 | 0 | 1.445639 to 1.871122 | none |
| 3 | 57.01752 | 203.1873 | 1.3741 | 512 | 1.8711 | 1.3741 to 1.8711 | 0 | 1.374096 to 1.808764 | none |
| 4 | 57.01752 | 181.0193 | 1.3212 | 512 | 1.8088 | 1.3212 to 1.8088 | 0 | 1.321226 to 1.717853 | none |
| 5 | 50.79683 | 181.0193 | 1.2387 | 456.1401 | 1.7179 | 1.2387 to 1.7179 | 0 | 1.238740 to 1.618391 | none |
| 6 | 50.79683 | 161.2699 | 1.1528 | 406.3747 | 1.6184 | 1.1528 to 1.6184 | 0 | 1.152827 to 1.515631 | none |
| 7 | 45.25483 | 161.2699 | 1.0609 | 406.3747 | 1.5156 | 1.0609 to 1.5156 | 0 | 1.370071 to 1.515631 | none |
| 8 | 57.01752 | 181.0193 | 1.3701 | 512 | 1.8475 | 1.3701 to 1.8475 | 0 | 1.370071 to 1.756687 | none |
| 9 | 50.79683 | 181.0193 | 1.2903 | 456.1401 | 1.7567 | 1.2903 to 1.7567 | 0 | 1.290295 to 1.658795 | none |
| 10 | 50.79683 | 181.0193 | 1.2096 | 456.1401 | 1.6588 | 1.2096 to 1.6588 | 0 | 1.209567 to 1.557718 | none |
| 11 | 45.25483 | 161.2699 | 1.1184 | 406.3747 | 1.5577 | 1.1184 to 1.5577 | 0 | 1.118394 to 1.479425 | none |
| 12 | 45.25483 | 143.6751 | 1.0592 | 362.0387 | 1.4794 | 1.0592 to 1.4794 | 0 | 1.059216 to 1.365794 | none |
| 13 | 40.31747 | 143.6751 | 0.9604 | 362.0387 | 1.3658 | 0.9604 to 1.3658 | 0 | 0.960352 to 1.248719 | none |
| 14 | 35.91879 | 128 | 0.8578 | 322.5398 | 1.2487 | 0.8578 to 1.2487 | 0 | 0.857763 to 1.124965 | none |
| 15 | 32 | 114.035 | 0.7522 | 287.3503 | 1.1250 | 0.7522 to 1.1250 | 0 | 1.118266 to 1.124965 | none |
| 16 | 45.25483 | 161.2699 | 1.1183 | 406.3747 | 1.5211 | 1.1183 to 1.5211 | 0 | 1.118266 to 1.411360 | none |
| 17 | 40.31747 | 143.6751 | 1.0239 | 362.0387 | 1.4114 | 1.0239 to 1.4114 | 0 | 1.023850 to 1.295531 | none |
| 18 | 35.91879 | 128 | 0.9252 | 322.5398 | 1.2955 | 0.9252 to 1.2955 | 0 | 0.925228 to 1.173665 | none |
| 19 | 32 | 114.035 | 0.8208 | 287.3503 | 1.1737 | 0.8208 to 1.1737 | 0 | 0.820795 to 1.083177 | none |
| 20 | 28.50876 | 101.5937 | 0.7498 | 256 | 1.0832 | 0.7498 to 1.0832 | 0 | 0.749755 to 0.949423 | none |
| 21 | 25.39842 | 90.50967 | 0.6359 | 228.0701 | 0.9494 | 0.6359 to 0.9494 | 0 | 0.635917 to 0.811576 | none |
| 22 | 20.15874 | 71.83757 | 0.5194 | 181.0193 | 0.8116 | 0.5194 to 0.8116 | 0 | 0.519425 to 0.662438 | none |
| 23 | 14.25438 | 57.01752 | 0.4001 | 143.6751 | 0.6624 | 0.4001 to 0.6624 | 0 | none | 0.662438 to 0.821248 |
| 24 | 32 | 114.035 | 0.8212 | 256 | 1.1279 | 0.8212 to 1.1279 | 0 | 0.821248 to 1.000103 | none |
| 25 | 28.50876 | 101.5937 | 0.7127 | 228.0701 | 1.0001 | 0.7127 to 1.0001 | 0 | 0.712667 to 0.861180 | none |
| 26 | 22.62742 | 80.63495 | 0.5956 | 203.1873 | 0.8612 | 0.5956 to 0.8612 | 0 | 0.595614 to 0.716491 | none |
| 27 | 17.95939 | 64 | 0.4756 | 161.2699 | 0.7165 | 0.4756 to 0.7165 | 0 | 0.475614 to 0.606333 | none |
| 28 | 14.25438 | 50.79683 | 0.3933 | 128 | 0.6063 | 0.3933 to 0.6063 | 0 | 0.393304 to 0.438673 | none |
| 29 | 8.979696 | 35.91879 | 0.2670 | 90.50967 | 0.4387 | 0.2670 to 0.4387 | 0 | none | 0.248973 to 0.266984 |
| 30 | 8 | 16 | 0.1356 | 45.25483 | 0.2490 | 0.1356 to 0.2490 | 13 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, low resistors, 25 °C, 3.30 V

Record [`20261227-033419-22d3943`](records/20261227-033419-22d3943.md), 1472 points, 1519 s on the fleet.

- Top frequency on a lock range: **2.3954 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.3075 GHz**, at load code 29.
- Gaps: 1.
  - From 0.3058 GHz (code 30) up to 0.3075 GHz (code 29): 1.6924 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1014 points pass the provisional crossing and amplitude rule. The top is 2.3954 GHz at code 0 and 724 µA (the top-frequency bench: 2.3940 GHz at 813 µA). The minima lie between 20.2 µA (code 30) and 203 µA (codes 0 to 4, 8 and 9), the maxima lie between 57 µA (code 30) and 724 µA (codes 0 to 2). The spans break once, so the lowest frequency reached without a gap from the top is 0.3075 GHz, at code 29 and 40.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 7.09 % under it. The 8 points outside the ratings are code 30, from 645 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.753 mV; the take-off tail devices' junctions are forward-biased by up to 0.0482 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 71.83757 | 203.1873 | 1.7305 | 724.0773 | 2.3954 | 1.7305 to 2.3954 | 0 | 1.730487 to 2.323728 | none |
| 1 | 71.83757 | 203.1873 | 1.6690 | 724.0773 | 2.3237 | 1.6690 to 2.3237 | 0 | 1.668963 to 2.246274 | none |
| 2 | 64 | 203.1873 | 1.6020 | 724.0773 | 2.2463 | 1.6020 to 2.2463 | 0 | 1.601962 to 2.165208 | none |
| 3 | 64 | 203.1873 | 1.5291 | 645.0796 | 2.1652 | 1.5291 to 2.1652 | 0 | 1.529111 to 2.099671 | none |
| 4 | 57.01752 | 203.1873 | 1.4757 | 645.0796 | 2.0997 | 1.4757 to 2.0997 | 0 | 1.475738 to 2.006156 | none |
| 5 | 57.01752 | 181.0193 | 1.3937 | 574.7006 | 2.0062 | 1.3937 to 2.0062 | 0 | 1.393739 to 1.901632 | none |
| 6 | 50.79683 | 181.0193 | 1.3019 | 574.7006 | 1.9016 | 1.3019 to 1.9016 | 0 | 1.301879 to 1.792642 | none |
| 7 | 50.79683 | 181.0193 | 1.2068 | 512 | 1.7926 | 1.2068 to 1.7926 | 0 | 1.523829 to 1.792642 | none |
| 8 | 64 | 203.1873 | 1.5238 | 645.0796 | 2.1415 | 1.5238 to 2.1415 | 0 | 1.523829 to 2.048459 | none |
| 9 | 57.01752 | 203.1873 | 1.4457 | 574.7006 | 2.0485 | 1.4457 to 2.0485 | 0 | 1.445720 to 1.946418 | none |
| 10 | 57.01752 | 181.0193 | 1.3593 | 574.7006 | 1.9464 | 1.3593 to 1.9464 | 0 | 1.359324 to 1.838503 | none |
| 11 | 50.79683 | 181.0193 | 1.2668 | 512 | 1.8385 | 1.2668 to 1.8385 | 0 | 1.266842 to 1.749197 | none |
| 12 | 45.25483 | 161.2699 | 1.2001 | 456.1401 | 1.7492 | 1.2001 to 1.7492 | 0 | 1.200130 to 1.624370 | none |
| 13 | 45.25483 | 161.2699 | 1.0955 | 456.1401 | 1.6244 | 1.0955 to 1.6244 | 0 | 1.095497 to 1.492231 | none |
| 14 | 40.31747 | 143.6751 | 0.9829 | 406.3747 | 1.4922 | 0.9829 to 1.4922 | 0 | 0.982917 to 1.350781 | none |
| 15 | 35.91879 | 128 | 0.8646 | 362.0387 | 1.3508 | 0.8646 to 1.3508 | 0 | 1.265090 to 1.350781 | none |
| 16 | 50.79683 | 181.0193 | 1.2651 | 512 | 1.7967 | 1.2651 to 1.7967 | 0 | 1.265090 to 1.675100 | none |
| 17 | 45.25483 | 161.2699 | 1.1637 | 456.1401 | 1.6751 | 1.1637 to 1.6751 | 0 | 1.163673 to 1.544489 | none |
| 18 | 40.31747 | 143.6751 | 1.0571 | 406.3747 | 1.5445 | 1.0571 to 1.5445 | 0 | 1.057120 to 1.405406 | none |
| 19 | 35.91879 | 128 | 0.9430 | 362.0387 | 1.4054 | 0.9430 to 1.4054 | 0 | 0.943014 to 1.296522 | none |
| 20 | 32 | 114.035 | 0.8624 | 322.5398 | 1.2965 | 0.8624 to 1.2965 | 0 | 0.862379 to 1.141778 | none |
| 21 | 28.50876 | 101.5937 | 0.7334 | 287.3503 | 1.1418 | 0.7334 to 1.1418 | 0 | 0.733416 to 0.980285 | none |
| 22 | 22.62742 | 80.63495 | 0.6020 | 228.0701 | 0.9803 | 0.6020 to 0.9803 | 0 | 0.602044 to 0.805692 | none |
| 23 | 16 | 64 | 0.4627 | 181.0193 | 0.8057 | 0.4627 to 0.8057 | 0 | none | 0.805692 to 0.941122 |
| 24 | 35.91879 | 128 | 0.9411 | 362.0387 | 1.3458 | 0.9411 to 1.3458 | 0 | 0.941122 to 1.198514 | none |
| 25 | 32 | 114.035 | 0.8189 | 287.3503 | 1.1985 | 0.8189 to 1.1985 | 0 | 0.818892 to 1.037660 | none |
| 26 | 25.39842 | 90.50967 | 0.6894 | 256 | 1.0377 | 0.6894 to 1.0377 | 0 | 0.689426 to 0.868135 | none |
| 27 | 20.15874 | 71.83757 | 0.5526 | 203.1873 | 0.8681 | 0.5526 to 0.8681 | 0 | 0.552623 to 0.732366 | none |
| 28 | 16 | 57.01752 | 0.4567 | 161.2699 | 0.7324 | 0.4567 to 0.7324 | 0 | 0.456738 to 0.533721 | none |
| 29 | 10.07937 | 40.31747 | 0.3075 | 114.035 | 0.5337 | 0.3075 to 0.5337 | 0 | none | 0.305837 to 0.307530 |
| 30 | 8 | 20.15874 | 0.1565 | 57.01752 | 0.3058 | 0.1565 to 0.3058 | 8 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, low resistors, 125 °C, 2.97 V

Record [`20261227-035439-22d3943`](records/20261227-035439-22d3943.md), 1472 points, 1613 s on the fleet.

- Top frequency on a lock range: **1.8241 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2257 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2181 GHz (code 30) up to 0.2257 GHz (code 29): 7.5471 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1013 points pass the provisional crossing and amplitude rule. The top is 1.8241 GHz at code 0 and 575 µA (the top-frequency bench: 1.8237 GHz at 645 µA). The minima lie between 12.7 µA (code 30) and 203 µA (code 0), the maxima lie between 35.9 µA (code 30) and 575 µA (code 0). The spans break once, so the lowest frequency reached without a gap from the top is 0.2257 GHz, at code 29 and 28.5 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 29.25 % under it. The 3 points outside the ratings are code 30, from 1290 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.208 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 80.63495 | 203.1873 | 1.4447 | 574.7006 | 1.8241 | 1.4447 to 1.8241 | 0 | 1.444723 to 1.759905 | none |
| 1 | 80.63495 | 181.0193 | 1.3840 | 512 | 1.7598 | 1.3840 to 1.7599 | 0 | 1.384005 to 1.693217 | none |
| 2 | 71.83757 | 181.0193 | 1.3182 | 512 | 1.6932 | 1.3182 to 1.6932 | 0 | 1.318191 to 1.622571 | none |
| 3 | 71.83757 | 181.0193 | 1.2508 | 456.1401 | 1.6226 | 1.2508 to 1.6226 | 0 | 1.250845 to 1.568189 | none |
| 4 | 64 | 161.2699 | 1.2026 | 456.1401 | 1.5682 | 1.2026 to 1.5682 | 0 | 1.202593 to 1.491362 | none |
| 5 | 64 | 161.2699 | 1.1275 | 406.3747 | 1.4914 | 1.1275 to 1.4914 | 0 | 1.127478 to 1.409225 | none |
| 6 | 57.01752 | 143.6751 | 1.0508 | 362.0387 | 1.4092 | 1.0508 to 1.4092 | 0 | 1.050781 to 1.325136 | none |
| 7 | 50.79683 | 143.6751 | 0.9695 | 362.0387 | 1.3251 | 0.9695 to 1.3251 | 0 | 1.235317 to 1.325136 | none |
| 8 | 71.83757 | 161.2699 | 1.2353 | 456.1401 | 1.5867 | 1.2353 to 1.5867 | 0 | 1.235317 to 1.509611 | none |
| 9 | 64 | 161.2699 | 1.1618 | 406.3747 | 1.5096 | 1.1618 to 1.5096 | 0 | 1.161774 to 1.426829 | none |
| 10 | 57.01752 | 143.6751 | 1.0879 | 362.0387 | 1.4268 | 1.0879 to 1.4268 | 0 | 1.087899 to 1.342824 | none |
| 11 | 50.79683 | 143.6751 | 1.0070 | 362.0387 | 1.3428 | 1.0070 to 1.3428 | 0 | 1.007039 to 1.278171 | none |
| 12 | 50.79683 | 128 | 0.9513 | 322.5398 | 1.2782 | 0.9513 to 1.2782 | 0 | 0.951341 to 1.185729 | none |
| 13 | 45.25483 | 128 | 0.8667 | 287.3503 | 1.1857 | 0.8667 to 1.1857 | 0 | 0.866652 to 1.089420 | none |
| 14 | 40.31747 | 114.035 | 0.7768 | 256 | 1.0894 | 0.7768 to 1.0894 | 0 | 0.776782 to 0.990390 | none |
| 15 | 32 | 90.50967 | 0.6838 | 228.0701 | 0.9904 | 0.6838 to 0.9904 | 0 | none | 0.990390 to 0.993296 |
| 16 | 50.79683 | 143.6751 | 0.9933 | 322.5398 | 1.2965 | 0.9933 to 1.2965 | 0 | 0.993296 to 1.203126 | none |
| 17 | 45.25483 | 128 | 0.9076 | 287.3503 | 1.2031 | 0.9076 to 1.2031 | 0 | 0.907634 to 1.107814 | none |
| 18 | 40.31747 | 114.035 | 0.8193 | 287.3503 | 1.1078 | 0.8193 to 1.1078 | 0 | 0.819307 to 1.008412 | none |
| 19 | 35.91879 | 101.5937 | 0.7277 | 256 | 1.0084 | 0.7277 to 1.0084 | 0 | 0.727720 to 0.933076 | none |
| 20 | 32 | 90.50967 | 0.6624 | 228.0701 | 0.9331 | 0.6624 to 0.9331 | 0 | 0.662356 to 0.824545 | none |
| 21 | 25.39842 | 71.83757 | 0.5664 | 181.0193 | 0.8245 | 0.5664 to 0.8245 | 0 | 0.566446 to 0.712473 | none |
| 22 | 20.15874 | 64 | 0.4643 | 161.2699 | 0.7125 | 0.4643 to 0.7125 | 0 | 0.464337 to 0.591344 | none |
| 23 | 16 | 45.25483 | 0.3601 | 128 | 0.5913 | 0.3601 to 0.5913 | 0 | none | 0.591344 to 0.711182 |
| 24 | 32 | 90.50967 | 0.7112 | 228.0701 | 0.9523 | 0.7112 to 0.9523 | 0 | 0.711182 to 0.844076 | none |
| 25 | 28.50876 | 80.63495 | 0.6128 | 203.1873 | 0.8441 | 0.6128 to 0.8441 | 0 | 0.612766 to 0.732379 | none |
| 26 | 22.62742 | 64 | 0.5124 | 161.2699 | 0.7324 | 0.5124 to 0.7324 | 0 | 0.512357 to 0.612201 | none |
| 27 | 17.95939 | 50.79683 | 0.4072 | 128 | 0.6122 | 0.4072 to 0.6122 | 0 | 0.407214 to 0.517211 | none |
| 28 | 14.25438 | 40.31747 | 0.3340 | 114.035 | 0.5172 | 0.3340 to 0.5172 | 0 | 0.333955 to 0.379004 | none |
| 29 | 8.979696 | 25.39842 | 0.2257 | 71.83757 | 0.3790 | 0.2257 to 0.3790 | 0 | none | 0.218128 to 0.225675 |
| 30 | 8 | 12.69921 | 0.1131 | 35.91879 | 0.2181 | 0.1131 to 0.2181 | 3 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, low resistors, 125 °C, 3.30 V

Record [`20261227-035549-22d3943`](records/20261227-035549-22d3943.md), 1472 points, 1365 s on the fleet.

- Top frequency on a lock range: **2.1009 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1318 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 982 points pass the provisional crossing and amplitude rule. The top is 2.1009 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.1009 GHz at 2048 µA). The minima lie between 14.3 µA (code 30) and 203 µA (codes 0 to 2), the maxima lie between 50.8 µA (code 30) and 1625 µA (code 1). Code 0 has no maximum inside the grid. There is no gap: the codes' spans meet down to 0.1318 GHz, at code 30 and 14.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 18.51 % under it. No oscillating point is outside the ratings.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 90.50967 | 203.1873 | 1.6110 | -- | -- | 1.6110 to 2.1009 | 0 | 1.611010 to 2.031368 | none |
| 1 | 90.50967 | 203.1873 | 1.5491 | 1625.499 | 2.0314 | 1.5491 to 2.0314 | 0 | 1.549126 to 1.961247 | none |
| 2 | 80.63495 | 203.1873 | 1.4842 | 645.0796 | 1.9612 | 1.4842 to 1.9612 | 0 | 1.484151 to 1.887945 | none |
| 3 | 80.63495 | 181.0193 | 1.4153 | 574.7006 | 1.8879 | 1.4153 to 1.8879 | 0 | 1.415299 to 1.830336 | none |
| 4 | 71.83757 | 181.0193 | 1.3631 | 574.7006 | 1.8303 | 1.3631 to 1.8303 | 0 | 1.363109 to 1.748877 | none |
| 5 | 71.83757 | 181.0193 | 1.2863 | 512 | 1.7489 | 1.2863 to 1.7489 | 0 | 1.286325 to 1.662267 | none |
| 6 | 64 | 161.2699 | 1.2049 | 512 | 1.6623 | 1.2049 to 1.6623 | 0 | 1.204871 to 1.571469 | none |
| 7 | 57.01752 | 161.2699 | 1.1182 | 456.1401 | 1.5715 | 1.1182 to 1.5715 | 0 | 1.393148 to 1.571469 | none |
| 8 | 71.83757 | 181.0193 | 1.3931 | 574.7006 | 1.8485 | 1.3931 to 1.8485 | 0 | 1.393148 to 1.766645 | none |
| 9 | 71.83757 | 181.0193 | 1.3185 | 512 | 1.7666 | 1.3185 to 1.7666 | 0 | 1.318483 to 1.679155 | none |
| 10 | 64 | 161.2699 | 1.2398 | 512 | 1.6792 | 1.2398 to 1.6792 | 0 | 1.239816 to 1.587919 | none |
| 11 | 57.01752 | 161.2699 | 1.1549 | 456.1401 | 1.5879 | 1.1549 to 1.5879 | 0 | 1.154900 to 1.513058 | none |
| 12 | 57.01752 | 143.6751 | 1.0937 | 406.3747 | 1.5131 | 1.0937 to 1.5131 | 0 | 1.093738 to 1.410152 | none |
| 13 | 50.79683 | 143.6751 | 1.0003 | 406.3747 | 1.4102 | 1.0003 to 1.4102 | 0 | 1.000341 to 1.303253 | none |
| 14 | 45.25483 | 128 | 0.9013 | 362.0387 | 1.3033 | 0.9013 to 1.3033 | 0 | 0.901317 to 1.190014 | none |
| 15 | 40.31747 | 114.035 | 0.7978 | 322.5398 | 1.1900 | 0.7978 to 1.1900 | 0 | 1.134602 to 1.190014 | none |
| 16 | 57.01752 | 143.6751 | 1.1346 | 406.3747 | 1.5304 | 1.1346 to 1.5304 | 0 | 1.134602 to 1.426856 | none |
| 17 | 50.79683 | 143.6751 | 1.0422 | 406.3747 | 1.4269 | 1.0422 to 1.4269 | 0 | 1.042180 to 1.319652 | none |
| 18 | 45.25483 | 128 | 0.9458 | 362.0387 | 1.3197 | 0.9458 to 1.3197 | 0 | 0.945818 to 1.206330 | none |
| 19 | 40.31747 | 114.035 | 0.8441 | 322.5398 | 1.2063 | 0.8441 to 1.2063 | 0 | 0.844139 to 1.116273 | none |
| 20 | 35.91879 | 101.5937 | 0.7701 | 287.3503 | 1.1163 | 0.7701 to 1.1163 | 0 | 0.770076 to 0.990840 | none |
| 21 | 28.50876 | 90.50967 | 0.6589 | 256 | 0.9908 | 0.6589 to 0.9908 | 0 | 0.658926 to 0.860932 | none |
| 22 | 25.39842 | 71.83757 | 0.5430 | 203.1873 | 0.8609 | 0.5430 to 0.8609 | 0 | 0.542977 to 0.719944 | none |
| 23 | 17.95939 | 57.01752 | 0.4234 | 161.2699 | 0.7199 | 0.4234 to 0.7199 | 0 | none | 0.719944 to 0.821242 |
| 24 | 35.91879 | 114.035 | 0.8212 | 287.3503 | 1.1332 | 0.8212 to 1.1332 | 0 | 0.821242 to 1.008118 | none |
| 25 | 32 | 90.50967 | 0.7105 | 256 | 1.0081 | 0.7105 to 1.0081 | 0 | 0.710450 to 0.877606 | none |
| 26 | 25.39842 | 80.63495 | 0.5961 | 203.1873 | 0.8776 | 0.5961 to 0.8776 | 0 | 0.596050 to 0.736418 | none |
| 27 | 20.15874 | 64 | 0.4765 | 161.2699 | 0.7364 | 0.4765 to 0.7364 | 0 | 0.476524 to 0.622352 | none |
| 28 | 16 | 50.79683 | 0.3887 | 143.6751 | 0.6224 | 0.3887 to 0.6224 | 0 | 0.388665 to 0.458538 | none |
| 29 | 10.07937 | 32 | 0.2605 | 90.50967 | 0.4585 | 0.2605 to 0.4585 | 0 | 0.260477 to 0.266504 | none |
| 30 | 8 | 14.25438 | 0.1318 | 50.79683 | 0.2665 | 0.1318 to 0.2665 | 0 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, low resistors, 125 °C, 3.63 V

Record [`20261227-035649-22d3943`](records/20261227-035649-22d3943.md), 1472 points, 1377 s on the fleet.

- Top frequency on a lock range: **2.3556 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.8231 GHz**, at load code 21.
- Gaps: 4.
  - From 0.4014 GHz (code 29) up to 0.5220 GHz (code 28): 120.5909 MHz that no code reaches on a lock range.
  - From 0.6125 GHz (code 23) up to 0.6258 GHz (code 27): 13.3016 MHz that no code reaches on a lock range.
  - From 0.6844 GHz (code 27) up to 0.6989 GHz (code 22): 14.4786 MHz that no code reaches on a lock range.
  - From 0.8189 GHz (code 26) up to 0.8231 GHz (code 21): 4.2778 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 952 points pass the provisional crossing and amplitude rule. The top is 2.3556 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.3556 GHz at 2048 µA). The minima lie between 181 µA (codes 5 and 9) and 203 µA (codes 0 to 4 and 8), the maxima lie between 22.6 µA (code 23) and 813 µA (code 2). Codes 6, 7 and 10 to 29 have no minimum inside the grid. Codes 0, 1, 13 to 15, 18 to 20, 22 and 25 to 29 have no maximum inside the grid. The spans break 4 times, so the lowest frequency reached without a gap from the top is 0.8231 GHz, at code 21 and 57 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 8.63 % under it. The 493 points outside the ratings are codes 6, 7 and 10 to 30, from 8.98 to 2048 µA, where the take-off pair's drains, the `clk` outputs, reach 3.6397 V, 9.74 mV above the 3.63 V supply, and their |Vds| reaches 3.6315 V; the worst excursions: xr3_vsub 3.6397 V, xr4_vsub 3.6397 V; counting them, the lowest frequency reached without a gap from the top is 0.1495 GHz, at code 30 and 18 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 101.5937 | 203.1873 | 1.7589 | -- | -- | 1.7588 to 2.3556 | 0 | 1.758831 to 2.286765 | none |
| 1 | 101.5937 | 203.1873 | 1.6976 | -- | -- | 1.6976 to 2.2868 | 0 | 1.697579 to 2.213358 | none |
| 2 | 90.50967 | 203.1873 | 1.6324 | 812.7493 | 2.2103 | 1.6324 to 2.2134 | 0 | 1.632443 to 2.136862 | none |
| 3 | 90.50967 | 203.1873 | 1.5632 | 724.0773 | 2.1369 | 1.5632 to 2.1369 | 0 | 1.563244 to 2.075945 | none |
| 4 | 80.63495 | 203.1873 | 1.5106 | 724.0773 | 2.0759 | 1.5106 to 2.0759 | 0 | 1.510579 to 1.993506 | none |
| 5 | 80.63495 | 181.0193 | 1.4326 | 645.0796 | 1.9935 | 1.4326 to 1.9935 | 0 | 1.432623 to 1.472188, 1.541221 to 1.903889 | none |
| 6 | 71.83757 | -- | -- | 645.0796 | 1.9039 | 1.3486 to 1.4722, 1.5412 to 1.9039 | 4 | 1.348590 to 1.372554, 1.562173 to 1.809741 | 1.472188 to 1.541221 |
| 7 | 64 | -- | -- | 574.7006 | 1.8097 | 1.2680 to 1.3726, 1.5622 to 1.8097 | 7 | 1.562173 to 1.809741 | 1.372554 to 1.537803 |
| 8 | 80.63495 | 203.1873 | 1.5378 | 724.0773 | 2.0931 | 1.5378 to 2.0931 | 0 | 1.537803 to 2.010404 | none |
| 9 | 80.63495 | 181.0193 | 1.4622 | 645.0796 | 2.0104 | 1.4622 to 2.0104 | 0 | 1.462205 to 1.501800, 1.505043 to 1.919524 | none |
| 10 | 71.83757 | -- | -- | 645.0796 | 1.9195 | 1.3807 to 1.5018, 1.5050 to 1.9195 | 3 | 1.380703 to 1.407689, 1.586994 to 1.824732 | 1.501800 to 1.505043 |
| 11 | 64 | -- | -- | 574.7006 | 1.8247 | 1.2953 to 1.4077, 1.5870 to 1.8247 | 6 | 1.295301 to 1.357122, 1.629579 to 1.743724 | 1.407689 to 1.586994 |
| 12 | 64 | -- | -- | 512 | 1.7437 | 1.2444 to 1.3571, 1.6296 to 1.7437 | 9 | 1.244412 to 1.266435, 1.629579 to 1.632951 | 1.357122 to 1.585802 |
| 13 | 57.01752 | -- | -- | -- | -- | 1.1529 to 1.2664, 1.5858 to 1.6330 | 11 | 1.152875 to 1.164769 | 1.266435 to 1.463974, 1.481767 to 1.585802 |
| 14 | 50.79683 | -- | -- | -- | -- | 1.0682 to 1.1648, 1.4640 to 1.4818 | 19 | none | 1.051899 to 1.068218, 1.164769 to 1.463974 |
| 15 | 45.25483 | -- | -- | -- | -- | 0.9593 to 1.0519 | 25 | none | 1.051899 to 1.272302, 1.396835 to 1.574902 |
| 16 | 64 | -- | -- | 512 | 1.7599 | 1.2723 to 1.3968, 1.5749 to 1.7599 | 7 | 1.272302 to 1.304649, 1.595650 to 1.647710 | 1.396835 to 1.574902 |
| 17 | 57.01752 | -- | -- | 456.1401 | 1.6477 | 1.1951 to 1.3046, 1.5956 to 1.6477 | 10 | 1.195086 to 1.204030 | 1.304649 to 1.473349, 1.495416 to 1.595650 |
| 18 | 50.79683 | -- | -- | -- | -- | 1.0991 to 1.2040, 1.4733 to 1.4954 | 17 | 1.099118 to 1.102584 | 1.204030 to 1.473349 |
| 19 | 45.25483 | -- | -- | -- | -- | 1.0094 to 1.1026 | 25 | 1.009446 to 1.019611 | none |
| 20 | 40.31747 | -- | -- | -- | -- | 0.9321 to 1.0196 | 26 | none | 0.892387 to 0.932120 |
| 21 | 32 | -- | -- | 35.91879 | 0.8924 | 0.8231 to 0.8924 | 28 | none | 0.763750 to 0.823136 |
| 22 | 28.50876 | -- | -- | -- | -- | 0.6989 to 0.7637 | 30 | none | 0.612518 to 0.698893 |
| 23 | 20.15874 | -- | -- | 22.62742 | 0.6125 | 0.5707 to 0.6125 | 33 | none | 0.612518 to 0.986696 |
| 24 | 40.31747 | -- | -- | 45.25483 | 1.0605 | 0.9867 to 1.0605 | 26 | none | 0.956381 to 0.986696 |
| 25 | 35.91879 | -- | -- | -- | -- | 0.8826 to 0.9564 | 28 | none | 0.818858 to 0.882583 |
| 26 | 28.50876 | -- | -- | -- | -- | 0.7634 to 0.8189 | 30 | none | 0.684415 to 0.763401 |
| 27 | 22.62742 | -- | -- | -- | -- | 0.6258 to 0.6844 | 32 | none | 0.574965 to 0.625820 |
| 28 | 17.95939 | -- | -- | -- | -- | 0.5220 to 0.5750 | 34 | none | 0.401398 to 0.521989 |
| 29 | 11.31371 | -- | -- | -- | -- | 0.3670 to 0.4014 | 38 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 45 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, low resistors, 25 °C, 3.63 V

Record [`20261227-035903-22d3943`](records/20261227-035903-22d3943.md), 1472 points, 1621 s on the fleet.

- Top frequency on a lock range: **2.6615 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **1.0327 GHz**, at load code 25.
- Gaps: 4.
  - From 0.5000 GHz (code 29) up to 0.6405 GHz (code 28): 140.4579 MHz that no code reaches on a lock range.
  - From 0.7058 GHz (code 28) up to 0.7541 GHz (code 27): 48.3458 MHz that no code reaches on a lock range.
  - From 0.8800 GHz (code 22) up to 0.9055 GHz (code 26): 25.4179 MHz that no code reaches on a lock range.
  - From 1.0251 GHz (code 21) up to 1.0327 GHz (code 25): 7.6021 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 997 points pass the provisional crossing and amplitude rule. The top is 2.6615 GHz at code 0 and 813 µA (the top-frequency bench: 2.6615 GHz at 813 µA). The minima lie between 181 µA (codes 0 and 1) and 203 µA (codes 2 to 5, 8 and 9), the maxima lie between 12.7 µA (code 29) and 813 µA (codes 0 to 3). Codes 6, 7 and 10 to 29 have no minimum inside the grid. Codes 19 to 22 and 25 to 28 have no maximum inside the grid. The spans break 4 times, so the lowest frequency reached without a gap from the top is 1.0327 GHz, at code 25 and 57 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 450 points outside the ratings are codes 6, 7 and 10 to 30, from 8.98 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.571 mV; the take-off pair's drains, the `clk` outputs, reach 3.6408 V, 0.0108 V above the 3.63 V supply, and their |Vds| reaches 3.6340 V; the worst excursions: xr3_vsub 3.6408 V, xr4_vsub 3.6408 V; counting them, the lowest frequency reached without a gap from the top is 0.1767 GHz, at code 30 and 22.6 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 71.83757 | 181.0193 | 1.8536 | 812.7493 | 2.6615 | 1.8536 to 2.6615 | 0 | 1.853559 to 2.590331 | none |
| 1 | 71.83757 | 181.0193 | 1.7956 | 812.7493 | 2.5903 | 1.7956 to 2.5903 | 0 | 1.795635 to 2.512915 | none |
| 2 | 71.83757 | 203.1873 | 1.7319 | 812.7493 | 2.5129 | 1.7319 to 2.5129 | 0 | 1.731874 to 2.428959 | none |
| 3 | 64 | 203.1873 | 1.6615 | 812.7493 | 2.4290 | 1.6615 to 2.4290 | 0 | 1.661536 to 2.362869 | none |
| 4 | 64 | 203.1873 | 1.6075 | 724.0773 | 2.3629 | 1.6075 to 2.3629 | 0 | 1.607549 to 2.267363 | none |
| 5 | 57.01752 | 203.1873 | 1.5249 | 724.0773 | 2.2674 | 1.5249 to 2.2674 | 0 | 1.524857 to 2.164481 | none |
| 6 | 57.01752 | -- | -- | 645.0796 | 2.1645 | 1.4414 to 2.1645 | 4 | 1.441367 to 1.485553, 1.573822 to 2.048544 | none |
| 7 | 50.79683 | -- | -- | 645.0796 | 2.0485 | 1.3617 to 1.4856, 1.5738 to 2.0485 | 7 | 1.655287 to 2.048544 | 1.485553 to 1.573822 |
| 8 | 64 | 203.1873 | 1.6553 | 724.0773 | 2.4067 | 1.6553 to 2.4067 | 0 | 1.655287 to 2.313595 | none |
| 9 | 64 | 203.1873 | 1.5775 | 724.0773 | 2.3136 | 1.5775 to 2.3136 | 0 | 1.577501 to 2.210996 | none |
| 10 | 57.01752 | -- | -- | 645.0796 | 2.2110 | 1.4929 to 2.2110 | 2 | 1.492929 to 1.546960, 1.619432 to 2.098747 | none |
| 11 | 57.01752 | -- | -- | 645.0796 | 2.0987 | 1.4134 to 1.5470, 1.6194 to 2.0987 | 6 | 1.413361 to 1.497677, 1.665132 to 2.006008 | 1.546960 to 1.619432 |
| 12 | 50.79683 | -- | -- | 574.7006 | 2.0060 | 1.3526 to 1.4977, 1.6651 to 2.0060 | 8 | 1.352596 to 1.383212, 1.665132 to 1.872586 | 1.497677 to 1.607706 |
| 13 | 45.25483 | -- | -- | 512 | 1.8726 | 1.2687 to 1.3832, 1.6077 to 1.8726 | 10 | 1.268720 to 1.277118, 1.652710 to 1.727144 | 1.383212 to 1.607706 |
| 14 | 40.31747 | -- | -- | 456.1401 | 1.7271 | 1.1777 to 1.2771, 1.6527 to 1.7271 | 13 | none | 1.155984 to 1.177679, 1.277118 to 1.497857, 1.557213 to 1.652710 |
| 15 | 35.91879 | -- | -- | 40.31747 | 1.1560 | 1.0580 to 1.1560, 1.4979 to 1.5572 | 16 | 1.497857 to 1.541997 | 1.155984 to 1.407680, 1.557213 to 1.625683 |
| 16 | 50.79683 | -- | -- | 574.7006 | 2.0570 | 1.4077 to 1.5420, 1.6257 to 2.0570 | 6 | 1.407680 to 1.454590, 1.653235 to 1.925315 | 1.541997 to 1.625683 |
| 17 | 50.79683 | -- | -- | 574.7006 | 1.9253 | 1.3270 to 1.4546, 1.6532 to 1.9253 | 9 | 1.326977 to 1.358886, 1.686450 to 1.784993 | 1.454590 to 1.653235 |
| 18 | 45.25483 | -- | -- | 512 | 1.7850 | 1.2412 to 1.3589, 1.6864 to 1.7850 | 12 | 1.241229 to 1.248281 | 1.358886 to 1.552709, 1.632343 to 1.686450 |
| 19 | 40.31747 | -- | -- | -- | -- | 1.1468 to 1.2483, 1.5527 to 1.6323 | 15 | 1.146811 to 1.167574 | 1.248281 to 1.424313, 1.435659 to 1.552709 |
| 20 | 35.91879 | -- | -- | -- | -- | 1.0662 to 1.1676, 1.4243 to 1.4357 | 24 | none | 1.025052 to 1.066207, 1.167574 to 1.424313 |
| 21 | 32 | -- | -- | -- | -- | 0.9467 to 1.0251 | 29 | none | 0.880034 to 0.946725 |
| 22 | 25.39842 | -- | -- | -- | -- | 0.8060 to 0.8800 | 31 | none | 0.703668 to 0.806000 |
| 23 | 17.95939 | -- | -- | 20.15874 | 0.7037 | 0.6551 to 0.7037 | 34 | none | 0.703668 to 1.141477, 1.240910 to 1.480776 |
| 24 | 35.91879 | -- | -- | 40.31747 | 1.2409 | 1.1415 to 1.2409, 1.4808 to 1.5313 | 17 | none | 1.114514 to 1.141477, 1.240910 to 1.480776 |
| 25 | 32 | -- | -- | -- | -- | 1.0327 to 1.1145 | 28 | none | 0.982934 to 1.032654 |
| 26 | 28.50876 | -- | -- | -- | -- | 0.9055 to 0.9829 | 30 | none | 0.825746 to 0.905452 |
| 27 | 22.62742 | -- | -- | -- | -- | 0.7541 to 0.8257 | 32 | none | 0.705757 to 0.754102 |
| 28 | 17.95939 | -- | -- | -- | -- | 0.6405 to 0.7058 | 34 | none | 0.500027 to 0.640484 |
| 29 | 11.31371 | -- | -- | 12.69921 | 0.5000 | 0.4603 to 0.5000 | 38 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 45 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, high resistors, −40 °C, 3.30 V

Record [`20261227-040349-22d3943`](records/20261227-040349-22d3943.md), 1472 points, 1469 s on the fleet.

- Top frequency on a lock range: **2.3941 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1783 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1127 points pass the provisional crossing and amplitude rule. The top is 2.3941 GHz at code 0 and 645 µA (the top-frequency bench: 2.3941 GHz at 645 µA). The minima lie between 22.6 µA (code 30) and 144 µA (codes 0 to 6 and 8 to 10), the maxima lie between 71.8 µA (code 30) and 645 µA (codes 0 to 2). There is no gap: the codes' spans meet down to 0.1783 GHz, at code 30 and 22.6 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 7.14 % under it. The 12 points outside the ratings are code 30, from 406 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.23 mV; the take-off tail devices' junctions are forward-biased by up to 0.309 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 35.91879 | 143.6751 | 1.3837 | 645.0796 | 2.3941 | 1.3837 to 2.3941 | 0 | 1.383736 to 2.344668 | none |
| 1 | 35.91879 | 143.6751 | 1.3495 | 645.0796 | 2.3447 | 1.3495 to 2.3447 | 0 | 1.349471 to 2.289002 | none |
| 2 | 35.91879 | 143.6751 | 1.3113 | 645.0796 | 2.2890 | 1.3113 to 2.2890 | 0 | 1.311284 to 2.227619 | none |
| 3 | 35.91879 | 143.6751 | 1.2686 | 574.7006 | 2.2276 | 1.2686 to 2.2276 | 0 | 1.268580 to 2.180881 | none |
| 4 | 32 | 143.6751 | 1.2371 | 574.7006 | 2.1809 | 1.2371 to 2.1809 | 0 | 1.237098 to 2.105965 | none |
| 5 | 32 | 143.6751 | 1.1855 | 574.7006 | 2.1060 | 1.1855 to 2.1060 | 0 | 1.185475 to 2.021220 | none |
| 6 | 32 | 143.6751 | 1.1282 | 512 | 2.0212 | 1.1282 to 2.0212 | 0 | 1.128187 to 1.929700 | none |
| 7 | 28.50876 | 128 | 1.0628 | 512 | 1.9297 | 1.0628 to 1.9297 | 0 | 1.273351 to 1.929700 | none |
| 8 | 35.91879 | 143.6751 | 1.2734 | 574.7006 | 2.2253 | 1.2734 to 2.2253 | 0 | 1.273351 to 2.155830 | none |
| 9 | 32 | 143.6751 | 1.2260 | 574.7006 | 2.1558 | 1.2260 to 2.1558 | 0 | 1.225966 to 2.075788 | none |
| 10 | 32 | 143.6751 | 1.1731 | 574.7006 | 2.0758 | 1.1731 to 2.0758 | 0 | 1.173075 to 1.988024 | none |
| 11 | 32 | 128 | 1.1146 | 512 | 1.9880 | 1.1146 to 1.9880 | 0 | 1.114605 to 1.917023 | none |
| 12 | 28.50876 | 128 | 1.0693 | 512 | 1.9170 | 1.0693 to 1.9170 | 0 | 1.069283 to 1.806980 | none |
| 13 | 28.50876 | 128 | 0.9958 | 456.1401 | 1.8070 | 0.9958 to 1.8070 | 0 | 0.995778 to 1.678996 | none |
| 14 | 25.39842 | 114.035 | 0.9134 | 406.3747 | 1.6790 | 0.9134 to 1.6790 | 0 | 0.913432 to 1.532905 | none |
| 15 | 22.62742 | 101.5937 | 0.8217 | 362.0387 | 1.5329 | 0.8217 to 1.5329 | 0 | 1.121893 to 1.532905 | none |
| 16 | 28.50876 | 128 | 1.1219 | 512 | 1.9797 | 1.1219 to 1.9797 | 0 | 1.121893 to 1.872232 | none |
| 17 | 28.50876 | 128 | 1.0540 | 512 | 1.8722 | 1.0540 to 1.8722 | 0 | 1.053966 to 1.752786 | none |
| 18 | 25.39842 | 128 | 0.9800 | 456.1401 | 1.7528 | 0.9800 to 1.7528 | 0 | 0.979992 to 1.613115 | none |
| 19 | 25.39842 | 114.035 | 0.8932 | 406.3747 | 1.6131 | 0.8932 to 1.6131 | 0 | 0.893160 to 1.497339 | none |
| 20 | 22.62742 | 101.5937 | 0.8312 | 362.0387 | 1.4973 | 0.8312 to 1.4973 | 0 | 0.831164 to 1.320145 | none |
| 21 | 20.15874 | 90.50967 | 0.7264 | 322.5398 | 1.3201 | 0.7264 to 1.3201 | 0 | 0.726426 to 1.128156 | none |
| 22 | 17.95939 | 80.63495 | 0.6077 | 256 | 1.1282 | 0.6077 to 1.1282 | 0 | 0.607657 to 0.916620 | none |
| 23 | 14.25438 | 64 | 0.4772 | 203.1873 | 0.9166 | 0.4772 to 0.9166 | 0 | 0.904443 to 0.916620 | none |
| 24 | 25.39842 | 114.035 | 0.9044 | 406.3747 | 1.5785 | 0.9044 to 1.5785 | 0 | 0.904443 to 1.410086 | none |
| 25 | 22.62742 | 101.5937 | 0.8085 | 322.5398 | 1.4101 | 0.8085 to 1.4101 | 0 | 0.808528 to 1.223863 | none |
| 26 | 20.15874 | 90.50967 | 0.7002 | 287.3503 | 1.2239 | 0.7002 to 1.2239 | 0 | 0.700172 to 1.020282 | none |
| 27 | 16 | 71.83757 | 0.5792 | 228.0701 | 1.0203 | 0.5792 to 1.0203 | 0 | 0.579238 to 0.854266 | none |
| 28 | 14.25438 | 64 | 0.4873 | 181.0193 | 0.8543 | 0.4873 to 0.8543 | 0 | 0.487255 to 0.620497 | none |
| 29 | 8.979696 | 45.25483 | 0.3406 | 128 | 0.6205 | 0.3406 to 0.6205 | 0 | 0.340626 to 0.349363 | none |
| 30 | 8 | 22.62742 | 0.1783 | 71.83757 | 0.3494 | 0.1783 to 0.3494 | 12 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, high resistors, −40 °C, 3.63 V

Record [`20261227-041030-22d3943`](records/20261227-041030-22d3943.md), 1472 points, 1369 s on the fleet.

- Top frequency on a lock range: **2.6216 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.8810 GHz**, at load code 26.
- Gaps: 3.
  - From 0.5608 GHz (code 29) up to 0.6619 GHz (code 23): 101.1623 MHz that no code reaches on a lock range.
  - From 0.7452 GHz (code 28) up to 0.7664 GHz (code 27): 21.1994 MHz that no code reaches on a lock range.
  - From 0.8773 GHz (code 22) up to 0.8810 GHz (code 26): 3.6861 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 1118 points pass the provisional crossing and amplitude rule. The top is 2.6216 GHz at code 0 and 724 µA (the top-frequency bench: 2.6166 GHz at 813 µA). The minima lie between 128 µA (codes 0, 13 and 17) and 144 µA (codes 1 to 12 and 16), the maxima lie between 11.3 µA (code 29) and 724 µA (codes 0 to 3 and 8). Codes 14, 15 and 18 to 29 have no minimum inside the grid. The spans break 3 times, so the lowest frequency reached without a gap from the top is 0.8810 GHz, at code 26 and 40.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 235 points outside the ratings are codes 14, 15 and 18 to 30, from 8.98 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.07 mV; the take-off tail devices' junctions are forward-biased by up to 0.17 mV; the take-off pair's drains, the `clk` outputs, reach 3.6414 V, 0.0114 V above the 3.63 V supply, and their |Vds| reaches 3.6369 V; the worst excursions: xr3_vsub 3.6413 V, xr4_vsub 3.6414 V; counting them, the lowest frequency reached without a gap from the top is 0.1998 GHz, at code 30 and 25.4 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 35.91879 | 128 | 1.4500 | 724.0773 | 2.6216 | 1.4500 to 2.6216 | 0 | 1.449952 to 2.574547 | none |
| 1 | 35.91879 | 143.6751 | 1.4181 | 724.0773 | 2.5745 | 1.4181 to 2.5745 | 0 | 1.418144 to 2.521094 | none |
| 2 | 35.91879 | 143.6751 | 1.3820 | 724.0773 | 2.5211 | 1.3820 to 2.5211 | 0 | 1.381992 to 2.460282 | none |
| 3 | 35.91879 | 143.6751 | 1.3413 | 724.0773 | 2.4603 | 1.3413 to 2.4603 | 0 | 1.341347 to 2.413525 | none |
| 4 | 35.91879 | 143.6751 | 1.3102 | 645.0796 | 2.4135 | 1.3102 to 2.4135 | 0 | 1.310157 to 2.340724 | none |
| 5 | 32 | 143.6751 | 1.2600 | 645.0796 | 2.3407 | 1.2600 to 2.3407 | 0 | 1.260044 to 2.255778 | none |
| 6 | 32 | 143.6751 | 1.2032 | 645.0796 | 2.2558 | 1.2032 to 2.2558 | 0 | 1.203226 to 2.162016 | none |
| 7 | 32 | 143.6751 | 1.1393 | 574.7006 | 2.1620 | 1.1393 to 2.1620 | 0 | 1.346255 to 2.162016 | none |
| 8 | 35.91879 | 143.6751 | 1.3463 | 724.0773 | 2.4575 | 1.3463 to 2.4575 | 0 | 1.346255 to 2.391332 | none |
| 9 | 32 | 143.6751 | 1.3008 | 645.0796 | 2.3913 | 1.3008 to 2.3913 | 0 | 1.300799 to 2.313330 | none |
| 10 | 32 | 143.6751 | 1.2493 | 645.0796 | 2.3133 | 1.2493 to 2.3133 | 0 | 1.249301 to 2.222349 | none |
| 11 | 32 | 143.6751 | 1.1910 | 645.0796 | 2.2223 | 1.1910 to 2.2223 | 0 | 1.191021 to 2.151196 | none |
| 12 | 28.50876 | 143.6751 | 1.1465 | 574.7006 | 2.1512 | 1.1465 to 2.1512 | 0 | 1.146504 to 2.037520 | none |
| 13 | 28.50876 | 128 | 1.0723 | 574.7006 | 2.0375 | 1.0723 to 2.0375 | 0 | 1.072320 to 1.910703 | none |
| 14 | 25.39842 | -- | -- | 512 | 1.9107 | 1.0254 to 1.9107 | 6 | 1.025352 to 1.096719, 1.138358 to 1.761182 | none |
| 15 | 25.39842 | -- | -- | 456.1401 | 1.7612 | 0.9536 to 1.0967, 1.1384 to 1.7612 | 9 | 1.198922 to 1.761182 | 1.096719 to 1.138358 |
| 16 | 32 | 143.6751 | 1.1989 | 574.7006 | 2.2159 | 1.1989 to 2.2159 | 0 | 1.198922 to 2.112225 | none |
| 17 | 28.50876 | 128 | 1.1334 | 574.7006 | 2.1122 | 1.1334 to 2.1122 | 0 | 1.133382 to 1.990348 | none |
| 18 | 28.50876 | -- | -- | 512 | 1.9903 | 1.0713 to 1.9903 | 3 | 1.071324 to 1.845739 | none |
| 19 | 25.39842 | -- | -- | 456.1401 | 1.8457 | 1.0182 to 1.8457 | 7 | 1.018209 to 1.103292, 1.152592 to 1.721650 | none |
| 20 | 25.39842 | -- | -- | 456.1401 | 1.7216 | 0.9627 to 1.1033, 1.1526 to 1.7216 | 9 | 0.962653 to 1.004196, 1.101770 to 1.103292, 1.152592 to 1.530564 | none |
| 21 | 22.62742 | -- | -- | 362.0387 | 1.5306 | 0.8929 to 1.0042, 1.1018 to 1.5306 | 12 | 1.127297 to 1.318435 | 0.877281 to 0.892919, 1.004196 to 1.101770 |
| 22 | 17.95939 | -- | -- | 322.5398 | 1.3184 | 0.7859 to 0.8773, 1.1273 to 1.3184 | 15 | none | 0.730471 to 0.785850, 0.877281 to 1.010343, 1.066421 to 1.127297 |
| 23 | 14.25438 | -- | -- | 16 | 0.7305 | 0.6619 to 0.7305, 1.0103 to 1.0664 | 20 | 1.016056 to 1.066421 | 0.730471 to 1.010343 |
| 24 | 25.39842 | -- | -- | 456.1401 | 1.8190 | 1.0161 to 1.8190 | 6 | 1.016056 to 1.079913, 1.154225 to 1.638661 | none |
| 25 | 22.62742 | -- | -- | 406.3747 | 1.6387 | 0.9548 to 1.0799, 1.1542 to 1.6387 | 10 | 0.954789 to 0.978948, 1.180927 to 1.428605 | 1.079913 to 1.154225 |
| 26 | 20.15874 | -- | -- | 362.0387 | 1.4286 | 0.8810 to 0.9789, 1.1809 to 1.4286 | 14 | 1.180927 to 1.200302 | 0.856788 to 0.880967, 0.978948 to 1.111645 |
| 27 | 17.95939 | -- | -- | 287.3503 | 1.2003 | 0.7664 to 0.8568, 1.1116 to 1.2003 | 16 | none | 0.745238 to 0.766437, 0.856788 to 0.939538, 0.959621 to 1.111645 |
| 28 | 14.25438 | -- | -- | 16 | 0.7452 | 0.6761 to 0.7452, 0.9395 to 0.9596 | 24 | none | 0.560773 to 0.676090, 0.745238 to 0.939538 |
| 29 | 10.07937 | -- | -- | 11.31371 | 0.5608 | 0.5169 to 0.5608 | 39 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 45 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, low resistors, −40 °C, 3.30 V

Record [`20261227-041124-22d3943`](records/20261227-041124-22d3943.md), 1472 points, 1627 s on the fleet.

- Top frequency on a lock range: **2.6486 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.3554 GHz**, at load code 29.
- Gaps: 1.
  - From 0.3492 GHz (code 30) up to 0.3554 GHz (code 29): 6.1389 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1056 points pass the provisional crossing and amplitude rule. The top is 2.6486 GHz at code 0 and 813 µA (the top-frequency bench: 2.6486 GHz at 813 µA). The minima lie between 22.6 µA (code 30) and 203 µA (codes 2 to 5, 8 and 9), the maxima lie between 71.8 µA (code 30) and 813 µA (code 0). The spans break once, so the lowest frequency reached without a gap from the top is 0.3554 GHz, at code 29 and 45.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 13 points outside the ratings are code 30, from 362 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.3 mV; the take-off tail devices' junctions are forward-biased by up to 0.251 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 181.0193 | 1.7751 | 812.7493 | 2.6486 | 1.7751 to 2.6486 | 0 | 1.775086 to 2.577483 | none |
| 1 | 50.79683 | 181.0193 | 1.7196 | 724.0773 | 2.5775 | 1.7195 to 2.5775 | 0 | 1.719472 to 2.499000 | none |
| 2 | 50.79683 | 203.1873 | 1.6566 | 724.0773 | 2.4990 | 1.6566 to 2.4990 | 0 | 1.656603 to 2.412687 | none |
| 3 | 50.79683 | 203.1873 | 1.5871 | 724.0773 | 2.4127 | 1.5871 to 2.4127 | 0 | 1.587054 to 2.347323 | none |
| 4 | 45.25483 | 203.1873 | 1.5360 | 645.0796 | 2.3473 | 1.5360 to 2.3473 | 0 | 1.536041 to 2.249345 | none |
| 5 | 45.25483 | 203.1873 | 1.4551 | 645.0796 | 2.2493 | 1.4551 to 2.2493 | 0 | 1.455076 to 2.140475 | none |
| 6 | 45.25483 | 181.0193 | 1.3639 | 574.7006 | 2.1405 | 1.3639 to 2.1405 | 0 | 1.363945 to 2.019361 | none |
| 7 | 40.31747 | 181.0193 | 1.2652 | 574.7006 | 2.0194 | 1.2652 to 2.0194 | 0 | 1.592975 to 2.019361 | none |
| 8 | 50.79683 | 203.1873 | 1.5930 | 724.0773 | 2.4034 | 1.5930 to 2.4034 | 0 | 1.592975 to 2.310309 | none |
| 9 | 45.25483 | 203.1873 | 1.5172 | 645.0796 | 2.3103 | 1.5172 to 2.3103 | 0 | 1.517226 to 2.202451 | none |
| 10 | 45.25483 | 181.0193 | 1.4338 | 645.0796 | 2.2025 | 1.4338 to 2.2025 | 0 | 1.433808 to 2.088351 | none |
| 11 | 40.31747 | 181.0193 | 1.3405 | 574.7006 | 2.0884 | 1.3405 to 2.0884 | 0 | 1.340471 to 1.992304 | none |
| 12 | 40.31747 | 181.0193 | 1.2744 | 512 | 1.9923 | 1.2744 to 1.9923 | 0 | 1.274372 to 1.852366 | none |
| 13 | 35.91879 | 161.2699 | 1.1661 | 512 | 1.8524 | 1.1661 to 1.8524 | 0 | 1.166067 to 1.700558 | none |
| 14 | 32 | 143.6751 | 1.0504 | 456.1401 | 1.7006 | 1.0504 to 1.7006 | 0 | 1.050366 to 1.534479 | none |
| 15 | 28.50876 | 128 | 0.9246 | 406.3747 | 1.5345 | 0.9246 to 1.5345 | 0 | 1.351065 to 1.534479 | none |
| 16 | 40.31747 | 181.0193 | 1.3511 | 574.7006 | 2.0642 | 1.3511 to 2.0642 | 0 | 1.351065 to 1.930337 | none |
| 17 | 40.31747 | 161.2699 | 1.2527 | 512 | 1.9303 | 1.2527 to 1.9303 | 0 | 1.252656 to 1.782238 | none |
| 18 | 35.91879 | 161.2699 | 1.1425 | 456.1401 | 1.7822 | 1.1425 to 1.7822 | 0 | 1.142482 to 1.621480 | none |
| 19 | 32 | 143.6751 | 1.0230 | 406.3747 | 1.6215 | 1.0230 to 1.6215 | 0 | 1.022955 to 1.493961 | none |
| 20 | 28.50876 | 128 | 0.9373 | 362.0387 | 1.4940 | 0.9373 to 1.4940 | 0 | 0.937270 to 1.312513 | none |
| 21 | 25.39842 | 114.035 | 0.8022 | 322.5398 | 1.3125 | 0.8022 to 1.3125 | 0 | 0.802192 to 1.118371 | none |
| 22 | 20.15874 | 90.50967 | 0.6584 | 256 | 1.1184 | 0.6584 to 1.1184 | 0 | 0.658433 to 0.910498 | none |
| 23 | 16 | 71.83757 | 0.5059 | 203.1873 | 0.9105 | 0.5059 to 0.9105 | 0 | none | 0.910498 to 1.038903 |
| 24 | 32 | 143.6751 | 1.0389 | 406.3747 | 1.5784 | 1.0389 to 1.5784 | 0 | 1.038903 to 1.398618 | none |
| 25 | 28.50876 | 128 | 0.9113 | 362.0387 | 1.3986 | 0.9113 to 1.3986 | 0 | 0.911334 to 1.214532 | none |
| 26 | 22.62742 | 101.5937 | 0.7728 | 287.3503 | 1.2145 | 0.7728 to 1.2145 | 0 | 0.772811 to 1.011771 | none |
| 27 | 20.15874 | 80.63495 | 0.6259 | 228.0701 | 1.0118 | 0.6259 to 1.0118 | 0 | 0.625935 to 0.849290 | none |
| 28 | 16 | 71.83757 | 0.5181 | 203.1873 | 0.8493 | 0.5181 to 0.8493 | 0 | 0.518078 to 0.618163 | none |
| 29 | 10.07937 | 45.25483 | 0.3554 | 128 | 0.6182 | 0.3554 to 0.6182 | 0 | none | 0.349219 to 0.355357 |
| 30 | 8 | 22.62742 | 0.1826 | 71.83757 | 0.3492 | 0.1826 to 0.3492 | 13 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, high resistors, 25 °C, 2.97 V

Record [`20261227-041840-22d3943`](records/20261227-041840-22d3943.md), 1472 points, 1965 s on the fleet.

- Top frequency on a lock range: **1.9744 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2600 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2491 GHz (code 30) up to 0.2600 GHz (code 29): 10.9336 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1102 points pass the provisional crossing and amplitude rule. The top is 1.9744 GHz at code 0 and 1290 µA (the top-frequency bench: 1.9744 GHz at 1290 µA). The minima lie between 16 µA (code 30) and 144 µA (codes 0 to 5, 8 and 9), the maxima lie between 45.3 µA (code 30) and 1290 µA (code 0). The spans break once, so the lowest frequency reached without a gap from the top is 0.2600 GHz, at code 29 and 32 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 23.42 % under it. The 12 points outside the ratings are code 30, from 406 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.834 mV; the take-off tail devices' junctions are forward-biased by up to 0.238 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 45.25483 | 143.6751 | 1.3110 | 1290.159 | 1.9744 | 1.3110 to 1.9744 | 0 | 1.310968 to 1.919269 | none |
| 1 | 45.25483 | 143.6751 | 1.2692 | 574.7006 | 1.9193 | 1.2692 to 1.9193 | 0 | 1.269200 to 1.860048 | none |
| 2 | 45.25483 | 143.6751 | 1.2234 | 512 | 1.8600 | 1.2234 to 1.8600 | 0 | 1.223414 to 1.796265 | none |
| 3 | 40.31747 | 143.6751 | 1.1733 | 512 | 1.7963 | 1.1733 to 1.7963 | 0 | 1.173347 to 1.747709 | none |
| 4 | 40.31747 | 143.6751 | 1.1377 | 512 | 1.7477 | 1.1377 to 1.7477 | 0 | 1.137652 to 1.674366 | none |
| 5 | 40.31747 | 143.6751 | 1.0811 | 456.1401 | 1.6744 | 1.0811 to 1.6744 | 0 | 1.081119 to 1.593001 | none |
| 6 | 35.91879 | 128 | 1.0170 | 406.3747 | 1.5930 | 1.0170 to 1.5930 | 0 | 1.017038 to 1.503982 | none |
| 7 | 35.91879 | 128 | 0.9481 | 406.3747 | 1.5040 | 0.9481 to 1.5040 | 0 | 1.170846 to 1.503982 | none |
| 8 | 40.31747 | 143.6751 | 1.1708 | 512 | 1.7823 | 1.1708 to 1.7823 | 0 | 1.170846 to 1.710418 | none |
| 9 | 40.31747 | 143.6751 | 1.1169 | 456.1401 | 1.7104 | 1.1169 to 1.7104 | 0 | 1.116874 to 1.630279 | none |
| 10 | 35.91879 | 128 | 1.0576 | 456.1401 | 1.6303 | 1.0576 to 1.6303 | 0 | 1.057601 to 1.543501 | none |
| 11 | 35.91879 | 128 | 0.9912 | 406.3747 | 1.5435 | 0.9912 to 1.5435 | 0 | 0.991187 to 1.475254 | none |
| 12 | 32 | 128 | 0.9460 | 362.0387 | 1.4753 | 0.9460 to 1.4753 | 0 | 0.946013 to 1.370695 | none |
| 13 | 32 | 114.035 | 0.8688 | 322.5398 | 1.3707 | 0.8688 to 1.3707 | 0 | 0.868821 to 1.257345 | none |
| 14 | 28.50876 | 101.5937 | 0.7873 | 322.5398 | 1.2573 | 0.7873 to 1.2573 | 0 | 0.787344 to 1.136609 | none |
| 15 | 25.39842 | 90.50967 | 0.6988 | 256 | 1.1366 | 0.6988 to 1.1366 | 0 | 0.990226 to 1.136609 | none |
| 16 | 35.91879 | 128 | 0.9902 | 362.0387 | 1.5156 | 0.9902 to 1.5157 | 0 | 0.990226 to 1.414371 | none |
| 17 | 32 | 114.035 | 0.9191 | 362.0387 | 1.4144 | 0.9191 to 1.4144 | 0 | 0.919146 to 1.303430 | none |
| 18 | 28.50876 | 114.035 | 0.8422 | 322.5398 | 1.3034 | 0.8422 to 1.3034 | 0 | 0.842162 to 1.183343 | none |
| 19 | 25.39842 | 101.5937 | 0.7562 | 287.3503 | 1.1833 | 0.7562 to 1.1833 | 0 | 0.756197 to 1.092799 | none |
| 20 | 25.39842 | 90.50967 | 0.6953 | 256 | 1.0928 | 0.6953 to 1.0928 | 0 | 0.695335 to 0.957496 | none |
| 21 | 20.15874 | 80.63495 | 0.5990 | 228.0701 | 0.9575 | 0.5990 to 0.9575 | 0 | 0.599028 to 0.817504 | none |
| 22 | 17.95939 | 64 | 0.4960 | 181.0193 | 0.8175 | 0.4960 to 0.8175 | 0 | 0.495966 to 0.665997 | none |
| 23 | 12.69921 | 50.79683 | 0.3856 | 143.6751 | 0.6660 | 0.3856 to 0.6660 | 0 | none | 0.665997 to 0.757386 |
| 24 | 25.39842 | 101.5937 | 0.7574 | 256 | 1.1406 | 0.7574 to 1.1406 | 0 | 0.757386 to 1.009331 | none |
| 25 | 22.62742 | 80.63495 | 0.6651 | 228.0701 | 1.0093 | 0.6651 to 1.0093 | 0 | 0.665113 to 0.867673 | none |
| 26 | 20.15874 | 71.83757 | 0.5626 | 203.1873 | 0.8677 | 0.5626 to 0.8677 | 0 | 0.562568 to 0.720565 | none |
| 27 | 16 | 57.01752 | 0.4556 | 161.2699 | 0.7206 | 0.4556 to 0.7206 | 0 | 0.455639 to 0.608957 | none |
| 28 | 12.69921 | 50.79683 | 0.3807 | 128 | 0.6090 | 0.3807 to 0.6090 | 0 | 0.380730 to 0.439513 | none |
| 29 | 8 | 32 | 0.2600 | 90.50967 | 0.4395 | 0.2600 to 0.4395 | 0 | none | 0.249069 to 0.260003 |
| 30 | 8 | 16 | 0.1335 | 45.25483 | 0.2491 | 0.1335 to 0.2491 | 12 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, high resistors, 25 °C, 3.30 V

Record [`20261227-042000-22d3943`](records/20261227-042000-22d3943.md), 1472 points, 1440 s on the fleet.

- Top frequency on a lock range: **2.2279 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1548 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1084 points pass the provisional crossing and amplitude rule. The top is 2.2279 GHz at code 0 and 645 µA (the top-frequency bench: 2.2279 GHz at 645 µA). The minima lie between 18 µA (code 30) and 144 µA (codes 0 to 6 and 8 to 10), the maxima lie between 57 µA (code 30) and 645 µA (codes 0 to 2). There is no gap: the codes' spans meet down to 0.1548 GHz, at code 30 and 18 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 13.58 % under it. The 8 points outside the ratings are code 30, from 645 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.704 mV; the take-off tail devices' junctions are forward-biased by up to 0.103 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 45.25483 | 143.6751 | 1.4083 | 645.0796 | 2.2279 | 1.4083 to 2.2279 | 0 | 1.408292 to 2.173940 | none |
| 1 | 45.25483 | 143.6751 | 1.3693 | 645.0796 | 2.1739 | 1.3693 to 2.1739 | 0 | 1.369289 to 2.114574 | none |
| 2 | 45.25483 | 143.6751 | 1.3262 | 645.0796 | 2.1146 | 1.3262 to 2.1146 | 0 | 1.326195 to 2.050607 | none |
| 3 | 45.25483 | 143.6751 | 1.2784 | 574.7006 | 2.0506 | 1.2784 to 2.0506 | 0 | 1.278425 to 2.000731 | none |
| 4 | 40.31747 | 143.6751 | 1.2428 | 574.7006 | 2.0007 | 1.2428 to 2.0007 | 0 | 1.242835 to 1.925129 | none |
| 5 | 40.31747 | 143.6751 | 1.1859 | 574.7006 | 1.9251 | 1.1859 to 1.9251 | 0 | 1.185915 to 1.843700 | none |
| 6 | 40.31747 | 143.6751 | 1.1234 | 512 | 1.8437 | 1.1234 to 1.8437 | 0 | 1.123391 to 1.752408 | none |
| 7 | 35.91879 | 128 | 1.0543 | 512 | 1.7524 | 1.0543 to 1.7524 | 0 | 1.275211 to 1.752408 | none |
| 8 | 45.25483 | 143.6751 | 1.2752 | 574.7006 | 2.0368 | 1.2752 to 2.0368 | 0 | 1.275211 to 1.963555 | none |
| 9 | 40.31747 | 143.6751 | 1.2219 | 574.7006 | 1.9636 | 1.2219 to 1.9636 | 0 | 1.221859 to 1.883741 | none |
| 10 | 40.31747 | 143.6751 | 1.1630 | 512 | 1.8837 | 1.1630 to 1.8837 | 0 | 1.162989 to 1.795007 | none |
| 11 | 35.91879 | 128 | 1.0992 | 512 | 1.7950 | 1.0992 to 1.7950 | 0 | 1.099171 to 1.724007 | none |
| 12 | 35.91879 | 128 | 1.0493 | 456.1401 | 1.7240 | 1.0493 to 1.7240 | 0 | 1.049334 to 1.615079 | none |
| 13 | 32 | 128 | 0.9717 | 406.3747 | 1.6151 | 0.9717 to 1.6151 | 0 | 0.971686 to 1.494481 | none |
| 14 | 32 | 114.035 | 0.8851 | 406.3747 | 1.4945 | 0.8851 to 1.4945 | 0 | 0.885100 to 1.360058 | none |
| 15 | 28.50876 | 101.5937 | 0.7908 | 362.0387 | 1.3601 | 0.7908 to 1.3601 | 0 | 1.096143 to 1.360058 | none |
| 16 | 35.91879 | 128 | 1.0961 | 456.1401 | 1.7686 | 1.0961 to 1.7686 | 0 | 1.096143 to 1.663155 | none |
| 17 | 35.91879 | 128 | 1.0222 | 456.1401 | 1.6632 | 1.0222 to 1.6632 | 0 | 1.022231 to 1.545479 | none |
| 18 | 32 | 114.035 | 0.9427 | 406.3747 | 1.5455 | 0.9427 to 1.5455 | 0 | 0.942733 to 1.413911 | none |
| 19 | 28.50876 | 114.035 | 0.8535 | 362.0387 | 1.4139 | 0.8535 to 1.4139 | 0 | 0.853521 to 1.307816 | none |
| 20 | 25.39842 | 101.5937 | 0.7860 | 322.5398 | 1.3078 | 0.7860 to 1.3078 | 0 | 0.785978 to 1.152589 | none |
| 21 | 22.62742 | 90.50967 | 0.6813 | 287.3503 | 1.1526 | 0.6813 to 1.1526 | 0 | 0.681290 to 0.989167 | none |
| 22 | 20.15874 | 71.83757 | 0.5678 | 228.0701 | 0.9892 | 0.5678 to 0.9892 | 0 | 0.567757 to 0.811253 | none |
| 23 | 14.25438 | 57.01752 | 0.4437 | 181.0193 | 0.8113 | 0.4437 to 0.8113 | 0 | none | 0.811253 to 0.852244 |
| 24 | 28.50876 | 101.5937 | 0.8522 | 322.5398 | 1.3617 | 0.8522 to 1.3617 | 0 | 0.852244 to 1.211385 | none |
| 25 | 25.39842 | 90.50967 | 0.7530 | 287.3503 | 1.2114 | 0.7530 to 1.2114 | 0 | 0.753046 to 1.046962 | none |
| 26 | 20.15874 | 80.63495 | 0.6420 | 256 | 1.0470 | 0.6420 to 1.0470 | 0 | 0.642013 to 0.874334 | none |
| 27 | 17.95939 | 64 | 0.5240 | 203.1873 | 0.8743 | 0.5240 to 0.8743 | 0 | 0.523976 to 0.736569 | none |
| 28 | 14.25438 | 57.01752 | 0.4355 | 161.2699 | 0.7366 | 0.4355 to 0.7366 | 0 | 0.435505 to 0.535099 | none |
| 29 | 8.979696 | 35.91879 | 0.3004 | 114.035 | 0.5351 | 0.3004 to 0.5351 | 0 | 0.300399 to 0.306031 | none |
| 30 | 8 | 17.95939 | 0.1548 | 57.01752 | 0.3060 | 0.1548 to 0.3060 | 8 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, high resistors, 25 °C, 3.63 V

Record [`20261227-042140-22d3943`](records/20261227-042140-22d3943.md), 1472 points, 1722 s on the fleet.

- Top frequency on a lock range: **2.4549 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.8202 GHz**, at load code 26.
- Gaps: 3.
  - From 0.4853 GHz (code 29) up to 0.6046 GHz (code 28): 119.2656 MHz that no code reaches on a lock range.
  - From 0.6656 GHz (code 28) up to 0.6990 GHz (code 27): 33.4400 MHz that no code reaches on a lock range.
  - From 0.8098 GHz (code 22) up to 0.8202 GHz (code 26): 10.3917 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 1069 points pass the provisional crossing and amplitude rule. The top is 2.4549 GHz at code 0 and 724 µA (the top-frequency bench: 2.4529 GHz at 813 µA). The minima lie between 128 µA (code 17) and 144 µA (codes 0 to 12 and 16), the maxima lie between 11.3 µA (code 29) and 724 µA (codes 0 to 2). Codes 13 to 15 and 18 to 29 have no minimum inside the grid. Code 28 has no maximum inside the grid. The spans break 3 times, so the lowest frequency reached without a gap from the top is 0.8202 GHz, at code 26 and 40.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 4.78 % under it. The 281 points outside the ratings are codes 13 to 15 and 18 to 30, from 8.98 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.51 mV; the take-off pair's drains, the `clk` outputs, reach 3.6406 V, 0.0106 V above the 3.63 V supply, and their |Vds| reaches 3.6353 V; the worst excursions: xr3_vsub 3.6406 V, xr4_vsub 3.6406 V; counting them, the lowest frequency reached without a gap from the top is 0.1747 GHz, at code 30 and 20.2 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 50.79683 | 143.6751 | 1.4882 | 724.0773 | 2.4549 | 1.4882 to 2.4549 | 0 | 1.488179 to 2.402947 | none |
| 1 | 50.79683 | 143.6751 | 1.4515 | 724.0773 | 2.4029 | 1.4515 to 2.4029 | 0 | 1.451524 to 2.345102 | none |
| 2 | 45.25483 | 143.6751 | 1.4109 | 724.0773 | 2.3451 | 1.4109 to 2.3451 | 0 | 1.410911 to 2.281312 | none |
| 3 | 45.25483 | 143.6751 | 1.3657 | 645.0796 | 2.2813 | 1.3657 to 2.2813 | 0 | 1.365686 to 2.230887 | none |
| 4 | 45.25483 | 143.6751 | 1.3307 | 645.0796 | 2.2309 | 1.3307 to 2.2309 | 0 | 1.330728 to 2.155213 | none |
| 5 | 40.31747 | 143.6751 | 1.2758 | 645.0796 | 2.1552 | 1.2758 to 2.1552 | 0 | 1.275812 to 2.070941 | none |
| 6 | 40.31747 | 143.6751 | 1.2141 | 574.7006 | 2.0709 | 1.2141 to 2.0709 | 0 | 1.214104 to 1.980535 | none |
| 7 | 40.31747 | 143.6751 | 1.1452 | 574.7006 | 1.9805 | 1.1452 to 1.9805 | 0 | 1.362258 to 1.980535 | none |
| 8 | 45.25483 | 143.6751 | 1.3623 | 645.0796 | 2.2672 | 1.3623 to 2.2672 | 0 | 1.362258 to 2.195037 | none |
| 9 | 45.25483 | 143.6751 | 1.3112 | 645.0796 | 2.1950 | 1.3112 to 2.1950 | 0 | 1.311151 to 2.113615 | none |
| 10 | 40.31747 | 143.6751 | 1.2538 | 645.0796 | 2.1136 | 1.2538 to 2.1136 | 0 | 1.253797 to 2.025591 | none |
| 11 | 40.31747 | 143.6751 | 1.1895 | 574.7006 | 2.0256 | 1.1895 to 2.0256 | 0 | 1.189535 to 1.950645 | none |
| 12 | 35.91879 | 143.6751 | 1.1402 | 574.7006 | 1.9506 | 1.1402 to 1.9506 | 0 | 1.140186 to 1.842387 | none |
| 13 | 35.91879 | -- | -- | 512 | 1.8424 | 1.0679 to 1.8424 | 3 | 1.067907 to 1.138433, 1.148399 to 1.718481 | none |
| 14 | 32 | -- | -- | 456.1401 | 1.7185 | 0.9984 to 1.1384, 1.1484 to 1.7185 | 6 | 0.998435 to 1.038910, 1.172255 to 1.578110 | 1.138433 to 1.148399 |
| 15 | 28.50876 | -- | -- | 406.3747 | 1.5781 | 0.9367 to 1.0389, 1.1723 to 1.5781 | 10 | 1.186463 to 1.578110 | 1.038910 to 1.172255 |
| 16 | 40.31747 | 143.6751 | 1.1865 | 574.7006 | 1.9998 | 1.1865 to 1.9998 | 0 | 1.186463 to 1.893389 | none |
| 17 | 35.91879 | 128 | 1.1142 | 512 | 1.8934 | 1.1142 to 1.8934 | 0 | 1.114250 to 1.770911 | none |
| 18 | 32 | -- | -- | 512 | 1.7709 | 1.0460 to 1.7709 | 4 | 1.046049 to 1.105261, 1.138866 to 1.633779 | none |
| 19 | 32 | -- | -- | 456.1401 | 1.6338 | 0.9884 to 1.1053, 1.1389 to 1.6338 | 8 | 0.988443 to 1.047008, 1.176287 to 1.515679 | 1.105261 to 1.138866 |
| 20 | 28.50876 | -- | -- | 406.3747 | 1.5157 | 0.9281 to 1.0470, 1.1763 to 1.5157 | 10 | 0.928055 to 0.941145, 1.201544 to 1.344052 | 1.047008 to 1.176287 |
| 21 | 25.39842 | -- | -- | 322.5398 | 1.3441 | 0.8375 to 0.9411, 1.2015 to 1.3441 | 13 | none | 0.809790 to 0.837485, 0.941145 to 1.095592, 1.160987 to 1.201544 |
| 22 | 20.15874 | -- | -- | 287.3503 | 1.1610 | 0.7431 to 0.8098, 1.0956 to 1.1610 | 16 | none | 0.665029 to 0.743108, 0.809790 to 1.095592 |
| 23 | 16 | -- | -- | 17.95939 | 0.6650 | 0.6195 to 0.6650 | 35 | none | 0.665029 to 0.983052, 1.097968 to 1.146666 |
| 24 | 28.50876 | -- | -- | 406.3747 | 1.5788 | 0.9831 to 1.0980, 1.1467 to 1.5788 | 8 | 0.983052 to 1.003479, 1.166457 to 1.411502 | 1.097968 to 1.146666 |
| 25 | 25.39842 | -- | -- | 362.0387 | 1.4115 | 0.9017 to 1.0035, 1.1665 to 1.4115 | 11 | 1.166457 to 1.225175 | 0.897281 to 0.901725, 1.003479 to 1.159371 |
| 26 | 22.62742 | -- | -- | 287.3503 | 1.2251 | 0.8202 to 0.8973, 1.1594 to 1.2252 | 15 | none | 0.763962 to 0.820182, 0.897281 to 0.967741, 0.989244 to 1.159371 |
| 27 | 17.95939 | -- | -- | 20.15874 | 0.7640 | 0.6990 to 0.7640, 0.9677 to 0.9892 | 23 | none | 0.665590 to 0.699030, 0.763962 to 0.967741 |
| 28 | 16 | -- | -- | -- | -- | 0.6046 to 0.6656 | 35 | none | 0.485316 to 0.604582 |
| 29 | 10.07937 | -- | -- | 11.31371 | 0.4853 | 0.4474 to 0.4853 | 39 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 45 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, high resistors, −40 °C, 2.97 V

Record [`20261227-042244-22d3943`](records/20261227-042244-22d3943.md), 1472 points, 1968 s on the fleet.

- Top frequency on a lock range: **2.1373 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2986 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2838 GHz (code 30) up to 0.2986 GHz (code 29): 14.7312 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1140 points pass the provisional crossing and amplitude rule. The top is 2.1373 GHz at code 0 and 575 µA (the top-frequency bench: 2.1346 GHz at 645 µA). The minima lie between 20.2 µA (code 30) and 144 µA (codes 0 to 5, 8 and 9), the maxima lie between 50.8 µA (code 30) and 575 µA (codes 0 and 1). The spans break once, so the lowest frequency reached without a gap from the top is 0.2986 GHz, at code 29 and 40.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 17.10 % under it. The 18 points outside the ratings are codes 29 and 30, from 256 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.39 mV; the take-off tail devices' junctions are forward-biased by up to 0.387 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 35.91879 | 143.6751 | 1.3017 | 574.7006 | 2.1373 | 1.3017 to 2.1373 | 0 | 1.301711 to 2.085492 | none |
| 1 | 35.91879 | 143.6751 | 1.2651 | 574.7006 | 2.0855 | 1.2651 to 2.0855 | 0 | 1.265076 to 2.028933 | none |
| 2 | 35.91879 | 143.6751 | 1.2246 | 512 | 2.0289 | 1.2246 to 2.0289 | 0 | 1.224569 to 1.966878 | none |
| 3 | 32 | 143.6751 | 1.1798 | 512 | 1.9669 | 1.1798 to 1.9669 | 0 | 1.179839 to 1.919843 | none |
| 4 | 32 | 143.6751 | 1.1483 | 512 | 1.9198 | 1.1483 to 1.9198 | 0 | 1.148291 to 1.845032 | none |
| 5 | 32 | 143.6751 | 1.0967 | 456.1401 | 1.8450 | 1.0967 to 1.8450 | 0 | 1.096654 to 1.764001 | none |
| 6 | 28.50876 | 128 | 1.0370 | 456.1401 | 1.7640 | 1.0370 to 1.7640 | 0 | 1.037039 to 1.671960 | none |
| 7 | 28.50876 | 128 | 0.9712 | 406.3747 | 1.6720 | 0.9712 to 1.6720 | 0 | 1.184693 to 1.671960 | none |
| 8 | 32 | 143.6751 | 1.1847 | 512 | 1.9641 | 1.1847 to 1.9641 | 0 | 1.184693 to 1.892313 | none |
| 9 | 32 | 143.6751 | 1.1362 | 512 | 1.8923 | 1.1362 to 1.8923 | 0 | 1.136209 to 1.814532 | none |
| 10 | 32 | 128 | 1.0826 | 456.1401 | 1.8145 | 1.0826 to 1.8145 | 0 | 1.082649 to 1.725657 | none |
| 11 | 28.50876 | 128 | 1.0208 | 456.1401 | 1.7257 | 1.0208 to 1.7257 | 0 | 1.020775 to 1.658431 | none |
| 12 | 28.50876 | 128 | 0.9780 | 406.3747 | 1.6584 | 0.9780 to 1.6584 | 0 | 0.977953 to 1.548571 | none |
| 13 | 25.39842 | 114.035 | 0.9060 | 362.0387 | 1.5486 | 0.9060 to 1.5486 | 0 | 0.905995 to 1.424395 | none |
| 14 | 25.39842 | 114.035 | 0.8271 | 322.5398 | 1.4244 | 0.8271 to 1.4244 | 0 | 0.827085 to 1.287918 | none |
| 15 | 22.62742 | 101.5937 | 0.7369 | 287.3503 | 1.2879 | 0.7369 to 1.2879 | 0 | 1.028205 to 1.287918 | none |
| 16 | 28.50876 | 128 | 1.0282 | 406.3747 | 1.7146 | 1.0282 to 1.7146 | 0 | 1.028205 to 1.610390 | none |
| 17 | 28.50876 | 128 | 0.9634 | 406.3747 | 1.6104 | 0.9634 to 1.6104 | 0 | 0.963441 to 1.492156 | none |
| 18 | 25.39842 | 114.035 | 0.8870 | 362.0387 | 1.4922 | 0.8870 to 1.4922 | 0 | 0.886977 to 1.358893 | none |
| 19 | 22.62742 | 101.5937 | 0.8050 | 322.5398 | 1.3589 | 0.8050 to 1.3589 | 0 | 0.805003 to 1.256598 | none |
| 20 | 22.62742 | 101.5937 | 0.7465 | 287.3503 | 1.2566 | 0.7465 to 1.2566 | 0 | 0.746531 to 1.099579 | none |
| 21 | 20.15874 | 90.50967 | 0.6495 | 256 | 1.0996 | 0.6495 to 1.0996 | 0 | 0.649525 to 0.933861 | none |
| 22 | 16 | 71.83757 | 0.5388 | 203.1873 | 0.9339 | 0.5388 to 0.9339 | 0 | 0.538847 to 0.753581 | none |
| 23 | 12.69921 | 57.01752 | 0.4209 | 161.2699 | 0.7536 | 0.4209 to 0.7536 | 0 | none | 0.753581 to 0.815242 |
| 24 | 22.62742 | 101.5937 | 0.8152 | 322.5398 | 1.3268 | 0.8152 to 1.3268 | 0 | 0.815242 to 1.176424 | none |
| 25 | 20.15874 | 90.50967 | 0.7238 | 256 | 1.1764 | 0.7238 to 1.1764 | 0 | 0.723837 to 1.014297 | none |
| 26 | 17.95939 | 80.63495 | 0.6212 | 228.0701 | 1.0143 | 0.6212 to 1.0143 | 0 | 0.621214 to 0.840325 | none |
| 27 | 14.25438 | 64 | 0.5103 | 181.0193 | 0.8403 | 0.5103 to 0.8403 | 0 | 0.510253 to 0.706392 | none |
| 28 | 12.69921 | 57.01752 | 0.4289 | 143.6751 | 0.7064 | 0.4289 to 0.7064 | 0 | 0.428866 to 0.509307 | none |
| 29 | 8.979696 | 40.31747 | 0.2986 | 101.5937 | 0.5093 | 0.2986 to 0.5093 | 2 | none | 0.283829 to 0.298560 |
| 30 | 8 | 20.15874 | 0.1553 | 50.79683 | 0.2838 | 0.1553 to 0.2838 | 16 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, high resistors, 125 °C, 2.97 V

Record [`20261227-042830-22d3943`](records/20261227-042830-22d3943.md), 1472 points, 1448 s on the fleet.

- Top frequency on a lock range: **1.7802 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2209 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2183 GHz (code 30) up to 0.2209 GHz (code 29): 2.6048 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1069 points pass the provisional crossing and amplitude rule. The top is 1.7802 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 1.7802 GHz at 2048 µA). The minima lie between 12.7 µA (code 30) and 144 µA (codes 0 to 2), the maxima lie between 35.9 µA (code 30) and 1290 µA (code 2). Code 1 has no maximum inside the grid. The spans break once, so the lowest frequency reached without a gap from the top is 0.2209 GHz, at code 29 and 25.4 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 30.95 % under it. The 3 points outside the ratings are code 30, from 1290 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.18 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 143.6751 | 1.2645 | 64 | 1.3578 | 1.2645 to 1.7802 | 0 | 1.264536 to 1.724626 | none |
| 1 | 57.01752 | 143.6751 | 1.2207 | -- | -- | 1.2207 to 1.7246 | 0 | 1.220693 to 1.665271 | none |
| 2 | 57.01752 | 143.6751 | 1.1739 | 1290.159 | 1.6652 | 1.1739 to 1.6653 | 0 | 1.173874 to 1.601767 | none |
| 3 | 50.79683 | 128 | 1.1243 | 1024 | 1.6017 | 1.1243 to 1.6018 | 0 | 1.124274 to 1.552467 | none |
| 4 | 50.79683 | 128 | 1.0864 | 812.7493 | 1.5524 | 1.0864 to 1.5525 | 0 | 1.086435 to 1.483974 | none |
| 5 | 45.25483 | 128 | 1.0283 | 456.1401 | 1.4840 | 1.0283 to 1.4840 | 0 | 1.028296 to 1.410867 | none |
| 6 | 45.25483 | 128 | 0.9678 | 406.3747 | 1.4109 | 0.9678 to 1.4109 | 0 | 0.967751 to 1.332274 | none |
| 7 | 40.31747 | 114.035 | 0.8999 | 362.0387 | 1.3323 | 0.8999 to 1.3323 | 0 | 1.109399 to 1.332274 | none |
| 8 | 50.79683 | 128 | 1.1094 | 456.1401 | 1.5705 | 1.1094 to 1.5705 | 0 | 1.109399 to 1.502212 | none |
| 9 | 45.25483 | 128 | 1.0532 | 406.3747 | 1.5022 | 1.0532 to 1.5022 | 0 | 1.053244 to 1.428972 | none |
| 10 | 45.25483 | 128 | 0.9944 | 406.3747 | 1.4290 | 0.9944 to 1.4290 | 0 | 0.994401 to 1.350277 | none |
| 11 | 40.31747 | 114.035 | 0.9295 | 362.0387 | 1.3503 | 0.9295 to 1.3503 | 0 | 0.929494 to 1.288355 | none |
| 12 | 40.31747 | 114.035 | 0.8828 | 322.5398 | 1.2884 | 0.8828 to 1.2884 | 0 | 0.882821 to 1.198531 | none |
| 13 | 35.91879 | 101.5937 | 0.8103 | 287.3503 | 1.1985 | 0.8103 to 1.1985 | 0 | 0.810286 to 1.103105 | none |
| 14 | 32 | 90.50967 | 0.7338 | 256 | 1.1031 | 0.7338 to 1.1031 | 0 | 0.733756 to 1.002889 | none |
| 15 | 28.50876 | 80.63495 | 0.6515 | 228.0701 | 1.0029 | 0.6515 to 1.0029 | 0 | 0.914221 to 1.002889 | none |
| 16 | 40.31747 | 114.035 | 0.9142 | 322.5398 | 1.3074 | 0.9142 to 1.3074 | 0 | 0.914221 to 1.216907 | none |
| 17 | 35.91879 | 101.5937 | 0.8449 | 287.3503 | 1.2169 | 0.8449 to 1.2169 | 0 | 0.844926 to 1.121601 | none |
| 18 | 32 | 101.5937 | 0.7707 | 287.3503 | 1.1216 | 0.7707 to 1.1216 | 0 | 0.770661 to 1.020779 | none |
| 19 | 28.50876 | 90.50967 | 0.6898 | 256 | 1.0208 | 0.6898 to 1.0208 | 0 | 0.689824 to 0.943801 | none |
| 20 | 25.39842 | 80.63495 | 0.6311 | 228.0701 | 0.9438 | 0.6311 to 0.9438 | 0 | 0.631081 to 0.833769 | none |
| 21 | 22.62742 | 71.83757 | 0.5435 | 181.0193 | 0.8338 | 0.5435 to 0.8338 | 0 | 0.543512 to 0.718216 | none |
| 22 | 17.95939 | 57.01752 | 0.4487 | 161.2699 | 0.7182 | 0.4487 to 0.7182 | 0 | 0.448687 to 0.594870 | none |
| 23 | 14.25438 | 45.25483 | 0.3513 | 128 | 0.5949 | 0.3513 to 0.5949 | 0 | none | 0.594870 to 0.672453 |
| 24 | 28.50876 | 80.63495 | 0.6725 | 228.0701 | 0.9634 | 0.6725 to 0.9634 | 0 | 0.672453 to 0.852700 | none |
| 25 | 25.39842 | 71.83757 | 0.5849 | 203.1873 | 0.8527 | 0.5849 to 0.8527 | 0 | 0.584871 to 0.738576 | none |
| 26 | 20.15874 | 64 | 0.4945 | 161.2699 | 0.7386 | 0.4945 to 0.7386 | 0 | 0.494457 to 0.616184 | none |
| 27 | 16 | 50.79683 | 0.3968 | 128 | 0.6162 | 0.3968 to 0.6162 | 0 | 0.396846 to 0.519406 | none |
| 28 | 12.69921 | 40.31747 | 0.3261 | 114.035 | 0.5194 | 0.3261 to 0.5194 | 0 | 0.326095 to 0.379887 | none |
| 29 | 8 | 25.39842 | 0.2209 | 71.83757 | 0.3799 | 0.2209 to 0.3799 | 0 | none | 0.218302 to 0.220907 |
| 30 | 8 | 12.69921 | 0.1122 | 35.91879 | 0.2183 | 0.1122 to 0.2183 | 3 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, high resistors, 125 °C, 3.30 V

Record [`20261227-043330-22d3943`](records/20261227-043330-22d3943.md), 1472 points, 1586 s on the fleet.

- Top frequency on a lock range: **2.0209 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1301 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1041 points pass the provisional crossing and amplitude rule. The top is 2.0209 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.0209 GHz at 2048 µA). The minima lie between 14.3 µA (code 30) and 144 µA (codes 0 to 5, 8 and 9), the maxima lie between 50.8 µA (code 30) and 1625 µA (code 4). Codes 0, 1 and 3 have no maximum inside the grid. There is no gap: the codes' spans meet down to 0.1301 GHz, at code 30 and 14.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 21.61 % under it. No oscillating point is outside the ratings.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 64 | 143.6751 | 1.3784 | -- | -- | 1.3784 to 2.0209 | 0 | 1.378382 to 1.965819 | none |
| 1 | 64 | 143.6751 | 1.3364 | -- | -- | 1.3364 to 1.9658 | 0 | 1.336376 to 1.906832 | none |
| 2 | 57.01752 | 143.6751 | 1.2909 | 64 | 1.3772 | 1.2909 to 1.9068 | 0 | 1.290898 to 1.843401 | none |
| 3 | 57.01752 | 143.6751 | 1.2416 | -- | -- | 1.2416 to 1.8434 | 0 | 1.241624 to 1.792720 | none |
| 4 | 57.01752 | 143.6751 | 1.2046 | 1625.499 | 1.7927 | 1.2046 to 1.7927 | 0 | 1.204639 to 1.720307 | none |
| 5 | 50.79683 | 143.6751 | 1.1486 | 1290.159 | 1.7203 | 1.1486 to 1.7203 | 0 | 1.148570 to 1.644843 | none |
| 6 | 50.79683 | 128 | 1.0860 | 512 | 1.6448 | 1.0860 to 1.6448 | 0 | 1.085958 to 1.564020 | none |
| 7 | 45.25483 | 128 | 1.0181 | 456.1401 | 1.5640 | 1.0181 to 1.5640 | 0 | 1.225153 to 1.564020 | none |
| 8 | 57.01752 | 143.6751 | 1.2252 | 1290.159 | 1.8083 | 1.2252 to 1.8084 | 0 | 1.225153 to 1.736938 | none |
| 9 | 50.79683 | 143.6751 | 1.1710 | 512 | 1.7369 | 1.1710 to 1.7369 | 0 | 1.171027 to 1.662442 | none |
| 10 | 50.79683 | 128 | 1.1108 | 512 | 1.6624 | 1.1108 to 1.6624 | 0 | 1.110789 to 1.581458 | none |
| 11 | 45.25483 | 128 | 1.0453 | 456.1401 | 1.5815 | 1.0453 to 1.5815 | 0 | 1.045269 to 1.514478 | none |
| 12 | 45.25483 | 128 | 0.9972 | 406.3747 | 1.5145 | 0.9972 to 1.5145 | 0 | 0.997193 to 1.419255 | none |
| 13 | 40.31747 | 114.035 | 0.9208 | 406.3747 | 1.4193 | 0.9208 to 1.4193 | 0 | 0.920804 to 1.316074 | none |
| 14 | 35.91879 | 101.5937 | 0.8399 | 362.0387 | 1.3161 | 0.8399 to 1.3161 | 0 | 0.839857 to 1.204130 | none |
| 15 | 32 | 90.50967 | 0.7520 | 322.5398 | 1.2041 | 0.7520 to 1.2041 | 0 | 1.026638 to 1.204130 | none |
| 16 | 45.25483 | 128 | 1.0266 | 406.3747 | 1.5332 | 1.0266 to 1.5332 | 0 | 1.026638 to 1.437249 | none |
| 17 | 40.31747 | 114.035 | 0.9536 | 406.3747 | 1.4372 | 0.9536 to 1.4372 | 0 | 0.953565 to 1.333454 | none |
| 18 | 35.91879 | 114.035 | 0.8760 | 362.0387 | 1.3335 | 0.8760 to 1.3335 | 0 | 0.876032 to 1.221007 | none |
| 19 | 32 | 101.5937 | 0.7890 | 322.5398 | 1.2210 | 0.7890 to 1.2210 | 0 | 0.789049 to 1.130186 | none |
| 20 | 28.50876 | 90.50967 | 0.7242 | 287.3503 | 1.1302 | 0.7242 to 1.1302 | 0 | 0.724182 to 1.002407 | none |
| 21 | 25.39842 | 80.63495 | 0.6265 | 256 | 1.0024 | 0.6265 to 1.0024 | 0 | 0.626532 to 0.869404 | none |
| 22 | 20.15874 | 64 | 0.5220 | 203.1873 | 0.8694 | 0.5220 to 0.8694 | 0 | 0.522020 to 0.725384 | none |
| 23 | 16 | 50.79683 | 0.4105 | 161.2699 | 0.7254 | 0.4105 to 0.7254 | 0 | none | 0.725384 to 0.766004 |
| 24 | 32 | 90.50967 | 0.7660 | 287.3503 | 1.1479 | 0.7660 to 1.1479 | 0 | 0.766004 to 1.020107 | none |
| 25 | 25.39842 | 80.63495 | 0.6703 | 256 | 1.0201 | 0.6703 to 1.0201 | 0 | 0.670295 to 0.886838 | none |
| 26 | 22.62742 | 71.83757 | 0.5679 | 203.1873 | 0.8868 | 0.5679 to 0.8868 | 0 | 0.567894 to 0.742999 | none |
| 27 | 17.95939 | 57.01752 | 0.4577 | 161.2699 | 0.7430 | 0.4577 to 0.7430 | 0 | 0.457686 to 0.625661 | none |
| 28 | 14.25438 | 45.25483 | 0.3763 | 143.6751 | 0.6257 | 0.3763 to 0.6257 | 0 | 0.376295 to 0.459997 | none |
| 29 | 8.979696 | 32 | 0.2568 | 90.50967 | 0.4600 | 0.2568 to 0.4600 | 0 | 0.256809 to 0.266720 | none |
| 30 | 8 | 14.25438 | 0.1301 | 50.79683 | 0.2667 | 0.1301 to 0.2667 | 0 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### tt transistors, high resistors, 125 °C, 3.63 V

Record [`20261227-044410-22d3943`](records/20261227-044410-22d3943.md), 1472 points, 1864 s on the fleet.

- Top frequency on a lock range: **2.2403 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.6633 GHz**, at load code 22.
- Gaps: 4.
  - From 0.3969 GHz (code 29) up to 0.5062 GHz (code 28): 109.2518 MHz that no code reaches on a lock range.
  - From 0.5472 GHz (code 28) up to 0.5517 GHz (code 23): 4.4952 MHz that no code reaches on a lock range.
  - From 0.5920 GHz (code 23) up to 0.5982 GHz (code 27): 6.1845 MHz that no code reaches on a lock range.
  - From 0.6522 GHz (code 27) up to 0.6633 GHz (code 22): 11.0481 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 1021 points pass the provisional crossing and amplitude rule. The top is 2.2403 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.2403 GHz at 2048 µA). The minima lie between 128 µA (codes 7, 11, 12, 16 and 17) and 144 µA (codes 0 to 6 and 8 to 10), the maxima lie between 11.3 µA (code 29) and 1625 µA (code 9). Codes 13 to 15 and 18 to 29 have no minimum inside the grid. Codes 1, 2, 4, 21 and 26 to 28 have no maximum inside the grid. The spans break 4 times, so the lowest frequency reached without a gap from the top is 0.6633 GHz, at code 22 and 40.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 13.10 % under it. The 309 points outside the ratings are codes 13 to 15 and 18 to 30, from 8.98 to 2048 µA, where the take-off pair's drains, the `clk` outputs, reach 3.6396 V, 9.56 mV above the 3.63 V supply, and their |Vds| reaches 3.6322 V; the worst excursions: xr3_vsub 3.6396 V, xr4_vsub 3.6395 V; counting them, the lowest frequency reached without a gap from the top is 0.1482 GHz, at code 30 and 16 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 64 | 143.6751 | 1.4763 | 71.83757 | 1.5483 | 1.4763 to 2.2403 | 0 | 1.476269 to 2.186293 | none |
| 1 | 64 | 143.6751 | 1.4364 | -- | -- | 1.4364 to 2.1863 | 0 | 1.436382 to 2.128127 | none |
| 2 | 64 | 143.6751 | 1.3930 | -- | -- | 1.3930 to 2.1281 | 0 | 1.393030 to 2.065515 | none |
| 3 | 57.01752 | 143.6751 | 1.3458 | 64 | 1.4285 | 1.3458 to 2.0655 | 0 | 1.345759 to 2.013764 | none |
| 4 | 57.01752 | 143.6751 | 1.3089 | -- | -- | 1.3089 to 2.0138 | 0 | 1.308939 to 1.941608 | none |
| 5 | 57.01752 | 143.6751 | 1.2537 | 645.0796 | 1.9385 | 1.2537 to 1.9416 | 0 | 1.253726 to 1.863520 | none |
| 6 | 50.79683 | 143.6751 | 1.1933 | 1290.159 | 1.8634 | 1.1933 to 1.8635 | 0 | 1.193337 to 1.782172 | none |
| 7 | 50.79683 | 128 | 1.1265 | 574.7006 | 1.7822 | 1.1265 to 1.7822 | 0 | 1.327136 to 1.782172 | none |
| 8 | 57.01752 | 143.6751 | 1.3271 | 645.0796 | 2.0242 | 1.3271 to 2.0283 | 0 | 1.327136 to 1.956228 | none |
| 9 | 57.01752 | 143.6751 | 1.2738 | 1625.499 | 1.9562 | 1.2738 to 1.9562 | 0 | 1.273843 to 1.880262 | none |
| 10 | 50.79683 | 143.6751 | 1.2156 | 574.7006 | 1.8803 | 1.2156 to 1.8803 | 0 | 1.215601 to 1.798562 | none |
| 11 | 50.79683 | 128 | 1.1512 | 574.7006 | 1.7986 | 1.1512 to 1.7986 | 0 | 1.151210 to 1.729553 | none |
| 12 | 45.25483 | 128 | 1.1001 | 512 | 1.7296 | 1.1001 to 1.7296 | 0 | 1.100137 to 1.631534 | none |
| 13 | 45.25483 | -- | -- | 456.1401 | 1.6315 | 1.0240 to 1.6315 | 2 | 1.024015 to 1.063297, 1.109588 to 1.523569 | none |
| 14 | 40.31747 | -- | -- | 456.1401 | 1.5236 | 0.9555 to 1.0633, 1.1096 to 1.5236 | 6 | 0.955546 to 0.974431, 1.124715 to 1.404822 | 1.063297 to 1.109588 |
| 15 | 35.91879 | -- | -- | 406.3747 | 1.4048 | 0.8809 to 0.9744, 1.1247 to 1.4048 | 9 | 1.127670 to 1.404822 | 0.974431 to 1.124715 |
| 16 | 45.25483 | 128 | 1.1277 | 512 | 1.7475 | 1.1277 to 1.7475 | 0 | 1.127670 to 1.648588 | none |
| 17 | 45.25483 | 128 | 1.0542 | 456.1401 | 1.6486 | 1.0542 to 1.6486 | 0 | 1.054248 to 1.092685, 1.135664 to 1.539325 | none |
| 18 | 40.31747 | -- | -- | 456.1401 | 1.5393 | 0.9796 to 1.0927, 1.1357 to 1.5393 | 5 | 0.979551 to 1.002958, 1.149136 to 1.419373 | 1.092685 to 1.135664 |
| 19 | 35.91879 | -- | -- | 406.3747 | 1.4194 | 0.9061 to 1.0030, 1.1491 to 1.4194 | 8 | 0.906077 to 0.935166, 1.180992 to 1.316512 | 1.002958 to 1.149136 |
| 20 | 32 | -- | -- | 362.0387 | 1.3165 | 0.8569 to 0.9352, 1.1810 to 1.3165 | 11 | none | 0.837432 to 0.856925, 0.935166 to 1.124537, 1.175393 to 1.180992 |
| 21 | 28.50876 | -- | -- | -- | -- | 0.7681 to 0.8374, 1.1245 to 1.1754 | 14 | none | 0.722594 to 0.768082, 0.837432 to 0.973508, 0.988753 to 1.124537 |
| 22 | 22.62742 | -- | -- | 25.39842 | 0.7226 | 0.6633 to 0.7226, 0.9735 to 0.9888 | 24 | none | 0.592023 to 0.663282, 0.722594 to 0.973508 |
| 23 | 17.95939 | -- | -- | 20.15874 | 0.5920 | 0.5517 to 0.5920 | 34 | none | 0.592023 to 0.885109, 0.978263 to 1.203518 |
| 24 | 32 | -- | -- | 362.0387 | 1.3317 | 0.8851 to 0.9783, 1.2035 to 1.3317 | 10 | none | 0.878234 to 0.885109, 0.978263 to 1.134791, 1.188541 to 1.203518 |
| 25 | 28.50876 | -- | -- | 322.5398 | 1.1885 | 0.8006 to 0.8782, 1.1348 to 1.1885 | 13 | none | 0.778014 to 0.800594, 0.878234 to 0.984339, 1.004773 to 1.134791 |
| 26 | 25.39842 | -- | -- | -- | -- | 0.7018 to 0.7780, 0.9843 to 1.0048 | 21 | none | 0.652234 to 0.701768, 0.778014 to 0.984339 |
| 27 | 20.15874 | -- | -- | -- | -- | 0.5982 to 0.6522 | 33 | none | 0.547207 to 0.598207 |
| 28 | 16 | -- | -- | -- | -- | 0.5062 to 0.5472 | 35 | none | 0.396902 to 0.506153 |
| 29 | 10.07937 | -- | -- | 11.31371 | 0.3969 | 0.3639 to 0.3969 | 39 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 45 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, typical resistors, −40 °C, 2.97 V

Record [`20261227-045031-22d3943`](records/20261227-045031-22d3943.md), 1472 points, 1422 s on the fleet.

- Top frequency on a lock range: **2.8746 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2074 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1084 points pass the provisional crossing and amplitude rule. The top is 2.8746 GHz at code 0 and 645 µA (the top-frequency bench: 2.8746 GHz at 645 µA). The minima lie between 22.6 µA (code 30) and 144 µA (codes 1 to 11 and 16), the maxima lie between 64 µA (code 30) and 645 µA (codes 0 to 3 and 8). There is no gap: the codes' spans meet down to 0.2074 GHz, at code 30 and 22.6 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 9 points outside the ratings are code 30, from 575 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.798 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 45.25483 | 128 | 1.7182 | 645.0796 | 2.8746 | 1.7181 to 2.8746 | 0 | 1.718094 to 2.815189 | none |
| 1 | 45.25483 | 143.6751 | 1.6768 | 645.0796 | 2.8152 | 1.6768 to 2.8152 | 0 | 1.676789 to 2.748370 | none |
| 2 | 40.31747 | 143.6751 | 1.6309 | 645.0796 | 2.7484 | 1.6309 to 2.7484 | 0 | 1.630936 to 2.673394 | none |
| 3 | 40.31747 | 143.6751 | 1.5798 | 645.0796 | 2.6734 | 1.5798 to 2.6734 | 0 | 1.579804 to 2.618129 | none |
| 4 | 40.31747 | 143.6751 | 1.5435 | 574.7006 | 2.6181 | 1.5435 to 2.6181 | 0 | 1.543458 to 2.531086 | none |
| 5 | 40.31747 | 143.6751 | 1.4818 | 574.7006 | 2.5311 | 1.4818 to 2.5311 | 0 | 1.481766 to 2.432181 | none |
| 6 | 35.91879 | 143.6751 | 1.4127 | 574.7006 | 2.4322 | 1.4127 to 2.4322 | 0 | 1.412655 to 2.324179 | none |
| 7 | 35.91879 | 143.6751 | 1.3360 | 512 | 2.3242 | 1.3360 to 2.3242 | 0 | 1.572751 to 2.324179 | none |
| 8 | 40.31747 | 143.6751 | 1.5728 | 645.0796 | 2.6512 | 1.5728 to 2.6512 | 0 | 1.572751 to 2.567166 | none |
| 9 | 40.31747 | 143.6751 | 1.5146 | 574.7006 | 2.5672 | 1.5146 to 2.5672 | 0 | 1.514598 to 2.471407 | none |
| 10 | 35.91879 | 143.6751 | 1.4495 | 574.7006 | 2.4714 | 1.4495 to 2.4714 | 0 | 1.449476 to 2.364598 | none |
| 11 | 35.91879 | 143.6751 | 1.3770 | 512 | 2.3646 | 1.3770 to 2.3646 | 0 | 1.376973 to 2.285116 | none |
| 12 | 35.91879 | 128 | 1.3258 | 512 | 2.2851 | 1.3258 to 2.2851 | 0 | 1.325759 to 2.154710 | none |
| 13 | 32 | 128 | 1.2357 | 456.1401 | 2.1547 | 1.2357 to 2.1547 | 0 | 1.235684 to 2.007706 | none |
| 14 | 32 | 128 | 1.1385 | 456.1401 | 2.0077 | 1.1385 to 2.0077 | 0 | 1.138469 to 1.841177 | none |
| 15 | 28.50876 | 114.035 | 1.0251 | 406.3747 | 1.8412 | 1.0251 to 1.8412 | 0 | 1.369822 to 1.841177 | none |
| 16 | 35.91879 | 143.6751 | 1.3698 | 512 | 2.3299 | 1.3698 to 2.3299 | 0 | 1.369822 to 2.199961 | none |
| 17 | 32 | 128 | 1.2854 | 512 | 2.2000 | 1.2854 to 2.2000 | 0 | 1.285425 to 2.056834 | none |
| 18 | 32 | 128 | 1.1922 | 456.1401 | 2.0568 | 1.1922 to 2.0568 | 0 | 1.192196 to 1.892145 | none |
| 19 | 28.50876 | 114.035 | 1.0866 | 406.3747 | 1.8921 | 1.0866 to 1.8921 | 0 | 1.086627 to 1.763601 | none |
| 20 | 28.50876 | 114.035 | 1.0142 | 362.0387 | 1.7636 | 1.0142 to 1.7636 | 0 | 1.014161 to 1.561045 | none |
| 21 | 25.39842 | 101.5937 | 0.8882 | 322.5398 | 1.5610 | 0.8882 to 1.5610 | 0 | 0.888159 to 1.342258 | none |
| 22 | 20.15874 | 80.63495 | 0.7458 | 256 | 1.3423 | 0.7458 to 1.3423 | 0 | 0.745812 to 1.103638 | none |
| 23 | 16 | 64 | 0.5923 | 203.1873 | 1.1036 | 0.5923 to 1.1036 | 0 | 1.077287 to 1.103638 | none |
| 24 | 28.50876 | 114.035 | 1.0773 | 362.0387 | 1.8159 | 1.0773 to 1.8159 | 0 | 1.077287 to 1.617097 | none |
| 25 | 25.39842 | 101.5937 | 0.9575 | 322.5398 | 1.6171 | 0.9575 to 1.6171 | 0 | 0.957517 to 1.395913 | none |
| 26 | 22.62742 | 90.50967 | 0.8245 | 287.3503 | 1.3959 | 0.8245 to 1.3959 | 0 | 0.824525 to 1.162787 | none |
| 27 | 17.95939 | 71.83757 | 0.6754 | 228.0701 | 1.1628 | 0.6754 to 1.1628 | 0 | 0.675397 to 0.986568 | none |
| 28 | 16 | 64 | 0.5717 | 181.0193 | 0.9866 | 0.5717 to 0.9866 | 0 | 0.571712 to 0.714702 | none |
| 29 | 10.07937 | 40.31747 | 0.3985 | 128 | 0.7147 | 0.3985 to 0.7147 | 0 | 0.398474 to 0.406289 | none |
| 30 | 8 | 22.62742 | 0.2074 | 64 | 0.4063 | 0.2074 to 0.4063 | 9 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, typical resistors, −40 °C, 3.30 V

Record [`20261227-045131-22d3943`](records/20261227-045131-22d3943.md), 1472 points, 1479 s on the fleet.

- Top frequency on a lock range: **3.1733 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2348 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1075 points pass the provisional crossing and amplitude rule. The top is 3.1733 GHz at code 0 and 813 µA (the top-frequency bench: 3.1733 GHz at 813 µA). The minima lie between 25.4 µA (code 30) and 144 µA (codes 4 to 7, 9 to 12 and 16), the maxima lie between 80.6 µA (code 30) and 813 µA (code 0). There is no gap: the codes' spans meet down to 0.2348 GHz, at code 30 and 25.4 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 5 points outside the ratings are code 30, from 912 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.625 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 45.25483 | 114.035 | 1.8063 | 812.7493 | 3.1733 | 1.8062 to 3.1733 | 0 | 1.806233 to 3.117349 | none |
| 1 | 45.25483 | 128 | 1.7682 | 724.0773 | 3.1173 | 1.7682 to 3.1173 | 0 | 1.768158 to 3.054519 | none |
| 2 | 45.25483 | 128 | 1.7258 | 724.0773 | 3.0545 | 1.7258 to 3.0545 | 0 | 1.725813 to 2.982731 | none |
| 3 | 40.31747 | 128 | 1.6784 | 724.0773 | 2.9827 | 1.6784 to 2.9827 | 0 | 1.678423 to 2.926581 | none |
| 4 | 40.31747 | 143.6751 | 1.6434 | 724.0773 | 2.9266 | 1.6434 to 2.9266 | 0 | 1.643409 to 2.838611 | none |
| 5 | 40.31747 | 143.6751 | 1.5844 | 645.0796 | 2.8386 | 1.5844 to 2.8386 | 0 | 1.584430 to 2.742186 | none |
| 6 | 40.31747 | 143.6751 | 1.5175 | 645.0796 | 2.7422 | 1.5175 to 2.7422 | 0 | 1.517485 to 2.630085 | none |
| 7 | 35.91879 | 143.6751 | 1.4414 | 645.0796 | 2.6301 | 1.4414 to 2.6301 | 0 | 1.672192 to 2.630085 | none |
| 8 | 40.31747 | 128 | 1.6722 | 724.0773 | 2.9612 | 1.6722 to 2.9612 | 0 | 1.672192 to 2.875174 | none |
| 9 | 40.31747 | 143.6751 | 1.6175 | 724.0773 | 2.8752 | 1.6175 to 2.8752 | 0 | 1.617511 to 2.783264 | none |
| 10 | 40.31747 | 143.6751 | 1.5550 | 645.0796 | 2.7833 | 1.5550 to 2.7833 | 0 | 1.554966 to 2.675767 | none |
| 11 | 35.91879 | 143.6751 | 1.4839 | 645.0796 | 2.6758 | 1.4839 to 2.6758 | 0 | 1.483949 to 2.589467 | none |
| 12 | 35.91879 | 143.6751 | 1.4315 | 574.7006 | 2.5895 | 1.4315 to 2.5895 | 0 | 1.431485 to 2.460397 | none |
| 13 | 35.91879 | 128 | 1.3436 | 574.7006 | 2.4604 | 1.3436 to 2.4604 | 0 | 1.343620 to 2.310414 | none |
| 14 | 32 | 128 | 1.2417 | 512 | 2.3104 | 1.2417 to 2.3104 | 0 | 1.241673 to 2.136727 | none |
| 15 | 28.50876 | 114.035 | 1.1281 | 456.1401 | 2.1367 | 1.1281 to 2.1367 | 0 | 1.476823 to 2.136727 | none |
| 16 | 35.91879 | 143.6751 | 1.4768 | 645.0796 | 2.6393 | 1.4768 to 2.6393 | 0 | 1.476823 to 2.513390 | none |
| 17 | 35.91879 | 128 | 1.3953 | 574.7006 | 2.5134 | 1.3953 to 2.5134 | 0 | 1.395293 to 2.363671 | none |
| 18 | 32 | 128 | 1.3005 | 512 | 2.3637 | 1.3005 to 2.3637 | 0 | 1.300538 to 2.194027 | none |
| 19 | 28.50876 | 128 | 1.1945 | 512 | 2.1940 | 1.1945 to 2.1940 | 0 | 1.194538 to 2.054945 | none |
| 20 | 28.50876 | 114.035 | 1.1141 | 456.1401 | 2.0549 | 1.1141 to 2.0549 | 0 | 1.114076 to 1.833302 | none |
| 21 | 25.39842 | 101.5937 | 0.9815 | 406.3747 | 1.8333 | 0.9815 to 1.8333 | 0 | 0.981477 to 1.589445 | none |
| 22 | 22.62742 | 90.50967 | 0.8305 | 322.5398 | 1.5894 | 0.8305 to 1.5894 | 0 | 0.830462 to 1.315241 | none |
| 23 | 17.95939 | 71.83757 | 0.6623 | 256 | 1.3152 | 0.6623 to 1.3152 | 0 | 1.185749 to 1.315241 | none |
| 24 | 28.50876 | 114.035 | 1.1857 | 456.1401 | 2.1193 | 1.1857 to 2.1193 | 0 | 1.185749 to 1.901593 | none |
| 25 | 25.39842 | 114.035 | 1.0616 | 406.3747 | 1.9016 | 1.0616 to 1.9016 | 0 | 1.061643 to 1.651720 | none |
| 26 | 22.62742 | 101.5937 | 0.9216 | 362.0387 | 1.6517 | 0.9216 to 1.6517 | 0 | 0.921587 to 1.385354 | none |
| 27 | 20.15874 | 80.63495 | 0.7589 | 287.3503 | 1.3854 | 0.7589 to 1.3854 | 0 | 0.758887 to 1.173204 | none |
| 28 | 16 | 71.83757 | 0.6432 | 228.0701 | 1.1732 | 0.6432 to 1.1732 | 0 | 0.643157 to 0.854687 | none |
| 29 | 11.31371 | 45.25483 | 0.4495 | 161.2699 | 0.8547 | 0.4495 to 0.8547 | 0 | 0.449464 to 0.490870 | none |
| 30 | 8 | 25.39842 | 0.2348 | 80.63495 | 0.4909 | 0.2348 to 0.4909 | 5 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, typical resistors, −40 °C, 3.63 V

Record [`20261227-045251-22d3943`](records/20261227-045251-22d3943.md), 1472 points, 1419 s on the fleet.

- Top frequency on a lock range: **3.4373 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.9441 GHz**, at load code 27.
- Gaps: 3.
  - From 0.3797 GHz (code 30) up to 0.6454 GHz (code 29): 265.6870 MHz that no code reaches on a lock range.
  - From 0.6975 GHz (code 29) up to 0.8485 GHz (code 28): 150.9733 MHz that no code reaches on a lock range.
  - From 0.9416 GHz (code 23) up to 0.9441 GHz (code 27): 2.4276 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1068 points pass the provisional crossing and amplitude rule. The top is 3.4373 GHz at code 0 and 912 µA (the top-frequency bench: 3.4346 GHz at 813 µA). The minima lie between 114 µA (codes 0 to 3 and 8) and 144 µA (codes 7 and 12), the maxima lie between 287 µA (code 28) and 912 µA (code 0). Codes 15, 20 to 23 and 25 to 30 have no minimum inside the grid. Codes 29 and 30 have no maximum inside the grid. The spans break 3 times, so the lowest frequency reached without a gap from the top is 0.9441 GHz, at code 27 and 40.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 172 points outside the ratings are codes 15, 20 to 23 and 25 to 30, from 10.1 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.353 mV; the take-off pair's drains, the `clk` outputs, reach 3.6382 V, 8.23 mV above the 3.63 V supply, and their |Vds| reaches 3.6338 V; the worst excursions: xr3_vsub 3.6381 V, xr4_vsub 3.6382 V; counting them, the lowest frequency reached without a gap from the top is 0.2614 GHz, at code 30 and 28.5 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 45.25483 | 114.035 | 1.8773 | 912.2803 | 3.4373 | 1.8773 to 3.4373 | 0 | 1.877286 to 3.383699 | none |
| 1 | 45.25483 | 114.035 | 1.8415 | 812.7493 | 3.3837 | 1.8415 to 3.3837 | 0 | 1.841492 to 3.324543 | none |
| 2 | 45.25483 | 114.035 | 1.8017 | 812.7493 | 3.3245 | 1.8017 to 3.3245 | 0 | 1.801699 to 3.256052 | none |
| 3 | 40.31747 | 114.035 | 1.7572 | 812.7493 | 3.2561 | 1.7572 to 3.2561 | 0 | 1.757183 to 3.199963 | none |
| 4 | 40.31747 | 128 | 1.7231 | 812.7493 | 3.2000 | 1.7231 to 3.2000 | 0 | 1.723134 to 3.112120 | none |
| 5 | 40.31747 | 128 | 1.6675 | 812.7493 | 3.1121 | 1.6675 to 3.1121 | 0 | 1.667458 to 3.018294 | none |
| 6 | 40.31747 | 128 | 1.6038 | 724.0773 | 3.0183 | 1.6038 to 3.0183 | 0 | 1.603797 to 2.907545 | none |
| 7 | 35.91879 | 143.6751 | 1.5298 | 724.0773 | 2.9075 | 1.5298 to 2.9075 | 0 | 1.751769 to 2.907545 | none |
| 8 | 40.31747 | 114.035 | 1.7518 | 812.7493 | 3.2354 | 1.7518 to 3.2354 | 0 | 1.751769 to 3.152070 | none |
| 9 | 40.31747 | 128 | 1.7004 | 812.7493 | 3.1521 | 1.7004 to 3.1521 | 0 | 1.700410 to 3.060305 | none |
| 10 | 40.31747 | 128 | 1.6414 | 724.0773 | 3.0603 | 1.6414 to 3.0603 | 0 | 1.641370 to 2.956294 | none |
| 11 | 35.91879 | 128 | 1.5736 | 724.0773 | 2.9563 | 1.5736 to 2.9563 | 0 | 1.573605 to 2.867050 | none |
| 12 | 35.91879 | 143.6751 | 1.5207 | 724.0773 | 2.8670 | 1.5207 to 2.8670 | 0 | 1.520692 to 2.735352 | none |
| 13 | 35.91879 | 128 | 1.4337 | 645.0796 | 2.7354 | 1.4337 to 2.7354 | 0 | 1.433740 to 2.580127 | none |
| 14 | 32 | 128 | 1.3320 | 645.0796 | 2.5801 | 1.3320 to 2.5801 | 0 | 1.331969 to 2.406689 | none |
| 15 | 32 | -- | -- | 574.7006 | 2.4067 | 1.2179 to 2.4067 | 2 | 1.567020 to 2.406689 | none |
| 16 | 35.91879 | 128 | 1.5670 | 724.0773 | 2.9215 | 1.5670 to 2.9215 | 0 | 1.567020 to 2.791931 | none |
| 17 | 35.91879 | 128 | 1.4872 | 645.0796 | 2.7919 | 1.4872 to 2.7919 | 0 | 1.487222 to 2.644828 | none |
| 18 | 32 | 128 | 1.3942 | 645.0796 | 2.6448 | 1.3942 to 2.6448 | 0 | 1.394205 to 2.474694 | none |
| 19 | 32 | 128 | 1.2862 | 574.7006 | 2.4747 | 1.2862 to 2.4747 | 0 | 1.286157 to 2.322209 | none |
| 20 | 28.50876 | -- | -- | 512 | 2.3222 | 1.2133 to 2.3222 | 3 | 1.213267 to 1.269012, 1.359386 to 2.094437 | none |
| 21 | 25.39842 | -- | -- | 456.1401 | 2.0944 | 1.1261 to 1.2690, 1.3594 to 2.0944 | 9 | 1.126112 to 1.135649, 1.359386 to 1.823925 | 1.269012 to 1.285210 |
| 22 | 22.62742 | -- | -- | 406.3747 | 1.8239 | 1.0095 to 1.1356, 1.2852 to 1.8239 | 12 | 1.302590 to 1.519870 | 0.941640 to 1.009525, 1.135649 to 1.285210 |
| 23 | 17.95939 | -- | -- | 322.5398 | 1.5199 | 0.8586 to 0.9416, 1.3026 to 1.5199 | 16 | 1.302590 to 1.519870 | 0.941640 to 1.278289 |
| 24 | 32 | 128 | 1.2783 | 574.7006 | 2.3952 | 1.2783 to 2.3952 | 0 | 1.278289 to 2.166849 | none |
| 25 | 28.50876 | -- | -- | 512 | 2.1668 | 1.1831 to 2.1668 | 6 | 1.183056 to 1.219687, 1.345511 to 1.908853 | none |
| 26 | 25.39842 | -- | -- | 406.3747 | 1.9089 | 1.0756 to 1.2197, 1.3455 to 1.9089 | 10 | 1.356325 to 1.604557 | 1.062913 to 1.075632, 1.219687 to 1.345511 |
| 27 | 20.15874 | -- | -- | 322.5398 | 1.6046 | 0.9441 to 1.0629, 1.3563 to 1.6046 | 14 | none | 0.930409 to 0.944068, 1.062913 to 1.264631, 1.353076 to 1.356325 |
| 28 | 17.95939 | -- | -- | 287.3503 | 1.3531 | 0.8485 to 0.9304, 1.2646 to 1.3531 | 18 | none | 0.697482 to 0.848455, 0.930409 to 1.264631 |
| 29 | 12.69921 | -- | -- | -- | -- | 0.6454 to 0.6975 | 38 | none | 0.379718 to 0.645405 |
| 30 | 8 | -- | -- | -- | -- | 0.3679 to 0.3797 | 44 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, typical resistors, 25 °C, 2.97 V

Record [`20261227-050001-22d3943`](records/20261227-050001-22d3943.md), 1472 points, 1401 s on the fleet.

- Top frequency on a lock range: **2.6616 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1779 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1044 points pass the provisional crossing and amplitude rule. The top is 2.6616 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.6616 GHz at 2048 µA). The minima lie between 18 µA (code 30) and 144 µA (codes 0 to 11), the maxima lie between 57 µA (code 30) and 645 µA (codes 0 to 3). There is no gap: the codes' spans meet down to 0.1779 GHz, at code 30 and 18 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 3 points outside the ratings are code 30, from 1290 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.29 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 143.6751 | 1.7276 | 645.0796 | 2.6595 | 1.7276 to 2.6616 | 0 | 1.727645 to 2.594392 | none |
| 1 | 57.01752 | 143.6751 | 1.6802 | 645.0796 | 2.5944 | 1.6802 to 2.5944 | 0 | 1.680215 to 2.523154 | none |
| 2 | 57.01752 | 143.6751 | 1.6282 | 645.0796 | 2.5232 | 1.6282 to 2.5232 | 0 | 1.628178 to 2.445529 | none |
| 3 | 50.79683 | 143.6751 | 1.5709 | 645.0796 | 2.4455 | 1.5709 to 2.4455 | 0 | 1.570883 to 2.388540 | none |
| 4 | 50.79683 | 143.6751 | 1.5297 | 574.7006 | 2.3885 | 1.5297 to 2.3885 | 0 | 1.529687 to 2.300255 | none |
| 5 | 50.79683 | 143.6751 | 1.4621 | 574.7006 | 2.3003 | 1.4621 to 2.3003 | 0 | 1.462101 to 2.203936 | none |
| 6 | 45.25483 | 143.6751 | 1.3877 | 512 | 2.2039 | 1.3877 to 2.2039 | 0 | 1.387682 to 2.100049 | none |
| 7 | 45.25483 | 143.6751 | 1.3069 | 512 | 2.1000 | 1.3069 to 2.1000 | 0 | 1.552698 to 2.100049 | none |
| 8 | 50.79683 | 143.6751 | 1.5527 | 574.7006 | 2.4112 | 1.5527 to 2.4112 | 0 | 1.552698 to 2.323718 | none |
| 9 | 50.79683 | 143.6751 | 1.4878 | 574.7006 | 2.3237 | 1.4878 to 2.3237 | 0 | 1.487820 to 2.227748 | none |
| 10 | 45.25483 | 143.6751 | 1.4164 | 512 | 2.2277 | 1.4164 to 2.2277 | 0 | 1.416429 to 2.123837 | none |
| 11 | 45.25483 | 143.6751 | 1.3388 | 512 | 2.1238 | 1.3388 to 2.1238 | 0 | 1.338759 to 2.043007 | none |
| 12 | 40.31747 | 128 | 1.2821 | 456.1401 | 2.0430 | 1.2821 to 2.0430 | 0 | 1.282138 to 1.918059 | none |
| 13 | 40.31747 | 128 | 1.1886 | 456.1401 | 1.9181 | 1.1886 to 1.9181 | 0 | 1.188634 to 1.780978 | none |
| 14 | 35.91879 | 114.035 | 1.0873 | 406.3747 | 1.7810 | 1.0873 to 1.7810 | 0 | 1.087317 to 1.629314 | none |
| 15 | 32 | 101.5937 | 0.9772 | 362.0387 | 1.6293 | 0.9772 to 1.6293 | 0 | 1.317773 to 1.629314 | none |
| 16 | 40.31747 | 128 | 1.3178 | 456.1401 | 2.0687 | 1.3178 to 2.0687 | 0 | 1.317773 to 1.943248 | none |
| 17 | 40.31747 | 128 | 1.2279 | 456.1401 | 1.9432 | 1.2279 to 1.9432 | 0 | 1.227925 to 1.805512 | none |
| 18 | 35.91879 | 114.035 | 1.1315 | 406.3747 | 1.8055 | 1.1315 to 1.8055 | 0 | 1.131451 to 1.653336 | none |
| 19 | 32 | 114.035 | 1.0241 | 362.0387 | 1.6533 | 1.0241 to 1.6533 | 0 | 1.024083 to 1.537076 | none |
| 20 | 32 | 101.5937 | 0.9465 | 322.5398 | 1.5371 | 0.9465 to 1.5371 | 0 | 0.946484 to 1.360795 | none |
| 21 | 25.39842 | 90.50967 | 0.8223 | 287.3503 | 1.3608 | 0.8223 to 1.3608 | 0 | 0.822277 to 1.175782 | none |
| 22 | 22.62742 | 71.83757 | 0.6897 | 228.0701 | 1.1758 | 0.6897 to 1.1758 | 0 | 0.689707 to 0.975204 | none |
| 23 | 17.95939 | 57.01752 | 0.5454 | 181.0193 | 0.9752 | 0.5454 to 0.9752 | 0 | none | 0.975204 to 0.998784 |
| 24 | 32 | 101.5937 | 0.9988 | 322.5398 | 1.5623 | 0.9988 to 1.5623 | 0 | 0.998784 to 1.386368 | none |
| 25 | 28.50876 | 90.50967 | 0.8783 | 287.3503 | 1.3864 | 0.8783 to 1.3864 | 0 | 0.878303 to 1.199343 | none |
| 26 | 22.62742 | 80.63495 | 0.7469 | 228.0701 | 1.1993 | 0.7469 to 1.1993 | 0 | 0.746915 to 0.998435 | none |
| 27 | 17.95939 | 64 | 0.6048 | 203.1873 | 0.9984 | 0.6048 to 0.9984 | 0 | 0.604823 to 0.848915 | none |
| 28 | 16 | 50.79683 | 0.5071 | 161.2699 | 0.8489 | 0.5071 to 0.8489 | 0 | 0.507124 to 0.618185 | none |
| 29 | 10.07937 | 35.91879 | 0.3462 | 114.035 | 0.6182 | 0.3462 to 0.6182 | 0 | 0.346229 to 0.355932 | none |
| 30 | 8 | 17.95939 | 0.1779 | 57.01752 | 0.3559 | 0.1779 to 0.3559 | 3 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, typical resistors, 25 °C, 3.30 V

Record [`20261227-062651-a2846fb`](records/20261227-062651-a2846fb.md), 1472 points, 1396 s on the fleet.

- Top frequency on a lock range: **2.9566 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2027 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1030 points pass the provisional crossing and amplitude rule. The top is 2.9566 GHz at code 0 and 813 µA (the top-frequency bench: 2.9566 GHz at 813 µA). The minima lie between 20.2 µA (code 30) and 144 µA (codes 0 to 12 and 16), the maxima lie between 71.8 µA (code 30) and 813 µA (code 0). There is no gap: the codes' spans meet down to 0.2027 GHz, at code 30 and 20.2 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 1 point outside the ratings is code 30, at 2048 µA, where the tail devices' junctions are forward-biased by up to 0.0241 mV; counting it changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 143.6751 | 1.8359 | 812.7493 | 2.9566 | 1.8359 to 2.9566 | 0 | 1.835853 to 2.893416 | none |
| 1 | 57.01752 | 143.6751 | 1.7912 | 724.0773 | 2.8934 | 1.7912 to 2.8934 | 0 | 1.791170 to 2.824380 | none |
| 2 | 57.01752 | 143.6751 | 1.7420 | 724.0773 | 2.8244 | 1.7420 to 2.8244 | 0 | 1.742047 to 2.747707 | none |
| 3 | 57.01752 | 143.6751 | 1.6878 | 724.0773 | 2.7477 | 1.6878 to 2.7477 | 0 | 1.687781 to 2.687961 | none |
| 4 | 50.79683 | 143.6751 | 1.6476 | 724.0773 | 2.6880 | 1.6476 to 2.6880 | 0 | 1.647628 to 2.599355 | none |
| 5 | 50.79683 | 143.6751 | 1.5828 | 645.0796 | 2.5994 | 1.5828 to 2.5994 | 0 | 1.582763 to 2.501311 | none |
| 6 | 50.79683 | 143.6751 | 1.5102 | 645.0796 | 2.5013 | 1.5102 to 2.5013 | 0 | 1.510247 to 2.393821 | none |
| 7 | 45.25483 | 143.6751 | 1.4291 | 574.7006 | 2.3938 | 1.4291 to 2.3938 | 0 | 1.670106 to 2.393821 | none |
| 8 | 50.79683 | 143.6751 | 1.6701 | 724.0773 | 2.7110 | 1.6701 to 2.7110 | 0 | 1.670106 to 2.623684 | none |
| 9 | 50.79683 | 143.6751 | 1.6079 | 645.0796 | 2.6237 | 1.6079 to 2.6237 | 0 | 1.607948 to 2.527058 | none |
| 10 | 50.79683 | 143.6751 | 1.5386 | 645.0796 | 2.5271 | 1.5386 to 2.5271 | 0 | 1.538619 to 2.419952 | none |
| 11 | 45.25483 | 143.6751 | 1.4612 | 574.7006 | 2.4200 | 1.4612 to 2.4200 | 0 | 1.461192 to 2.336973 | none |
| 12 | 45.25483 | 143.6751 | 1.4039 | 574.7006 | 2.3370 | 1.4039 to 2.3370 | 0 | 1.403934 to 2.208806 | none |
| 13 | 40.31747 | 128 | 1.3109 | 512 | 2.2088 | 1.3109 to 2.2088 | 0 | 1.310874 to 2.065049 | none |
| 14 | 40.31747 | 128 | 1.2054 | 512 | 2.0650 | 1.2054 to 2.0650 | 0 | 1.205407 to 1.904705 | none |
| 15 | 35.91879 | 114.035 | 1.0890 | 456.1401 | 1.9047 | 1.0890 to 1.9047 | 0 | 1.439663 to 1.904705 | none |
| 16 | 45.25483 | 143.6751 | 1.4397 | 574.7006 | 2.3661 | 1.4397 to 2.3661 | 0 | 1.439663 to 2.237283 | none |
| 17 | 40.31747 | 128 | 1.3511 | 512 | 2.2373 | 1.3511 to 2.2373 | 0 | 1.351082 to 2.093415 | none |
| 18 | 40.31747 | 128 | 1.2504 | 512 | 2.0934 | 1.2504 to 2.0934 | 0 | 1.250396 to 1.932322 | none |
| 19 | 35.91879 | 114.035 | 1.1400 | 456.1401 | 1.9323 | 1.1400 to 1.9323 | 0 | 1.140037 to 1.801508 | none |
| 20 | 32 | 114.035 | 1.0570 | 406.3747 | 1.8015 | 1.0570 to 1.8015 | 0 | 1.056956 to 1.604618 | none |
| 21 | 28.50876 | 101.5937 | 0.9241 | 362.0387 | 1.6046 | 0.9241 to 1.6046 | 0 | 0.924098 to 1.394990 | none |
| 22 | 25.39842 | 80.63495 | 0.7785 | 287.3503 | 1.3950 | 0.7785 to 1.3950 | 0 | 0.778495 to 1.163969 | none |
| 23 | 17.95939 | 64 | 0.6193 | 228.0701 | 1.1640 | 0.6193 to 1.1640 | 0 | 1.111532 to 1.163969 | none |
| 24 | 32 | 114.035 | 1.1115 | 406.3747 | 1.8309 | 1.1115 to 1.8309 | 0 | 1.111532 to 1.633524 | none |
| 25 | 28.50876 | 101.5937 | 0.9840 | 362.0387 | 1.6335 | 0.9840 to 1.6335 | 0 | 0.984016 to 1.421944 | none |
| 26 | 25.39842 | 90.50967 | 0.8430 | 287.3503 | 1.4219 | 0.8430 to 1.4219 | 0 | 0.842959 to 1.189029 | none |
| 27 | 20.15874 | 71.83757 | 0.6868 | 256 | 1.1890 | 0.6868 to 1.1890 | 0 | 0.686807 to 1.008424 | none |
| 28 | 16 | 57.01752 | 0.5753 | 203.1873 | 1.0084 | 0.5753 to 1.0084 | 0 | 0.575334 to 0.738774 | none |
| 29 | 11.31371 | 40.31747 | 0.3941 | 143.6751 | 0.7388 | 0.3941 to 0.7388 | 0 | 0.394139 to 0.429450 | none |
| 30 | 8 | 20.15874 | 0.2027 | 71.83757 | 0.4294 | 0.2027 to 0.4294 | 1 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, typical resistors, 25 °C, 3.63 V

Record [`20261227-062728-a2846fb`](records/20261227-062728-a2846fb.md), 1472 points, 1428 s on the fleet.

- Top frequency on a lock range: **3.2202 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.7598 GHz**, at load code 28.
- Gaps: 2.
  - From 0.3168 GHz (code 30) up to 0.5446 GHz (code 29): 227.7755 MHz that no code reaches on a lock range.
  - From 0.6045 GHz (code 29) up to 0.7598 GHz (code 28): 155.3059 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1014 points pass the provisional crossing and amplitude rule. The top is 3.2202 GHz at code 0 and 912 µA (the top-frequency bench: 3.2173 GHz at 813 µA). The minima lie between 128 µA (codes 14 and 18) and 144 µA (codes 0 to 13, 16 and 17), the maxima lie between 287 µA (codes 23 and 27) and 912 µA (code 0). Codes 15 and 19 to 30 have no minimum inside the grid. Codes 28 to 30 have no maximum inside the grid. The spans break twice, so the lowest frequency reached without a gap from the top is 0.7598 GHz, at code 28 and 28.5 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 193 points outside the ratings are codes 15 and 19 to 30, from 10.1 to 2048 µA, where the take-off pair's drains, the `clk` outputs, reach 3.6377 V, 7.72 mV above the 3.63 V supply, and their |Vds| reaches 3.6323 V; the worst excursions: xr3_vsub 3.6377 V, xr4_vsub 3.6377 V; counting them, the lowest frequency reached without a gap from the top is 0.2266 GHz, at code 30 and 22.6 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 64 | 143.6751 | 1.9267 | 912.2803 | 3.2202 | 1.9267 to 3.2202 | 0 | 1.926680 to 3.159214 | none |
| 1 | 57.01752 | 143.6751 | 1.8842 | 812.7493 | 3.1592 | 1.8842 to 3.1592 | 0 | 1.884195 to 3.093477 | none |
| 2 | 57.01752 | 143.6751 | 1.8374 | 812.7493 | 3.0935 | 1.8374 to 3.0935 | 0 | 1.837441 to 3.019355 | none |
| 3 | 57.01752 | 143.6751 | 1.7857 | 812.7493 | 3.0194 | 1.7857 to 3.0194 | 0 | 1.785716 to 2.958927 | none |
| 4 | 57.01752 | 143.6751 | 1.7462 | 812.7493 | 2.9589 | 1.7462 to 2.9589 | 0 | 1.746172 to 2.869676 | none |
| 5 | 50.79683 | 143.6751 | 1.6839 | 724.0773 | 2.8697 | 1.6839 to 2.8697 | 0 | 1.683905 to 2.772636 | none |
| 6 | 50.79683 | 143.6751 | 1.6140 | 724.0773 | 2.7726 | 1.6140 to 2.7726 | 0 | 1.613950 to 2.662692 | none |
| 7 | 50.79683 | 143.6751 | 1.5349 | 724.0773 | 2.6627 | 1.5349 to 2.6627 | 0 | 1.768680 to 2.662692 | none |
| 8 | 57.01752 | 143.6751 | 1.7687 | 812.7493 | 2.9822 | 1.7687 to 2.9822 | 0 | 1.768680 to 2.893972 | none |
| 9 | 50.79683 | 143.6751 | 1.7091 | 724.0773 | 2.8940 | 1.7091 to 2.8940 | 0 | 1.709141 to 2.799561 | none |
| 10 | 50.79683 | 143.6751 | 1.6424 | 724.0773 | 2.7996 | 1.6424 to 2.7996 | 0 | 1.642407 to 2.691489 | none |
| 11 | 50.79683 | 143.6751 | 1.5672 | 724.0773 | 2.6915 | 1.5672 to 2.6915 | 0 | 1.567208 to 2.603734 | none |
| 12 | 45.25483 | 143.6751 | 1.5090 | 645.0796 | 2.6037 | 1.5090 to 2.6037 | 0 | 1.508971 to 2.474673 | none |
| 13 | 45.25483 | 143.6751 | 1.4165 | 645.0796 | 2.4747 | 1.4165 to 2.4747 | 0 | 1.416458 to 2.330366 | none |
| 14 | 40.31747 | 128 | 1.3107 | 574.7006 | 2.3304 | 1.3107 to 2.3304 | 0 | 1.310703 to 2.165269 | none |
| 15 | 35.91879 | -- | -- | 512 | 2.1653 | 1.2038 to 2.1653 | 4 | 1.545177 to 2.165269 | none |
| 16 | 45.25483 | 143.6751 | 1.5452 | 645.0796 | 2.6351 | 1.5452 to 2.6351 | 0 | 1.545177 to 2.507596 | none |
| 17 | 45.25483 | 143.6751 | 1.4575 | 645.0796 | 2.5076 | 1.4575 to 2.5076 | 0 | 1.457547 to 2.362924 | none |
| 18 | 40.31747 | 128 | 1.3575 | 574.7006 | 2.3629 | 1.3575 to 2.3629 | 0 | 1.357508 to 2.196609 | none |
| 19 | 35.91879 | -- | -- | 512 | 2.1966 | 1.2439 to 2.1966 | 1 | 1.243898 to 2.049694 | none |
| 20 | 35.91879 | -- | -- | 512 | 2.0497 | 1.1780 to 2.0497 | 5 | 1.178024 to 1.196464, 1.382939 to 1.844028 | none |
| 21 | 32 | -- | -- | 406.3747 | 1.8440 | 1.0765 to 1.1965, 1.3829 to 1.8440 | 10 | 1.401652 to 1.609521 | 1.042732 to 1.076538, 1.196464 to 1.382939 |
| 22 | 25.39842 | -- | -- | 362.0387 | 1.6095 | 0.9391 to 1.0427, 1.4017 to 1.6095 | 13 | none | 0.863295 to 0.939126, 1.042732 to 1.272174, 1.352069 to 1.401652 |
| 23 | 20.15874 | -- | -- | 287.3503 | 1.3521 | 0.7891 to 0.8633, 1.2722 to 1.3521 | 16 | 1.272174 to 1.352069 | 0.863295 to 1.224383 |
| 24 | 35.91879 | -- | -- | 512 | 2.0848 | 1.2244 to 2.0848 | 4 | 1.224383 to 1.263055, 1.343809 to 1.874232 | none |
| 25 | 32 | -- | -- | 406.3747 | 1.8742 | 1.1261 to 1.2631, 1.3438 to 1.8742 | 8 | 1.352242 to 1.643143 | 1.115676 to 1.126069, 1.263055 to 1.343809 |
| 26 | 28.50876 | -- | -- | 362.0387 | 1.6431 | 1.0155 to 1.1157, 1.3522 to 1.6431 | 12 | 1.352242 to 1.386323 | 0.956855 to 1.015457, 1.115676 to 1.302382 |
| 27 | 22.62742 | -- | -- | 287.3503 | 1.3863 | 0.8605 to 0.9569, 1.3024 to 1.3863 | 15 | none | 0.817353 to 0.860515, 0.956855 to 1.094708, 1.120004 to 1.302382 |
| 28 | 17.95939 | -- | -- | -- | -- | 0.7598 to 0.8174, 1.0947 to 1.1200 | 24 | none | 0.604454 to 0.759760, 0.817353 to 1.094708 |
| 29 | 12.69921 | -- | -- | -- | -- | 0.5446 to 0.6045 | 37 | none | 0.316795 to 0.544570 |
| 30 | 8 | -- | -- | -- | -- | 0.3066 to 0.3168 | 44 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, high resistors, −40 °C, 2.97 V

Record [`20261227-065023-a2846fb`](records/20261227-065023-a2846fb.md), 1472 points, 1451 s on the fleet.

- Top frequency on a lock range: **2.7136 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2063 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1120 points pass the provisional crossing and amplitude rule. The top is 2.7136 GHz at code 0 and 645 µA (the top-frequency bench: 2.7136 GHz at 645 µA). The minima lie between 20.2 µA (code 30) and 128 µA (codes 0 to 6 and 8 to 10), the maxima lie between 64 µA (code 30) and 645 µA (code 0). There is no gap: the codes' spans meet down to 0.2063 GHz, at code 30 and 22.6 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 9 points outside the ratings are code 30, from 575 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.772 mV; the take-off tail devices' junctions are forward-biased by up to 0.00395 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 35.91879 | 128 | 1.5218 | 645.0796 | 2.7136 | 1.5218 to 2.7136 | 0 | 1.521819 to 2.664938 | none |
| 1 | 35.91879 | 128 | 1.4892 | 574.7006 | 2.6649 | 1.4892 to 2.6649 | 0 | 1.489249 to 2.611769 | none |
| 2 | 35.91879 | 128 | 1.4530 | 574.7006 | 2.6118 | 1.4530 to 2.6118 | 0 | 1.453029 to 2.551135 | none |
| 3 | 35.91879 | 128 | 1.4126 | 574.7006 | 2.5511 | 1.4126 to 2.5511 | 0 | 1.412576 to 2.505487 | none |
| 4 | 35.91879 | 128 | 1.3839 | 574.7006 | 2.5055 | 1.3839 to 2.5055 | 0 | 1.383897 to 2.429719 | none |
| 5 | 32 | 128 | 1.3350 | 574.7006 | 2.4297 | 1.3350 to 2.4297 | 0 | 1.334998 to 2.347132 | none |
| 6 | 32 | 128 | 1.2802 | 512 | 2.3471 | 1.2802 to 2.3471 | 0 | 1.280160 to 2.251416 | none |
| 7 | 32 | 114.035 | 1.2183 | 512 | 2.2514 | 1.2183 to 2.2514 | 0 | 1.407767 to 2.251416 | none |
| 8 | 35.91879 | 128 | 1.4078 | 574.7006 | 2.5342 | 1.4078 to 2.5342 | 0 | 1.407767 to 2.461641 | none |
| 9 | 32 | 128 | 1.3617 | 574.7006 | 2.4616 | 1.3617 to 2.4616 | 0 | 1.361738 to 2.381528 | none |
| 10 | 32 | 128 | 1.3101 | 512 | 2.3815 | 1.3101 to 2.3815 | 0 | 1.310123 to 2.289696 | none |
| 11 | 32 | 114.035 | 1.2523 | 512 | 2.2897 | 1.2523 to 2.2897 | 0 | 1.252332 to 2.218281 | none |
| 12 | 28.50876 | 114.035 | 1.2096 | 512 | 2.2183 | 1.2096 to 2.2183 | 0 | 1.209639 to 2.105753 | none |
| 13 | 28.50876 | 114.035 | 1.1364 | 456.1401 | 2.1058 | 1.1364 to 2.1058 | 0 | 1.136407 to 1.974619 | none |
| 14 | 25.39842 | 101.5937 | 1.0560 | 406.3747 | 1.9746 | 1.0560 to 1.9746 | 0 | 1.056048 to 1.822870 | none |
| 15 | 25.39842 | 101.5937 | 0.9596 | 362.0387 | 1.8229 | 0.9596 to 1.8229 | 0 | 1.245840 to 1.822870 | none |
| 16 | 32 | 114.035 | 1.2458 | 512 | 2.2604 | 1.2458 to 2.2604 | 0 | 1.245840 to 2.150334 | none |
| 17 | 28.50876 | 114.035 | 1.1773 | 456.1401 | 2.1503 | 1.1773 to 2.1503 | 0 | 1.177319 to 2.020155 | none |
| 18 | 28.50876 | 114.035 | 1.1009 | 456.1401 | 2.0202 | 1.1009 to 2.0202 | 0 | 1.100921 to 1.872904 | none |
| 19 | 25.39842 | 101.5937 | 1.0122 | 406.3747 | 1.8729 | 1.0122 to 1.8729 | 0 | 1.012196 to 1.755598 | none |
| 20 | 22.62742 | 101.5937 | 0.9496 | 362.0387 | 1.7556 | 0.9496 to 1.7556 | 0 | 0.949590 to 1.562249 | none |
| 21 | 22.62742 | 90.50967 | 0.8393 | 322.5398 | 1.5622 | 0.8393 to 1.5622 | 0 | 0.839262 to 1.347842 | none |
| 22 | 17.95939 | 80.63495 | 0.7165 | 256 | 1.3478 | 0.7165 to 1.3478 | 0 | 0.716512 to 1.108807 | none |
| 23 | 14.25438 | 64 | 0.5733 | 203.1873 | 1.1088 | 0.5733 to 1.1088 | 0 | 1.003969 to 1.108807 | none |
| 24 | 25.39842 | 101.5937 | 1.0040 | 362.0387 | 1.8095 | 1.0040 to 1.8095 | 0 | 1.003969 to 1.619111 | none |
| 25 | 22.62742 | 90.50967 | 0.9015 | 322.5398 | 1.6191 | 0.9015 to 1.6191 | 0 | 0.901499 to 1.400886 | none |
| 26 | 20.15874 | 80.63495 | 0.7838 | 287.3503 | 1.4009 | 0.7838 to 1.4009 | 0 | 0.783770 to 1.167432 | none |
| 27 | 16 | 71.83757 | 0.6522 | 228.0701 | 1.1674 | 0.6522 to 1.1674 | 0 | 0.652198 to 0.990378 | none |
| 28 | 14.25438 | 57.01752 | 0.5532 | 181.0193 | 0.9904 | 0.5532 to 0.9904 | 0 | 0.553241 to 0.716107 | none |
| 29 | 10.07937 | 40.31747 | 0.3886 | 128 | 0.7161 | 0.3886 to 0.7161 | 0 | 0.388637 to 0.406555 | none |
| 30 | 8 | 20.15874 | 0.2064 | 64 | 0.4066 | 0.2063 to 0.4066 | 9 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, typical resistors, 125 °C, 2.97 V

Record [`20261227-071152-a2846fb`](records/20261227-071152-a2846fb.md), 1472 points, 1441 s on the fleet.

- Top frequency on a lock range: **2.4048 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1507 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1007 points pass the provisional crossing and amplitude rule. The top is 2.4048 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.4048 GHz at 2048 µA). The minima lie between 14.3 µA (code 30) and 161 µA (code 0), the maxima lie between 45.3 µA (code 30) and 1625 µA (code 5). Codes 1, 2, 4 and 8 have no maximum inside the grid. There is no gap: the codes' spans meet down to 0.1507 GHz, at code 30 and 14.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 6.72 % under it. No oscillating point is outside the ratings.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 71.83757 | 161.2699 | 1.6696 | 80.63495 | 1.7575 | 1.6696 to 2.4048 | 0 | 1.669646 to 2.338009 | none |
| 1 | 71.83757 | 143.6751 | 1.6178 | -- | -- | 1.6178 to 2.3380 | 0 | 1.617823 to 2.267126 | none |
| 2 | 71.83757 | 143.6751 | 1.5616 | -- | -- | 1.5616 to 2.2671 | 0 | 1.561625 to 2.191510 | none |
| 3 | 64 | 143.6751 | 1.5014 | 71.83757 | 1.5996 | 1.5014 to 2.1915 | 0 | 1.501411 to 2.133016 | none |
| 4 | 64 | 143.6751 | 1.4578 | -- | -- | 1.4578 to 2.1330 | 0 | 1.457780 to 2.047256 | none |
| 5 | 64 | 143.6751 | 1.3906 | 1625.499 | 2.0473 | 1.3906 to 2.0473 | 0 | 1.390631 to 1.955367 | none |
| 6 | 57.01752 | 128 | 1.3163 | 1290.159 | 1.9554 | 1.3163 to 1.9554 | 0 | 1.316350 to 1.861763 | none |
| 7 | 57.01752 | 128 | 1.2365 | 456.1401 | 1.8618 | 1.2365 to 1.8618 | 0 | 1.467956 to 1.861763 | none |
| 8 | 64 | 143.6751 | 1.4680 | -- | -- | 1.4680 to 2.1336 | 0 | 1.467956 to 2.046648 | none |
| 9 | 64 | 128 | 1.4024 | 1290.159 | 2.0466 | 1.4024 to 2.0466 | 0 | 1.402378 to 1.957054 | none |
| 10 | 57.01752 | 128 | 1.3291 | 512 | 1.9571 | 1.3291 to 1.9571 | 0 | 1.329122 to 1.862480 | none |
| 11 | 50.79683 | 128 | 1.2512 | 456.1401 | 1.8625 | 1.2512 to 1.8625 | 0 | 1.251213 to 1.787783 | none |
| 12 | 50.79683 | 114.035 | 1.1960 | 456.1401 | 1.7878 | 1.1960 to 1.7878 | 0 | 1.195968 to 1.679458 | none |
| 13 | 45.25483 | 114.035 | 1.1057 | 406.3747 | 1.6795 | 1.1057 to 1.6795 | 0 | 1.105714 to 1.562411 | none |
| 14 | 40.31747 | 101.5937 | 1.0106 | 362.0387 | 1.5624 | 1.0106 to 1.5624 | 0 | 1.010625 to 1.436324 | none |
| 15 | 35.91879 | 90.50967 | 0.9087 | 322.5398 | 1.4363 | 0.9087 to 1.4363 | 0 | 1.213841 to 1.436324 | none |
| 16 | 50.79683 | 114.035 | 1.2138 | 406.3747 | 1.7884 | 1.2138 to 1.7884 | 0 | 1.213841 to 1.676675 | none |
| 17 | 45.25483 | 114.035 | 1.1258 | 406.3747 | 1.6767 | 1.1258 to 1.6767 | 0 | 1.125793 to 1.557238 | none |
| 18 | 40.31747 | 101.5937 | 1.0326 | 362.0387 | 1.5572 | 1.0326 to 1.5572 | 0 | 1.032600 to 1.428720 | none |
| 19 | 35.91879 | 90.50967 | 0.9327 | 322.5398 | 1.4287 | 0.9327 to 1.4287 | 0 | 0.932703 to 1.329473 | none |
| 20 | 35.91879 | 90.50967 | 0.8586 | 287.3503 | 1.3295 | 0.8586 to 1.3295 | 0 | 0.858598 to 1.184888 | none |
| 21 | 28.50876 | 80.63495 | 0.7459 | 256 | 1.1849 | 0.7459 to 1.1849 | 0 | 0.745918 to 1.034258 | none |
| 22 | 22.62742 | 64 | 0.6236 | 203.1873 | 1.0343 | 0.6236 to 1.0343 | 0 | 0.623581 to 0.871340 | none |
| 23 | 17.95939 | 50.79683 | 0.4957 | 161.2699 | 0.8713 | 0.4957 to 0.8713 | 0 | none | 0.871340 to 0.885883 |
| 24 | 35.91879 | 90.50967 | 0.8859 | 287.3503 | 1.3209 | 0.8859 to 1.3209 | 0 | 0.885883 to 1.175997 | none |
| 25 | 28.50876 | 80.63495 | 0.7743 | 228.0701 | 1.1760 | 0.7743 to 1.1760 | 0 | 0.774255 to 1.022808 | none |
| 26 | 25.39842 | 64 | 0.6537 | 203.1873 | 1.0228 | 0.6537 to 1.0228 | 0 | 0.653651 to 0.859018 | none |
| 27 | 17.95939 | 50.79683 | 0.5259 | 161.2699 | 0.8590 | 0.5259 to 0.8590 | 0 | 0.525944 to 0.729634 | none |
| 28 | 16 | 45.25483 | 0.4362 | 128 | 0.7296 | 0.4362 to 0.7296 | 0 | 0.436223 to 0.538817 | none |
| 29 | 10.07937 | 28.50876 | 0.2949 | 90.50967 | 0.5388 | 0.2949 to 0.5388 | 0 | 0.294890 to 0.315799 | none |
| 30 | 8 | 14.25438 | 0.1507 | 45.25483 | 0.3158 | 0.1507 to 0.3158 | 0 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, typical resistors, 125 °C, 3.63 V

Record [`20261227-071244-a2846fb`](records/20261227-071244-a2846fb.md), 1472 points, 1508 s on the fleet.

- Top frequency on a lock range: **2.9458 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.9756 GHz**, at load code 21.
- Gaps: 5.
  - From 0.2511 GHz (code 30) up to 0.4442 GHz (code 29): 193.0509 MHz that no code reaches on a lock range.
  - From 0.4914 GHz (code 29) up to 0.6221 GHz (code 28): 130.6626 MHz that no code reaches on a lock range.
  - From 0.6846 GHz (code 28) up to 0.7082 GHz (code 23): 23.5710 MHz that no code reaches on a lock range.
  - From 0.8038 GHz (code 27) up to 0.8609 GHz (code 22): 57.0610 MHz that no code reaches on a lock range.
  - From 0.9585 GHz (code 26) up to 0.9756 GHz (code 21): 17.0346 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 963 points pass the provisional crossing and amplitude rule. The top is 2.9458 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.9458 GHz at 2048 µA). The minima lie between 128 µA (codes 12 to 14 and 16 to 18) and 161 µA (codes 0 to 3), the maxima lie between 20.2 µA (code 28) and 813 µA (codes 4, 5 and 8). Codes 15 and 19 to 30 have no minimum inside the grid. Codes 1 to 3, 29 and 30 have no maximum inside the grid. The spans break 5 times, so the lowest frequency reached without a gap from the top is 0.9756 GHz, at code 21 and 71.8 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 216 points outside the ratings are codes 15 and 19 to 30, from 10.1 to 2048 µA, where the take-off pair's drains, the `clk` outputs, reach 3.6368 V, 6.77 mV above the 3.63 V supply; the worst excursions: xr3_vsub 3.6368 V, xr4_vsub 3.6368 V; counting them, the lowest frequency reached without a gap from the top is 0.1934 GHz, at code 30 and 18 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 80.63495 | 161.2699 | 1.9163 | 90.50967 | 1.9895 | 1.9163 to 2.9458 | 0 | 1.916286 to 2.881162 | none |
| 1 | 80.63495 | 161.2699 | 1.8687 | -- | -- | 1.8687 to 2.8812 | 0 | 1.868680 to 2.811510 | none |
| 2 | 80.63495 | 161.2699 | 1.8173 | -- | -- | 1.8173 to 2.8115 | 0 | 1.817313 to 2.736514 | none |
| 3 | 80.63495 | 161.2699 | 1.7617 | -- | -- | 1.7617 to 2.7365 | 0 | 1.761748 to 2.675328 | none |
| 4 | 71.83757 | 143.6751 | 1.7186 | 812.7493 | 2.6628 | 1.7186 to 2.6753 | 0 | 1.718616 to 2.589809 | none |
| 5 | 71.83757 | 143.6751 | 1.6532 | 812.7493 | 2.5795 | 1.6532 to 2.5898 | 0 | 1.653164 to 2.497712 | none |
| 6 | 64 | 143.6751 | 1.5817 | 724.0773 | 2.4903 | 1.5817 to 2.4977 | 0 | 1.581735 to 2.397860 | none |
| 7 | 64 | 143.6751 | 1.5036 | 724.0773 | 2.3940 | 1.5036 to 2.3979 | 0 | 1.723743 to 2.397860 | none |
| 8 | 71.83757 | 143.6751 | 1.7237 | 812.7493 | 2.6619 | 1.7237 to 2.6723 | 0 | 1.723743 to 2.585789 | none |
| 9 | 71.83757 | 143.6751 | 1.6592 | 724.0773 | 2.5780 | 1.6592 to 2.5858 | 0 | 1.659225 to 2.492073 | none |
| 10 | 64 | 143.6751 | 1.5889 | 724.0773 | 2.4883 | 1.5889 to 2.4921 | 0 | 1.588913 to 2.390129 | none |
| 11 | 64 | 143.6751 | 1.5122 | 645.0796 | 2.3901 | 1.5122 to 2.3901 | 0 | 1.512169 to 2.309705 | none |
| 12 | 57.01752 | 128 | 1.4530 | 645.0796 | 2.3097 | 1.4530 to 2.3097 | 0 | 1.453046 to 2.194961 | none |
| 13 | 57.01752 | 128 | 1.3610 | 574.7006 | 2.1950 | 1.3610 to 2.1950 | 0 | 1.361009 to 2.067749 | none |
| 14 | 50.79683 | 128 | 1.2606 | 574.7006 | 2.0677 | 1.2606 to 2.0677 | 0 | 1.260567 to 1.266469, 1.272223 to 1.927905 | none |
| 15 | 45.25483 | -- | -- | 512 | 1.9279 | 1.1486 to 1.2665, 1.2722 to 1.9279 | 3 | 1.464679 to 1.927905 | 1.266469 to 1.272223 |
| 16 | 57.01752 | 128 | 1.4647 | 645.0796 | 2.3059 | 1.4647 to 2.3059 | 0 | 1.464679 to 2.188618 | none |
| 17 | 57.01752 | 128 | 1.3745 | 574.7006 | 2.1886 | 1.3745 to 2.1886 | 0 | 1.374496 to 2.057627 | none |
| 18 | 50.79683 | 128 | 1.2762 | 512 | 2.0576 | 1.2762 to 2.0576 | 0 | 1.276241 to 1.289158, 1.291695 to 1.912182 | none |
| 19 | 45.25483 | -- | -- | 456.1401 | 1.9122 | 1.1660 to 1.2892, 1.2917 to 1.9122 | 3 | 1.166003 to 1.192525, 1.306274 to 1.785990 | 1.289158 to 1.291695 |
| 20 | 40.31747 | -- | -- | 456.1401 | 1.7860 | 1.0908 to 1.1925, 1.3063 to 1.7860 | 6 | 1.311267 to 1.613577 | 1.081619 to 1.090789, 1.192525 to 1.306274 |
| 21 | 35.91879 | -- | -- | 362.0387 | 1.6136 | 0.9756 to 1.0816, 1.3113 to 1.6136 | 9 | 1.329615 to 1.424232 | 0.931480 to 0.975572, 1.081619 to 1.311267 |
| 22 | 28.50876 | -- | -- | 322.5398 | 1.4242 | 0.8609 to 0.9315, 1.3296 to 1.4242 | 13 | none | 0.773059 to 0.860891, 0.931480 to 1.158068, 1.191232 to 1.329615 |
| 23 | 22.62742 | -- | -- | 25.39842 | 0.7731 | 0.7082 to 0.7731, 1.1581 to 1.1912 | 19 | 1.158068 to 1.191232 | 0.773059 to 1.112089, 1.221498 to 1.328896 |
| 24 | 40.31747 | -- | -- | 406.3747 | 1.7680 | 1.1121 to 1.2215, 1.3289 to 1.7680 | 6 | 1.330962 to 1.589407 | 1.107380 to 1.112089, 1.221498 to 1.328896 |
| 25 | 35.91879 | -- | -- | 362.0387 | 1.5894 | 0.9991 to 1.1074, 1.3310 to 1.5894 | 9 | 1.330962 to 1.392232 | 0.958538 to 0.999130, 1.107380 to 1.329445 |
| 26 | 28.50876 | -- | -- | 322.5398 | 1.3922 | 0.8872 to 0.9585, 1.3294 to 1.3922 | 14 | none | 0.803830 to 0.887164, 0.958538 to 1.122475, 1.150895 to 1.329445 |
| 27 | 22.62742 | -- | -- | 25.39842 | 0.8038 | 0.7372 to 0.8038, 1.1225 to 1.1509 | 20 | none | 0.684640 to 0.737212, 0.803830 to 1.122475 |
| 28 | 17.95939 | -- | -- | 20.15874 | 0.6846 | 0.6221 to 0.6846 | 33 | none | 0.491400 to 0.622062 |
| 29 | 12.69921 | -- | -- | -- | -- | 0.4442 to 0.4914 | 37 | none | 0.251103 to 0.444154 |
| 30 | 8 | -- | -- | -- | -- | 0.2424 to 0.2511 | 44 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, high resistors, −40 °C, 3.30 V

Record [`20261227-071316-a2846fb`](records/20261227-071316-a2846fb.md), 1472 points, 1517 s on the fleet.

- Top frequency on a lock range: **2.9875 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2332 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1113 points pass the provisional crossing and amplitude rule. The top is 2.9875 GHz at code 0 and 724 µA (the top-frequency bench: 2.9812 GHz at 645 µA). The minima lie between 25.4 µA (code 30) and 128 µA (codes 3 to 11 and 16), the maxima lie between 80.6 µA (code 30) and 724 µA (codes 0 and 1). There is no gap: the codes' spans meet down to 0.2332 GHz, at code 30 and 25.4 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 5 points outside the ratings are code 30, from 912 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.592 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 35.91879 | 114.035 | 1.5951 | 724.0773 | 2.9875 | 1.5951 to 2.9875 | 0 | 1.595062 to 2.940687 | none |
| 1 | 35.91879 | 114.035 | 1.5650 | 724.0773 | 2.9407 | 1.5650 to 2.9407 | 0 | 1.564994 to 2.889908 | none |
| 2 | 35.91879 | 114.035 | 1.5314 | 645.0796 | 2.8899 | 1.5314 to 2.8899 | 0 | 1.531438 to 2.833073 | none |
| 3 | 35.91879 | 128 | 1.4933 | 645.0796 | 2.8331 | 1.4933 to 2.8331 | 0 | 1.493343 to 2.788406 | none |
| 4 | 35.91879 | 128 | 1.4653 | 645.0796 | 2.7884 | 1.4653 to 2.7884 | 0 | 1.465327 to 2.715237 | none |
| 5 | 32 | 128 | 1.4184 | 645.0796 | 2.7152 | 1.4184 to 2.7152 | 0 | 1.418442 to 2.631435 | none |
| 6 | 32 | 128 | 1.3651 | 574.7006 | 2.6314 | 1.3651 to 2.6314 | 0 | 1.365126 to 2.538860 | none |
| 7 | 32 | 128 | 1.3044 | 574.7006 | 2.5389 | 1.3044 to 2.5389 | 0 | 1.489238 to 2.538860 | none |
| 8 | 35.91879 | 128 | 1.4892 | 645.0796 | 2.8171 | 1.4892 to 2.8171 | 0 | 1.489238 to 2.747721 | none |
| 9 | 35.91879 | 128 | 1.4454 | 645.0796 | 2.7477 | 1.4454 to 2.7477 | 0 | 1.445408 to 2.667105 | none |
| 10 | 32 | 128 | 1.3957 | 645.0796 | 2.6671 | 1.3957 to 2.6671 | 0 | 1.395689 to 2.578592 | none |
| 11 | 32 | 128 | 1.3391 | 574.7006 | 2.5786 | 1.3391 to 2.5786 | 0 | 1.339130 to 2.506710 | none |
| 12 | 32 | 114.035 | 1.2975 | 574.7006 | 2.5067 | 1.2974 to 2.5067 | 0 | 1.297413 to 2.388826 | none |
| 13 | 28.50876 | 114.035 | 1.2252 | 512 | 2.3888 | 1.2252 to 2.3888 | 0 | 1.225228 to 2.257452 | none |
| 14 | 28.50876 | 114.035 | 1.1420 | 512 | 2.2575 | 1.1420 to 2.2575 | 0 | 1.141980 to 2.103737 | none |
| 15 | 25.39842 | 101.5937 | 1.0473 | 456.1401 | 2.1037 | 1.0473 to 2.1037 | 0 | 1.334105 to 2.103737 | none |
| 16 | 32 | 128 | 1.3341 | 574.7006 | 2.5511 | 1.3341 to 2.5511 | 0 | 1.334105 to 2.437956 | none |
| 17 | 28.50876 | 114.035 | 1.2676 | 574.7006 | 2.4380 | 1.2676 to 2.4380 | 0 | 1.267572 to 2.311208 | none |
| 18 | 28.50876 | 114.035 | 1.1905 | 512 | 2.3112 | 1.1905 to 2.3112 | 0 | 1.190538 to 2.159587 | none |
| 19 | 25.39842 | 114.035 | 1.1033 | 456.1401 | 2.1596 | 1.1033 to 2.1596 | 0 | 1.103293 to 2.032757 | none |
| 20 | 25.39842 | 101.5937 | 1.0357 | 456.1401 | 2.0328 | 1.0357 to 2.0328 | 0 | 1.035706 to 1.827890 | none |
| 21 | 22.62742 | 90.50967 | 0.9230 | 406.3747 | 1.8279 | 0.9230 to 1.8279 | 0 | 0.923009 to 1.593740 | none |
| 22 | 20.15874 | 80.63495 | 0.7903 | 322.5398 | 1.5937 | 0.7903 to 1.5937 | 0 | 0.790344 to 1.321491 | none |
| 23 | 16 | 71.83757 | 0.6400 | 256 | 1.3215 | 0.6400 to 1.3215 | 0 | 1.095766 to 1.321491 | none |
| 24 | 25.39842 | 101.5937 | 1.0958 | 456.1401 | 2.0974 | 1.0958 to 2.0974 | 0 | 1.095766 to 1.896872 | none |
| 25 | 22.62742 | 101.5937 | 0.9903 | 406.3747 | 1.8969 | 0.9903 to 1.8969 | 0 | 0.990327 to 1.658368 | none |
| 26 | 20.15874 | 90.50967 | 0.8681 | 322.5398 | 1.6584 | 0.8681 to 1.6584 | 0 | 0.868124 to 1.391361 | none |
| 27 | 17.95939 | 71.83757 | 0.7266 | 287.3503 | 1.3914 | 0.7266 to 1.3914 | 0 | 0.726597 to 1.178284 | none |
| 28 | 14.25438 | 64 | 0.6178 | 228.0701 | 1.1783 | 0.6178 to 1.1783 | 0 | 0.617825 to 0.856798 | none |
| 29 | 10.07937 | 45.25483 | 0.4371 | 161.2699 | 0.8568 | 0.4371 to 0.8568 | 0 | 0.437121 to 0.491275 | none |
| 30 | 8 | 25.39842 | 0.2332 | 80.63495 | 0.4913 | 0.2332 to 0.4913 | 5 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, high resistors, 25 °C, 3.30 V

Record [`20261227-073228-a2846fb`](records/20261227-073228-a2846fb.md), 1472 points, 1357 s on the fleet.

- Top frequency on a lock range: **2.8192 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2012 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1063 points pass the provisional crossing and amplitude rule. The top is 2.8192 GHz at code 0 and 724 µA (the top-frequency bench: 2.8168 GHz at 813 µA). The minima lie between 20.2 µA (code 30) and 128 µA (codes 0 to 12 and 16), the maxima lie between 71.8 µA (code 30) and 724 µA (codes 0 and 1). There is no gap: the codes' spans meet down to 0.2012 GHz, at code 30 and 20.2 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. No oscillating point is outside the ratings.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 50.79683 | 128 | 1.6448 | 724.0773 | 2.8192 | 1.6448 to 2.8192 | 0 | 1.644791 to 2.766829 | none |
| 1 | 50.79683 | 128 | 1.6092 | 724.0773 | 2.7668 | 1.6092 to 2.7668 | 0 | 1.609163 to 2.708512 | none |
| 2 | 45.25483 | 128 | 1.5698 | 645.0796 | 2.7085 | 1.5698 to 2.7085 | 0 | 1.569807 to 2.645400 | none |
| 3 | 45.25483 | 128 | 1.5261 | 645.0796 | 2.6454 | 1.5261 to 2.6454 | 0 | 1.526122 to 2.595779 | none |
| 4 | 45.25483 | 128 | 1.4938 | 645.0796 | 2.5958 | 1.4938 to 2.5958 | 0 | 1.493768 to 2.517839 | none |
| 5 | 45.25483 | 128 | 1.4411 | 645.0796 | 2.5178 | 1.4411 to 2.5178 | 0 | 1.441115 to 2.431737 | none |
| 6 | 40.31747 | 128 | 1.3819 | 574.7006 | 2.4317 | 1.3819 to 2.4317 | 0 | 1.381935 to 2.336021 | none |
| 7 | 40.31747 | 128 | 1.3153 | 574.7006 | 2.3360 | 1.3153 to 2.3360 | 0 | 1.512575 to 2.336021 | none |
| 8 | 45.25483 | 128 | 1.5126 | 645.0796 | 2.6157 | 1.5126 to 2.6157 | 0 | 1.512575 to 2.539666 | none |
| 9 | 45.25483 | 128 | 1.4622 | 645.0796 | 2.5397 | 1.4622 to 2.5397 | 0 | 1.462191 to 2.454972 | none |
| 10 | 40.31747 | 128 | 1.4057 | 574.7006 | 2.4550 | 1.4057 to 2.4550 | 0 | 1.405691 to 2.361281 | none |
| 11 | 40.31747 | 128 | 1.3422 | 574.7006 | 2.3613 | 1.3422 to 2.3613 | 0 | 1.342212 to 2.285575 | none |
| 12 | 40.31747 | 128 | 1.2951 | 574.7006 | 2.2856 | 1.2951 to 2.2856 | 0 | 1.295098 to 2.171685 | none |
| 13 | 35.91879 | 114.035 | 1.2167 | 512 | 2.1717 | 1.2167 to 2.1717 | 0 | 1.216725 to 2.041337 | none |
| 14 | 32 | 114.035 | 1.1274 | 456.1401 | 2.0413 | 1.1274 to 2.0413 | 0 | 1.127409 to 1.892579 | none |
| 15 | 32 | 101.5937 | 1.0275 | 406.3747 | 1.8926 | 1.0275 to 1.8926 | 0 | 1.324861 to 1.892579 | none |
| 16 | 40.31747 | 128 | 1.3249 | 574.7006 | 2.3139 | 1.3249 to 2.3139 | 0 | 1.324861 to 2.200868 | none |
| 17 | 35.91879 | 114.035 | 1.2505 | 512 | 2.2009 | 1.2505 to 2.2009 | 0 | 1.250488 to 2.070123 | none |
| 18 | 35.91879 | 114.035 | 1.1656 | 456.1401 | 2.0701 | 1.1656 to 2.0701 | 0 | 1.165622 to 1.921614 | none |
| 19 | 32 | 101.5937 | 1.0714 | 456.1401 | 1.9216 | 1.0714 to 1.9216 | 0 | 1.071446 to 1.799696 | none |
| 20 | 28.50876 | 101.5937 | 0.9985 | 406.3747 | 1.7997 | 0.9985 to 1.7997 | 0 | 0.998489 to 1.609945 | none |
| 21 | 25.39842 | 90.50967 | 0.8807 | 362.0387 | 1.6099 | 0.8807 to 1.6099 | 0 | 0.880712 to 1.402468 | none |
| 22 | 22.62742 | 80.63495 | 0.7488 | 287.3503 | 1.4025 | 0.7488 to 1.4025 | 0 | 0.748770 to 1.170355 | none |
| 23 | 17.95939 | 64 | 0.6002 | 228.0701 | 1.1704 | 0.6002 to 1.1704 | 0 | 1.046017 to 1.170355 | none |
| 24 | 28.50876 | 101.5937 | 1.0460 | 406.3747 | 1.8311 | 1.0460 to 1.8311 | 0 | 1.046017 to 1.640193 | none |
| 25 | 25.39842 | 90.50967 | 0.9346 | 362.0387 | 1.6402 | 0.9346 to 1.6402 | 0 | 0.934613 to 1.431009 | none |
| 26 | 22.62742 | 80.63495 | 0.8073 | 287.3503 | 1.4310 | 0.8073 to 1.4310 | 0 | 0.807283 to 1.197110 | none |
| 27 | 17.95939 | 71.83757 | 0.6667 | 228.0701 | 1.1971 | 0.6667 to 1.1971 | 0 | 0.666718 to 1.012663 | none |
| 28 | 16 | 57.01752 | 0.5582 | 203.1873 | 1.0127 | 0.5582 to 1.0127 | 0 | 0.558157 to 0.740532 | none |
| 29 | 10.07937 | 40.31747 | 0.3877 | 143.6751 | 0.7405 | 0.3877 to 0.7405 | 0 | 0.387685 to 0.429787 | none |
| 30 | 8 | 20.15874 | 0.2012 | 71.83757 | 0.4298 | 0.2012 to 0.4298 | 0 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, high resistors, 25 °C, 3.63 V

Record [`20261227-073321-a2846fb`](records/20261227-073321-a2846fb.md), 1472 points, 1395 s on the fleet.

- Top frequency on a lock range: **3.0607 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.7256 GHz**, at load code 28.
- Gaps: 2.
  - From 0.3118 GHz (code 30) up to 0.5426 GHz (code 29): 230.7302 MHz that no code reaches on a lock range.
  - From 0.5863 GHz (code 29) up to 0.7256 GHz (code 28): 139.2437 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1053 points pass the provisional crossing and amplitude rule. The top is 3.0607 GHz at code 0 and 813 µA (the top-frequency bench: 3.0607 GHz at 813 µA). The minima lie between 102 µA (code 20) and 128 µA (codes 2 to 13 and 16), the maxima lie between 12.7 µA (code 29) and 813 µA (codes 0 to 2). Codes 21 to 23 and 25 to 30 have no minimum inside the grid. Code 30 has no maximum inside the grid. The spans break twice, so the lowest frequency reached without a gap from the top is 0.7256 GHz, at code 28 and 28.5 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 155 points outside the ratings are codes 21 to 23 and 25 to 30, from 10.1 to 2048 µA, where the take-off pair's drains, the `clk` outputs, reach 3.6375 V, 7.54 mV above the 3.63 V supply, and their |Vds| reaches 3.6326 V; the worst excursions: xr3_vsub 3.6375 V, xr4_vsub 3.6375 V; counting them, the lowest frequency reached without a gap from the top is 0.2247 GHz, at code 30 and 22.6 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 50.79683 | 114.035 | 1.7196 | 812.7493 | 3.0607 | 1.7196 to 3.0607 | 0 | 1.719563 to 3.010886 | none |
| 1 | 50.79683 | 114.035 | 1.6860 | 812.7493 | 3.0109 | 1.6860 to 3.0109 | 0 | 1.685963 to 2.955114 | none |
| 2 | 50.79683 | 128 | 1.6487 | 812.7493 | 2.9551 | 1.6487 to 2.9551 | 0 | 1.648673 to 2.895015 | none |
| 3 | 45.25483 | 128 | 1.6072 | 724.0773 | 2.8950 | 1.6072 to 2.8950 | 0 | 1.607209 to 2.846011 | none |
| 4 | 45.25483 | 128 | 1.5755 | 724.0773 | 2.8460 | 1.5755 to 2.8460 | 0 | 1.575462 to 2.770389 | none |
| 5 | 45.25483 | 128 | 1.5251 | 724.0773 | 2.7704 | 1.5251 to 2.7704 | 0 | 1.525103 to 2.684147 | none |
| 6 | 40.31747 | 128 | 1.4682 | 645.0796 | 2.6841 | 1.4682 to 2.6841 | 0 | 1.468172 to 2.590491 | none |
| 7 | 40.31747 | 128 | 1.4035 | 645.0796 | 2.5905 | 1.4035 to 2.5905 | 0 | 1.594237 to 2.590491 | none |
| 8 | 45.25483 | 128 | 1.5942 | 724.0773 | 2.8657 | 1.5942 to 2.8657 | 0 | 1.594237 to 2.792304 | none |
| 9 | 45.25483 | 128 | 1.5462 | 724.0773 | 2.7923 | 1.5462 to 2.7923 | 0 | 1.546163 to 2.708305 | none |
| 10 | 45.25483 | 128 | 1.4920 | 724.0773 | 2.7083 | 1.4920 to 2.7083 | 0 | 1.491970 to 2.616546 | none |
| 11 | 40.31747 | 128 | 1.4305 | 645.0796 | 2.6165 | 1.4305 to 2.6165 | 0 | 1.430531 to 2.539129 | none |
| 12 | 40.31747 | 128 | 1.3828 | 645.0796 | 2.5391 | 1.3828 to 2.5391 | 0 | 1.382802 to 2.422144 | none |
| 13 | 35.91879 | 128 | 1.3063 | 574.7006 | 2.4221 | 1.3063 to 2.4221 | 0 | 1.306329 to 2.290744 | none |
| 14 | 35.91879 | 114.035 | 1.2172 | 574.7006 | 2.2907 | 1.2172 to 2.2907 | 0 | 1.217178 to 2.141249 | none |
| 15 | 32 | 114.035 | 1.1154 | 512 | 2.1412 | 1.1154 to 2.1412 | 0 | 1.412899 to 2.141249 | none |
| 16 | 40.31747 | 128 | 1.4129 | 645.0796 | 2.5692 | 1.4129 to 2.5692 | 0 | 1.412899 to 2.453198 | none |
| 17 | 35.91879 | 114.035 | 1.3406 | 574.7006 | 2.4532 | 1.3406 to 2.4532 | 0 | 1.340626 to 2.324179 | none |
| 18 | 35.91879 | 114.035 | 1.2566 | 574.7006 | 2.3242 | 1.2566 to 2.3242 | 0 | 1.256612 to 2.174741 | none |
| 19 | 32 | 114.035 | 1.1604 | 512 | 2.1747 | 1.1604 to 2.1747 | 0 | 1.160401 to 2.042506 | none |
| 20 | 32 | 101.5937 | 1.0862 | 456.1401 | 2.0425 | 1.0862 to 2.0425 | 0 | 1.086197 to 1.135155, 1.144643 to 1.846262 | none |
| 21 | 28.50876 | -- | -- | 406.3747 | 1.8463 | 0.9907 to 1.1352, 1.1446 to 1.8463 | 6 | 0.990678 to 0.996399, 1.151801 to 1.616609 | 1.135155 to 1.144643 |
| 22 | 22.62742 | -- | -- | 362.0387 | 1.6166 | 0.8852 to 0.9964, 1.1518 to 1.6166 | 10 | 1.165621 to 1.359594 | 0.841336 to 0.885221, 0.996399 to 1.151801 |
| 23 | 17.95939 | -- | -- | 287.3503 | 1.3596 | 0.7521 to 0.8413, 1.1656 to 1.3596 | 14 | 1.165621 to 1.359594 | 0.841336 to 1.135997 |
| 24 | 32 | 114.035 | 1.1360 | 456.1401 | 2.0773 | 1.1360 to 2.0773 | 0 | 1.135997 to 1.880594 | none |
| 25 | 28.50876 | -- | -- | 406.3747 | 1.8806 | 1.0353 to 1.8806 | 4 | 1.035282 to 1.064728, 1.194111 to 1.651769 | none |
| 26 | 25.39842 | -- | -- | 362.0387 | 1.6518 | 0.9361 to 1.0647, 1.1941 to 1.6518 | 9 | 1.199179 to 1.394955 | 0.914830 to 0.936130, 1.064728 to 1.194111 |
| 27 | 20.15874 | -- | -- | 287.3503 | 1.3950 | 0.8152 to 0.9148, 1.1992 to 1.3950 | 13 | none | 0.795271 to 0.815171, 0.914830 to 1.103146, 1.173407 to 1.199179 |
| 28 | 16 | -- | -- | 17.95939 | 0.7953 | 0.7256 to 0.7953, 1.1031 to 1.1734 | 17 | none | 0.586346 to 0.725590, 0.795271 to 1.103146 |
| 29 | 11.31371 | -- | -- | 12.69921 | 0.5863 | 0.5426 to 0.5863 | 38 | none | 0.311822 to 0.542552 |
| 30 | 8 | -- | -- | -- | -- | 0.3016 to 0.3118 | 44 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, high resistors, 125 °C, 2.97 V

Record [`20261227-073344-a2846fb`](records/20261227-073344-a2846fb.md), 1472 points, 1353 s on the fleet.

- Top frequency on a lock range: **2.3448 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1503 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1036 points pass the provisional crossing and amplitude rule. The top is 2.3448 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.3448 GHz at 2048 µA). The minima lie between 14.3 µA (code 30) and 128 µA (codes 0 to 4 and 8), the maxima lie between 45.3 µA (code 30) and 1625 µA (codes 6 and 10). Codes 0, 1, 3, 4, 8 and 9 have no maximum inside the grid. There is no gap: the codes' spans meet down to 0.1503 GHz, at code 30 and 14.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 9.05 % under it. No oscillating point is outside the ratings.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 64 | 128 | 1.5345 | -- | -- | 1.5345 to 2.3448 | 0 | 1.534500 to 2.285653 | none |
| 1 | 64 | 128 | 1.4920 | -- | -- | 1.4920 to 2.2857 | 0 | 1.492049 to 2.222169 | none |
| 2 | 57.01752 | 128 | 1.4462 | 64 | 1.5311 | 1.4462 to 2.2222 | 0 | 1.446190 to 2.154040 | none |
| 3 | 57.01752 | 128 | 1.3966 | -- | -- | 1.3966 to 2.1540 | 0 | 1.396599 to 2.101741 | none |
| 4 | 57.01752 | 128 | 1.3604 | -- | -- | 1.3604 to 2.1017 | 0 | 1.360401 to 2.024150 | none |
| 5 | 50.79683 | 114.035 | 1.3036 | 57.01752 | 1.3982 | 1.3036 to 2.0241 | 0 | 1.303618 to 1.940192 | none |
| 6 | 50.79683 | 114.035 | 1.2400 | 1625.499 | 1.9402 | 1.2400 to 1.9402 | 0 | 1.240007 to 1.849138 | none |
| 7 | 45.25483 | 114.035 | 1.1711 | 1290.159 | 1.8491 | 1.1711 to 1.8491 | 0 | 1.368852 to 1.849138 | none |
| 8 | 57.01752 | 128 | 1.3689 | -- | -- | 1.3689 to 2.1038 | 0 | 1.368852 to 2.025179 | none |
| 9 | 50.79683 | 114.035 | 1.3127 | -- | -- | 1.3127 to 2.0252 | 0 | 1.312696 to 1.940058 | none |
| 10 | 50.79683 | 114.035 | 1.2505 | 1625.499 | 1.9401 | 1.2505 to 1.9401 | 0 | 1.250486 to 1.848271 | none |
| 11 | 45.25483 | 114.035 | 1.1832 | 456.1401 | 1.8483 | 1.1832 to 1.8483 | 0 | 1.183229 to 1.779593 | none |
| 12 | 45.25483 | 114.035 | 1.1350 | 456.1401 | 1.7796 | 1.1350 to 1.7796 | 0 | 1.134970 to 1.677429 | none |
| 13 | 40.31747 | 101.5937 | 1.0555 | 406.3747 | 1.6774 | 1.0555 to 1.6774 | 0 | 1.055487 to 1.565379 | none |
| 14 | 35.91879 | 90.50967 | 0.9715 | 362.0387 | 1.5654 | 0.9715 to 1.5654 | 0 | 0.971491 to 1.442715 | none |
| 15 | 32 | 90.50967 | 0.8765 | 322.5398 | 1.4427 | 0.8765 to 1.4427 | 0 | 1.150285 to 1.442715 | none |
| 16 | 45.25483 | 101.5937 | 1.1503 | 406.3747 | 1.7815 | 1.1503 to 1.7815 | 0 | 1.150285 to 1.676766 | none |
| 17 | 40.31747 | 101.5937 | 1.0723 | 406.3747 | 1.6768 | 1.0723 to 1.6768 | 0 | 1.072311 to 1.562108 | none |
| 18 | 35.91879 | 90.50967 | 0.9902 | 362.0387 | 1.5621 | 0.9902 to 1.5621 | 0 | 0.990151 to 1.436511 | none |
| 19 | 32 | 90.50967 | 0.8973 | 322.5398 | 1.4365 | 0.8973 to 1.4365 | 0 | 0.897305 to 1.338084 | none |
| 20 | 32 | 80.63495 | 0.8304 | 287.3503 | 1.3381 | 0.8304 to 1.3381 | 0 | 0.830357 to 1.193151 | none |
| 21 | 25.39842 | 71.83757 | 0.7245 | 256 | 1.1932 | 0.7245 to 1.1932 | 0 | 0.724477 to 1.040802 | none |
| 22 | 22.62742 | 64 | 0.6114 | 203.1873 | 1.0408 | 0.6114 to 1.0408 | 0 | 0.611353 to 0.875873 | none |
| 23 | 17.95939 | 50.79683 | 0.4885 | 161.2699 | 0.8759 | 0.4885 to 0.8759 | 0 | 0.854594 to 0.875873 | none |
| 24 | 32 | 80.63495 | 0.8546 | 287.3503 | 1.3304 | 0.8546 to 1.3304 | 0 | 0.854594 to 1.184750 | none |
| 25 | 28.50876 | 71.83757 | 0.7505 | 228.0701 | 1.1848 | 0.7505 to 1.1848 | 0 | 0.750542 to 1.029202 | none |
| 26 | 22.62742 | 64 | 0.6380 | 203.1873 | 1.0292 | 0.6380 to 1.0292 | 0 | 0.638007 to 0.863246 | none |
| 27 | 17.95939 | 50.79683 | 0.5158 | 161.2699 | 0.8632 | 0.5158 to 0.8632 | 0 | 0.515756 to 0.732511 | none |
| 28 | 14.25438 | 40.31747 | 0.4283 | 128 | 0.7325 | 0.4283 to 0.7325 | 0 | 0.428341 to 0.539934 | none |
| 29 | 10.07937 | 28.50876 | 0.2926 | 90.50967 | 0.5399 | 0.2926 to 0.5399 | 0 | 0.292560 to 0.316039 | none |
| 30 | 8 | 14.25438 | 0.1503 | 45.25483 | 0.3160 | 0.1503 to 0.3160 | 0 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, high resistors, 125 °C, 3.30 V

Record [`20261227-073632-a2846fb`](records/20261227-073632-a2846fb.md), 1472 points, 1360 s on the fleet.

- Top frequency on a lock range: **2.6061 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1710 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1014 points pass the provisional crossing and amplitude rule. The top is 2.6061 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.6061 GHz at 2048 µA). The minima lie between 16 µA (code 30) and 128 µA (codes 0 to 6 and 8 to 10), the maxima lie between 57 µA (codes 6 and 30) and 1625 µA (code 11). Codes 1 to 3, 5, 8 and 9 have no maximum inside the grid. There is no gap: the codes' spans meet down to 0.1710 GHz, at code 30 and 16 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. No oscillating point is outside the ratings.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 64 | 128 | 1.6430 | 71.83757 | 1.7146 | 1.6430 to 2.6061 | 0 | 1.643046 to 2.549109 | none |
| 1 | 64 | 128 | 1.6027 | -- | -- | 1.6027 to 2.5491 | 0 | 1.602667 to 2.487227 | none |
| 2 | 64 | 128 | 1.5589 | -- | -- | 1.5589 to 2.4872 | 0 | 1.558859 to 2.420096 | none |
| 3 | 64 | 128 | 1.5112 | -- | -- | 1.5112 to 2.4201 | 0 | 1.511186 to 2.367032 | none |
| 4 | 57.01752 | 128 | 1.4754 | 64 | 1.5563 | 1.4754 to 2.3670 | 0 | 1.475357 to 2.289640 | none |
| 5 | 57.01752 | 128 | 1.4200 | -- | -- | 1.4200 to 2.2896 | 0 | 1.419986 to 2.205738 | none |
| 6 | 50.79683 | 128 | 1.3594 | 57.01752 | 1.4525 | 1.3594 to 2.2057 | 0 | 1.359425 to 2.114323 | none |
| 7 | 50.79683 | 114.035 | 1.2920 | 574.7006 | 2.1081 | 1.2920 to 2.1143 | 0 | 1.481664 to 2.114323 | none |
| 8 | 57.01752 | 128 | 1.4817 | -- | -- | 1.4817 to 2.3669 | 0 | 1.481664 to 2.288914 | none |
| 9 | 57.01752 | 128 | 1.4272 | -- | -- | 1.4272 to 2.2889 | 0 | 1.427221 to 2.203886 | none |
| 10 | 50.79683 | 128 | 1.3678 | 574.7006 | 2.1966 | 1.3678 to 2.2039 | 0 | 1.367789 to 2.110788 | none |
| 11 | 50.79683 | 114.035 | 1.3011 | 1625.499 | 2.1108 | 1.3011 to 2.1108 | 0 | 1.301142 to 2.036525 | none |
| 12 | 50.79683 | 114.035 | 1.2506 | 512 | 2.0365 | 1.2506 to 2.0365 | 0 | 1.250627 to 1.931858 | none |
| 13 | 45.25483 | 114.035 | 1.1723 | 512 | 1.9319 | 1.1723 to 1.9319 | 0 | 1.172270 to 1.816317 | none |
| 14 | 40.31747 | 101.5937 | 1.0849 | 456.1401 | 1.8163 | 1.0849 to 1.8163 | 0 | 1.084940 to 1.687633 | none |
| 15 | 35.91879 | 101.5937 | 0.9887 | 406.3747 | 1.6876 | 0.9887 to 1.6876 | 0 | 1.262879 to 1.687633 | none |
| 16 | 45.25483 | 114.035 | 1.2629 | 512 | 2.0372 | 1.2629 to 2.0372 | 0 | 1.262879 to 1.929515 | none |
| 17 | 45.25483 | 114.035 | 1.1864 | 456.1401 | 1.9295 | 1.1864 to 1.9295 | 0 | 1.186380 to 1.810375 | none |
| 18 | 40.31747 | 101.5937 | 1.1006 | 456.1401 | 1.8104 | 1.1006 to 1.8104 | 0 | 1.100607 to 1.677685 | none |
| 19 | 35.91879 | 101.5937 | 1.0067 | 406.3747 | 1.6777 | 1.0067 to 1.6777 | 0 | 1.006721 to 1.567958 | none |
| 20 | 35.91879 | 90.50967 | 0.9338 | 362.0387 | 1.5680 | 0.9338 to 1.5680 | 0 | 0.933780 to 1.407884 | none |
| 21 | 28.50876 | 80.63495 | 0.8210 | 322.5398 | 1.4079 | 0.8210 to 1.4079 | 0 | 0.821017 to 1.236316 | none |
| 22 | 25.39842 | 71.83757 | 0.6975 | 256 | 1.2363 | 0.6975 to 1.2363 | 0 | 0.697459 to 1.047768 | none |
| 23 | 20.15874 | 57.01752 | 0.5615 | 203.1873 | 1.0478 | 0.5615 to 1.0478 | 0 | 0.955320 to 1.047768 | none |
| 24 | 35.91879 | 90.50967 | 0.9553 | 362.0387 | 1.5550 | 0.9553 to 1.5550 | 0 | 0.955320 to 1.392911 | none |
| 25 | 28.50876 | 80.63495 | 0.8447 | 287.3503 | 1.3929 | 0.8447 to 1.3929 | 0 | 0.844671 to 1.215635 | none |
| 26 | 25.39842 | 71.83757 | 0.7226 | 256 | 1.2156 | 0.7226 to 1.2156 | 0 | 0.722630 to 1.024965 | none |
| 27 | 20.15874 | 57.01752 | 0.5880 | 203.1873 | 1.0250 | 0.5880 to 1.0250 | 0 | 0.587963 to 0.868117 | none |
| 28 | 16 | 45.25483 | 0.4887 | 161.2699 | 0.8681 | 0.4887 to 0.8681 | 0 | 0.488684 to 0.643454 | none |
| 29 | 11.31371 | 32 | 0.3338 | 114.035 | 0.6435 | 0.3338 to 0.6435 | 0 | 0.333831 to 0.380085 | none |
| 30 | 8 | 16 | 0.1710 | 57.01752 | 0.3801 | 0.1710 to 0.3801 | 0 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, high resistors, 125 °C, 3.63 V

Record [`20261227-073814-a2846fb`](records/20261227-073814-a2846fb.md), 1472 points, 1357 s on the fleet.

- Top frequency on a lock range: **2.8405 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.8242 GHz**, at load code 22.
- Gaps: 4.
  - From 0.2484 GHz (code 30) up to 0.4475 GHz (code 29): 199.0950 MHz that no code reaches on a lock range.
  - From 0.4857 GHz (code 29) up to 0.6176 GHz (code 28): 131.8897 MHz that no code reaches on a lock range.
  - From 0.6676 GHz (code 28) up to 0.6837 GHz (code 23): 16.1514 MHz that no code reaches on a lock range.
  - From 0.7900 GHz (code 27) up to 0.8242 GHz (code 22): 34.1950 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 995 points pass the provisional crossing and amplitude rule. The top is 2.8405 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.8405 GHz at 2048 µA). The minima lie between 102 µA (codes 15, 19, 20 and 24) and 144 µA (code 0), the maxima lie between 12.7 µA (code 29) and 724 µA (codes 5, 6, 9 and 10). Codes 21 to 23 and 25 to 30 have no minimum inside the grid. Codes 0, 2 to 4, 8, 28 and 30 have no maximum inside the grid. The spans break 4 times, so the lowest frequency reached without a gap from the top is 0.8242 GHz, at code 22 and 50.8 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 165 points outside the ratings are codes 21 to 23 and 25 to 30, from 10.1 to 2048 µA, where the take-off pair's drains, the `clk` outputs, reach 3.6367 V, 6.71 mV above the 3.63 V supply; the worst excursions: xr3_vsub 3.6367 V, xr4_vsub 3.6367 V; counting them, the lowest frequency reached without a gap from the top is 0.1924 GHz, at code 30 and 18 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 71.83757 | 143.6751 | 1.7377 | -- | -- | 1.7377 to 2.8405 | 0 | 1.737738 to 2.786580 | none |
| 1 | 64 | 128 | 1.6998 | 71.83757 | 1.7714 | 1.6998 to 2.7866 | 0 | 1.699776 to 2.727602 | none |
| 2 | 64 | 128 | 1.6580 | -- | -- | 1.6580 to 2.7276 | 0 | 1.658045 to 2.663024 | none |
| 3 | 64 | 128 | 1.6125 | -- | -- | 1.6125 to 2.6630 | 0 | 1.612521 to 2.610050 | none |
| 4 | 64 | 128 | 1.5773 | -- | -- | 1.5773 to 2.6101 | 0 | 1.577255 to 2.534074 | none |
| 5 | 57.01752 | 128 | 1.5239 | 724.0773 | 2.5222 | 1.5239 to 2.5341 | 0 | 1.523900 to 2.450988 | none |
| 6 | 57.01752 | 128 | 1.4651 | 724.0773 | 2.4416 | 1.4651 to 2.4510 | 0 | 1.465071 to 2.360223 | none |
| 7 | 57.01752 | 128 | 1.4000 | 645.0796 | 2.3536 | 1.4000 to 2.3602 | 0 | 1.581895 to 2.360223 | none |
| 8 | 64 | 128 | 1.5819 | -- | -- | 1.5819 to 2.6075 | 0 | 1.581895 to 2.530950 | none |
| 9 | 57.01752 | 128 | 1.5292 | 724.0773 | 2.5209 | 1.5292 to 2.5309 | 0 | 1.529207 to 2.446980 | none |
| 10 | 57.01752 | 128 | 1.4712 | 724.0773 | 2.4396 | 1.4712 to 2.4470 | 0 | 1.471193 to 2.354785 | none |
| 11 | 50.79683 | 128 | 1.4072 | 645.0796 | 2.3512 | 1.4072 to 2.3548 | 0 | 1.407150 to 2.277090 | none |
| 12 | 50.79683 | 114.035 | 1.3567 | 645.0796 | 2.2770 | 1.3567 to 2.2771 | 0 | 1.356690 to 2.171731 | none |
| 13 | 50.79683 | 114.035 | 1.2783 | 574.7006 | 2.1717 | 1.2783 to 2.1717 | 0 | 1.278281 to 2.053902 | none |
| 14 | 45.25483 | 114.035 | 1.1912 | 512 | 2.0539 | 1.1912 to 2.0539 | 0 | 1.191163 to 1.922341 | none |
| 15 | 40.31747 | 101.5937 | 1.0931 | 512 | 1.9223 | 1.0931 to 1.9223 | 0 | 1.366246 to 1.922341 | none |
| 16 | 50.79683 | 114.035 | 1.3662 | 645.0796 | 2.2748 | 1.3662 to 2.2748 | 0 | 1.366246 to 2.167640 | none |
| 17 | 45.25483 | 114.035 | 1.2894 | 574.7006 | 2.1676 | 1.2894 to 2.1676 | 0 | 1.289352 to 2.046911 | none |
| 18 | 45.25483 | 114.035 | 1.2041 | 512 | 2.0469 | 1.2041 to 2.0469 | 0 | 1.204087 to 1.910528 | none |
| 19 | 40.31747 | 101.5937 | 1.1076 | 456.1401 | 1.9105 | 1.1076 to 1.9105 | 0 | 1.107628 to 1.790418 | none |
| 20 | 35.91879 | 101.5937 | 1.0320 | 456.1401 | 1.7904 | 1.0320 to 1.7904 | 0 | 1.105707 to 1.622305 | 1.029424 to 1.031954 |
| 21 | 32 | -- | -- | 362.0387 | 1.6223 | 0.9284 to 1.0294, 1.1057 to 1.6223 | 6 | 1.180124 to 1.433670 | 0.909262 to 0.928365, 1.029424 to 1.105707 |
| 22 | 28.50876 | -- | -- | 322.5398 | 1.4337 | 0.8242 to 0.9093, 1.1801 to 1.4337 | 11 | 1.180124 to 1.225267 | 0.763110 to 0.824174, 0.909262 to 1.169582 |
| 23 | 22.62742 | -- | -- | 256 | 1.2253 | 0.6837 to 0.7631, 1.1696 to 1.2253 | 14 | 1.169582 to 1.225267 | 0.763110 to 1.050649 |
| 24 | 35.91879 | 101.5937 | 1.0506 | 406.3747 | 1.7756 | 1.0506 to 1.7756 | 0 | 1.050649 to 1.054649, 1.126670 to 1.600084 | none |
| 25 | 32 | -- | -- | 362.0387 | 1.6001 | 0.9486 to 1.0546, 1.1267 to 1.6001 | 6 | 1.195482 to 1.402580 | 0.931900 to 0.948609, 1.054649 to 1.126670 |
| 26 | 28.50876 | -- | -- | 322.5398 | 1.4026 | 0.8469 to 0.9319, 1.1955 to 1.4026 | 11 | none | 0.789979 to 0.846908, 0.931900 to 1.132797, 1.189806 to 1.195482 |
| 27 | 22.62742 | -- | -- | 256 | 1.1898 | 0.7094 to 0.7900, 1.1328 to 1.1898 | 14 | none | 0.667574 to 0.709439, 0.789979 to 0.953112, 0.979980 to 1.132797 |
| 28 | 17.95939 | -- | -- | -- | -- | 0.6176 to 0.6676, 0.9531 to 0.9800 | 21 | none | 0.485699 to 0.617589, 0.667574 to 0.953112 |
| 29 | 11.31371 | -- | -- | 12.69921 | 0.4857 | 0.4475 to 0.4857 | 38 | none | 0.248450 to 0.447545 |
| 30 | 8 | -- | -- | -- | -- | 0.2397 to 0.2484 | 44 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, typical resistors, −40 °C, 2.97 V

Record [`20261227-073858-a2846fb`](records/20261227-073858-a2846fb.md), 1472 points, 1356 s on the fleet.

- Top frequency on a lock range: **1.7052 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2299 GHz**, at load code 29.
- Gaps: 1.
  - From 0.1984 GHz (code 30) up to 0.2299 GHz (code 29): 31.5025 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1131 points pass the provisional crossing and amplitude rule. The top is 1.7052 GHz at code 0 and 512 µA (the top-frequency bench: 1.7052 GHz at 512 µA). The minima lie between 18 µA (code 30) and 181 µA (codes 0 to 3 and 8), the maxima lie between 8.98 µA (code 29) and 512 µA (codes 0 and 1). The spans break once, so the lowest frequency reached without a gap from the top is 0.2299 GHz, at code 29 and 35.9 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 33.86 % under it. The 37 points outside the ratings are codes 23 and 27 to 30, from 128 to 2048 µA, where the tail devices' junctions are forward-biased by up to 2.17 mV; the take-off tail devices' junctions are forward-biased by up to 0.599 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 40.31747 | 181.0193 | 1.2081 | 512 | 1.7052 | 1.2081 to 1.7052 | 0 | 1.208080 to 1.645738 | none |
| 1 | 40.31747 | 181.0193 | 1.1569 | 512 | 1.6457 | 1.1569 to 1.6457 | 0 | 1.156886 to 1.580734 | none |
| 2 | 40.31747 | 181.0193 | 1.1025 | 456.1401 | 1.5807 | 1.1025 to 1.5807 | 0 | 1.102475 to 1.510572 | none |
| 3 | 35.91879 | 181.0193 | 1.0468 | 456.1401 | 1.5106 | 1.0468 to 1.5106 | 0 | 1.046812 to 1.455633 | none |
| 4 | 35.91879 | 161.2699 | 1.0045 | 406.3747 | 1.4556 | 1.0045 to 1.4556 | 0 | 1.004503 to 1.374389 | none |
| 5 | 32 | 161.2699 | 0.9387 | 406.3747 | 1.3744 | 0.9387 to 1.3744 | 0 | 0.938723 to 1.287488 | none |
| 6 | 32 | 143.6751 | 0.8688 | 362.0387 | 1.2875 | 0.8688 to 1.2875 | 0 | 0.868823 to 1.193782 | none |
| 7 | 28.50876 | 128 | 0.7970 | 322.5398 | 1.1938 | 0.7970 to 1.1938 | 0 | 1.065639 to 1.193782 | none |
| 8 | 35.91879 | 181.0193 | 1.0656 | 456.1401 | 1.5162 | 1.0656 to 1.5162 | 0 | 1.065639 to 1.438556 | none |
| 9 | 35.91879 | 161.2699 | 1.0032 | 406.3747 | 1.4386 | 1.0032 to 1.4386 | 0 | 1.003240 to 1.351599 | none |
| 10 | 32 | 161.2699 | 0.9388 | 362.0387 | 1.3516 | 0.9388 to 1.3516 | 0 | 0.938764 to 1.262641 | none |
| 11 | 32 | 143.6751 | 0.8672 | 362.0387 | 1.2626 | 0.8672 to 1.2626 | 0 | 0.867241 to 1.195237 | none |
| 12 | 28.50876 | 143.6751 | 0.8201 | 322.5398 | 1.1952 | 0.8201 to 1.1952 | 0 | 0.820091 to 1.094876 | none |
| 13 | 28.50876 | 128 | 0.7402 | 287.3503 | 1.0949 | 0.7402 to 1.0949 | 0 | 0.740215 to 0.989763 | none |
| 14 | 25.39842 | 114.035 | 0.6573 | 256 | 0.9898 | 0.6573 to 0.9898 | 0 | 0.657257 to 0.879199 | none |
| 15 | 22.62742 | 101.5937 | 0.5715 | 228.0701 | 0.8792 | 0.5715 to 0.8792 | 0 | none | 0.879199 to 0.891863 |
| 16 | 32 | 143.6751 | 0.8919 | 362.0387 | 1.2650 | 0.8919 to 1.2650 | 0 | 0.891863 to 1.168880 | none |
| 17 | 28.50876 | 128 | 0.8208 | 322.5398 | 1.1689 | 0.8208 to 1.1689 | 0 | 0.820809 to 1.066814 | none |
| 18 | 25.39842 | 128 | 0.7412 | 287.3503 | 1.0668 | 0.7412 to 1.0668 | 0 | 0.741245 to 0.958889 | none |
| 19 | 22.62742 | 114.035 | 0.6577 | 256 | 0.9589 | 0.6577 to 0.9589 | 0 | 0.657749 to 0.878662 | none |
| 20 | 22.62742 | 101.5937 | 0.5975 | 228.0701 | 0.8787 | 0.5975 to 0.8787 | 0 | 0.597485 to 0.758995 | none |
| 21 | 17.95939 | 80.63495 | 0.5077 | 203.1873 | 0.7590 | 0.5077 to 0.7590 | 0 | 0.507693 to 0.636149 | none |
| 22 | 16 | 71.83757 | 0.4117 | 161.2699 | 0.6361 | 0.4117 to 0.6361 | 0 | 0.411721 to 0.502338 | none |
| 23 | 11.31371 | 50.79683 | 0.3091 | 128 | 0.5023 | 0.3091 to 0.5023 | 2 | none | 0.502338 to 0.684980 |
| 24 | 25.39842 | 114.035 | 0.6850 | 256 | 0.9592 | 0.6850 to 0.9592 | 0 | 0.684980 to 0.845665 | none |
| 25 | 20.15874 | 101.5937 | 0.5988 | 22.62742 | 0.8457 | 0.5988 to 0.8457 | 0 | 0.598763 to 0.743026 | none |
| 26 | 17.95939 | 80.63495 | 0.5036 | 181.0193 | 0.7259 | 0.5036 to 0.7430 | 0 | 0.503562 to 0.624785 | none |
| 27 | 14.25438 | 64 | 0.4058 | 16 | 0.6248 | 0.4058 to 0.6248 | 1 | 0.405846 to 0.545447 | none |
| 28 | 12.69921 | 57.01752 | 0.3389 | 128 | 0.5011 | 0.3389 to 0.5454 | 2 | 0.338904 to 0.391214 | none |
| 29 | 8 | 35.91879 | 0.2299 | 8.979696 | 0.3912 | 0.2299 to 0.3912 | 10 | none | 0.198423 to 0.229925 |
| 30 | 8 | 17.95939 | 0.1180 | 45.25483 | 0.1984 | 0.1180 to 0.1984 | 22 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, high resistors, −40 °C, 3.63 V

Record [`20261227-082035-d7ff4f5`](records/20261227-082035-d7ff4f5.md), 1472 points, 1348 s on the fleet.

- Top frequency on a lock range: **3.2307 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.7990 GHz**, at load code 28.
- Gaps: 2.
  - From 0.3715 GHz (code 30) up to 0.6180 GHz (code 29): 246.5467 MHz that no code reaches on a lock range.
  - From 0.6744 GHz (code 29) up to 0.7990 GHz (code 28): 124.6443 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1106 points pass the provisional crossing and amplitude rule. The top is 3.2307 GHz at code 0 and 813 µA (the top-frequency bench: 3.2307 GHz at 813 µA). The minima lie between 102 µA (codes 0, 1, 20 and 25) and 128 µA (codes 6 and 7), the maxima lie between 287 µA (code 28) and 813 µA (codes 0 and 1). Codes 21 to 23 and 26 to 30 have no minimum inside the grid. Codes 29 and 30 have no maximum inside the grid. The spans break twice, so the lowest frequency reached without a gap from the top is 0.7990 GHz, at code 28 and 28.5 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. The 130 points outside the ratings are codes 21 to 23 and 26 to 30, from 10.1 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.312 mV; the take-off pair's drains, the `clk` outputs, reach 3.6383 V, 8.25 mV above the 3.63 V supply, and their |Vds| reaches 3.6342 V; the worst excursions: xr3_vsub 3.6382 V, xr4_vsub 3.6383 V; counting them, the lowest frequency reached without a gap from the top is 0.2575 GHz, at code 30 and 25.4 µA, and the spans meet all the way down with no gap.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 35.91879 | 101.5937 | 1.6550 | 812.7493 | 3.2307 | 1.6550 to 3.2307 | 0 | 1.654978 to 3.185852 | none |
| 1 | 35.91879 | 101.5937 | 1.6268 | 812.7493 | 3.1859 | 1.6268 to 3.1859 | 0 | 1.626835 to 3.137491 | none |
| 2 | 35.91879 | 114.035 | 1.5950 | 724.0773 | 3.1375 | 1.5950 to 3.1375 | 0 | 1.594991 to 3.083804 | none |
| 3 | 35.91879 | 114.035 | 1.5591 | 724.0773 | 3.0838 | 1.5591 to 3.0838 | 0 | 1.559133 to 3.039687 | none |
| 4 | 35.91879 | 114.035 | 1.5319 | 724.0773 | 3.0397 | 1.5319 to 3.0397 | 0 | 1.531851 to 2.969033 | none |
| 5 | 35.91879 | 114.035 | 1.4874 | 724.0773 | 2.9690 | 1.4874 to 2.9690 | 0 | 1.487386 to 2.886291 | none |
| 6 | 32 | 128 | 1.4362 | 724.0773 | 2.8863 | 1.4362 to 2.8863 | 0 | 1.436178 to 2.795934 | none |
| 7 | 32 | 128 | 1.3768 | 645.0796 | 2.7959 | 1.3768 to 2.7959 | 0 | 1.555581 to 2.795934 | none |
| 8 | 35.91879 | 114.035 | 1.5556 | 724.0773 | 3.0688 | 1.5556 to 3.0688 | 0 | 1.555581 to 3.002404 | none |
| 9 | 35.91879 | 114.035 | 1.5143 | 724.0773 | 3.0024 | 1.5143 to 3.0024 | 0 | 1.514292 to 2.924404 | none |
| 10 | 32 | 114.035 | 1.4671 | 724.0773 | 2.9244 | 1.4671 to 2.9244 | 0 | 1.467093 to 2.836632 | none |
| 11 | 32 | 114.035 | 1.4127 | 645.0796 | 2.8366 | 1.4127 to 2.8366 | 0 | 1.412688 to 2.765045 | none |
| 12 | 32 | 114.035 | 1.3703 | 645.0796 | 2.7650 | 1.3703 to 2.7650 | 0 | 1.370333 to 2.647234 | none |
| 13 | 28.50876 | 114.035 | 1.2998 | 645.0796 | 2.6472 | 1.2998 to 2.6472 | 0 | 1.299777 to 2.514471 | none |
| 14 | 28.50876 | 114.035 | 1.2169 | 574.7006 | 2.5145 | 1.2169 to 2.5145 | 0 | 1.216923 to 2.353530 | none |
| 15 | 25.39842 | 114.035 | 1.1207 | 512 | 2.3535 | 1.1207 to 2.3535 | 0 | 1.407897 to 2.353530 | none |
| 16 | 32 | 114.035 | 1.4079 | 645.0796 | 2.8111 | 1.4079 to 2.8111 | 0 | 1.407897 to 2.701151 | none |
| 17 | 32 | 114.035 | 1.3435 | 645.0796 | 2.7012 | 1.3435 to 2.7012 | 0 | 1.343525 to 2.572272 | none |
| 18 | 28.50876 | 114.035 | 1.2681 | 574.7006 | 2.5723 | 1.2681 to 2.5723 | 0 | 1.268078 to 2.419481 | none |
| 19 | 28.50876 | 114.035 | 1.1798 | 574.7006 | 2.4195 | 1.1798 to 2.4195 | 0 | 1.179775 to 2.289508 | none |
| 20 | 25.39842 | 101.5937 | 1.1119 | 512 | 2.2895 | 1.1119 to 2.2895 | 0 | 1.111863 to 2.080534 | none |
| 21 | 22.62742 | -- | -- | 456.1401 | 2.0805 | 1.0224 to 2.0805 | 5 | 1.022446 to 1.069284, 1.118344 to 1.824099 | none |
| 22 | 20.15874 | -- | -- | 406.3747 | 1.8241 | 0.9381 to 1.0693, 1.1183 to 1.8241 | 10 | 1.130977 to 1.526150 | 0.906157 to 0.938051, 1.069284 to 1.118344 |
| 23 | 16 | -- | -- | 322.5398 | 1.5262 | 0.8079 to 0.9062, 1.1310 to 1.5262 | 14 | 1.173530 to 1.526150 | 0.906157 to 1.130977 |
| 24 | 25.39842 | 114.035 | 1.1735 | 512 | 2.3602 | 1.1735 to 2.3602 | 0 | 1.173530 to 2.156640 | none |
| 25 | 25.39842 | 101.5937 | 1.0676 | 456.1401 | 2.1566 | 1.0676 to 2.1566 | 0 | 1.067597 to 1.911047 | none |
| 26 | 22.62742 | -- | -- | 406.3747 | 1.9110 | 0.9938 to 1.9110 | 7 | 0.993841 to 0.998521, 1.104000 to 1.616069 | none |
| 27 | 17.95939 | -- | -- | 322.5398 | 1.6161 | 0.8813 to 0.9985, 1.1040 to 1.6161 | 11 | 0.881312 to 0.893448, 1.128692 to 1.359314 | 0.998521 to 1.104000 |
| 28 | 16 | -- | -- | 287.3503 | 1.3593 | 0.7990 to 0.8934, 1.1287 to 1.3593 | 15 | none | 0.674359 to 0.799003, 0.893448 to 0.931170, 0.957296 to 1.128692 |
| 29 | 11.31371 | -- | -- | -- | -- | 0.6180 to 0.6744, 0.9312 to 0.9573 | 24 | none | 0.371460 to 0.618006, 0.674359 to 0.931170 |
| 30 | 8 | -- | -- | -- | -- | 0.3597 to 0.3715 | 44 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, high resistors, 25 °C, 2.97 V

Record [`20261227-082100-d7ff4f5`](records/20261227-082100-d7ff4f5.md), 1472 points, 1410 s on the fleet.

- Top frequency on a lock range: **2.5510 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1769 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1078 points pass the provisional crossing and amplitude rule. The top is 2.5510 GHz at code 0 and 1625 µA (the top-frequency bench: 2.5510 GHz at 1625 µA). The minima lie between 18 µA (code 30) and 128 µA (codes 0 to 6 and 8 to 10), the maxima lie between 57 µA (code 30) and 1625 µA (codes 0 and 1). There is no gap: the codes' spans meet down to 0.1769 GHz, at code 30 and 18 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 1.05 % under it. The 3 points outside the ratings are code 30, from 1290 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.269 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 45.25483 | 128 | 1.5559 | 1625.499 | 2.5510 | 1.5559 to 2.5510 | 0 | 1.555941 to 2.494375 | none |
| 1 | 45.25483 | 128 | 1.5179 | 1625.499 | 2.4944 | 1.5179 to 2.4944 | 0 | 1.517949 to 2.432624 | none |
| 2 | 45.25483 | 128 | 1.4761 | 574.7006 | 2.4326 | 1.4761 to 2.4326 | 0 | 1.476090 to 2.366510 | none |
| 3 | 45.25483 | 128 | 1.4298 | 574.7006 | 2.3665 | 1.4298 to 2.3665 | 0 | 1.429799 to 2.316638 | none |
| 4 | 45.25483 | 128 | 1.3965 | 574.7006 | 2.3166 | 1.3965 to 2.3166 | 0 | 1.396497 to 2.237933 | none |
| 5 | 40.31747 | 128 | 1.3415 | 512 | 2.2379 | 1.3415 to 2.2379 | 0 | 1.341468 to 2.152431 | none |
| 6 | 40.31747 | 128 | 1.2805 | 512 | 2.1524 | 1.2805 to 2.1524 | 0 | 1.280517 to 2.057298 | none |
| 7 | 35.91879 | 114.035 | 1.2134 | 512 | 2.0573 | 1.2134 to 2.0573 | 0 | 1.415760 to 2.057298 | none |
| 8 | 45.25483 | 128 | 1.4158 | 574.7006 | 2.3370 | 1.4158 to 2.3370 | 0 | 1.415760 to 2.259519 | none |
| 9 | 40.31747 | 128 | 1.3630 | 512 | 2.2595 | 1.3630 to 2.2595 | 0 | 1.362985 to 2.175387 | none |
| 10 | 40.31747 | 128 | 1.3046 | 512 | 2.1754 | 1.3046 to 2.1754 | 0 | 1.304576 to 2.080947 | none |
| 11 | 35.91879 | 114.035 | 1.2403 | 512 | 2.0809 | 1.2403 to 2.0809 | 0 | 1.240301 to 2.010020 | none |
| 12 | 35.91879 | 114.035 | 1.1922 | 456.1401 | 2.0100 | 1.1922 to 2.0100 | 0 | 1.192227 to 1.896300 | none |
| 13 | 35.91879 | 114.035 | 1.1131 | 406.3747 | 1.8963 | 1.1131 to 1.8963 | 0 | 1.113092 to 1.770213 | none |
| 14 | 32 | 101.5937 | 1.0263 | 406.3747 | 1.7702 | 1.0263 to 1.7702 | 0 | 1.026297 to 1.627766 | none |
| 15 | 28.50876 | 101.5937 | 0.9287 | 362.0387 | 1.6278 | 0.9287 to 1.6278 | 0 | 1.222107 to 1.627766 | none |
| 16 | 35.91879 | 114.035 | 1.2221 | 456.1401 | 2.0361 | 1.2221 to 2.0361 | 0 | 1.222107 to 1.922065 | none |
| 17 | 35.91879 | 114.035 | 1.1464 | 406.3747 | 1.9220 | 1.1464 to 1.9221 | 0 | 1.146409 to 1.795849 | none |
| 18 | 32 | 101.5937 | 1.0642 | 406.3747 | 1.7958 | 1.0642 to 1.7958 | 0 | 1.064193 to 1.652747 | none |
| 19 | 28.50876 | 101.5937 | 0.9693 | 362.0387 | 1.6527 | 0.9693 to 1.6527 | 0 | 0.969269 to 1.540896 | none |
| 20 | 28.50876 | 90.50967 | 0.9022 | 322.5398 | 1.5409 | 0.9022 to 1.5409 | 0 | 0.902232 to 1.367263 | none |
| 21 | 25.39842 | 80.63495 | 0.7903 | 287.3503 | 1.3673 | 0.7903 to 1.3673 | 0 | 0.790323 to 1.182102 | none |
| 22 | 20.15874 | 71.83757 | 0.6664 | 228.0701 | 1.1821 | 0.6664 to 1.1821 | 0 | 0.666441 to 0.979869 | none |
| 23 | 16 | 57.01752 | 0.5312 | 181.0193 | 0.9799 | 0.5312 to 0.9799 | 0 | 0.948594 to 0.979869 | none |
| 24 | 28.50876 | 90.50967 | 0.9486 | 322.5398 | 1.5674 | 0.9486 to 1.5674 | 0 | 0.948594 to 1.393366 | none |
| 25 | 25.39842 | 80.63495 | 0.8420 | 287.3503 | 1.3934 | 0.8420 to 1.3934 | 0 | 0.841951 to 1.206893 | none |
| 26 | 20.15874 | 71.83757 | 0.7208 | 228.0701 | 1.2069 | 0.7208 to 1.2069 | 0 | 0.720806 to 1.003371 | none |
| 27 | 17.95939 | 64 | 0.5903 | 181.0193 | 1.0034 | 0.5903 to 1.0034 | 0 | 0.590324 to 0.851879 | none |
| 28 | 14.25438 | 50.79683 | 0.4942 | 161.2699 | 0.8519 | 0.4942 to 0.8519 | 0 | 0.494224 to 0.619358 | none |
| 29 | 10.07937 | 35.91879 | 0.3419 | 114.035 | 0.6194 | 0.3419 to 0.6194 | 0 | 0.341890 to 0.356143 | none |
| 30 | 8 | 17.95939 | 0.1769 | 57.01752 | 0.3561 | 0.1769 to 0.3561 | 3 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, typical resistors, 25 °C, 3.63 V

Record [`20261227-100014-8ae537e`](records/20261227-100014-8ae537e.md), 1472 points, 1777 s on the fleet.

- Top frequency on a lock range: **2.0003 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.8093 GHz**, at load code 15.
- Gaps: 4.
  - From 0.4113 GHz (code 29) up to 0.4952 GHz (code 23): 83.8892 MHz that no code reaches on a lock range.
  - From 0.5649 GHz (code 28) up to 0.6145 GHz (code 27): 49.6166 MHz that no code reaches on a lock range.
  - From 0.6804 GHz (code 22) up to 0.7333 GHz (code 26): 52.8534 MHz that no code reaches on a lock range.
  - From 0.7988 GHz (code 21) up to 0.8093 GHz (code 15): 10.5078 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 1058 points pass the provisional crossing and amplitude rule. The top is 2.0003 GHz at code 0 and 724 µA (the top-frequency bench: 1.9975 GHz at 813 µA). The minima lie at 203 µA (codes 0 to 2), the maxima lie between 16 µA (codes 23 and 28) and 724 µA (code 0). Codes 3 to 29 have no minimum inside the grid. Codes 13 to 15, 18 to 20, 22, 24 to 26 and 29 have no maximum inside the grid. The spans break 4 times, so the lowest frequency reached without a gap from the top is 0.8093 GHz, at code 15 and 50.8 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 22.41 % under it. The 581 points outside the ratings are codes 3 to 30, from 8 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.18 mV; the take-off tail devices' junctions are forward-biased by up to 0.408 mV; the take-off pair's drains, the `clk` outputs, reach 3.6441 V, 0.0141 V above the 3.63 V supply, and their |Vds| reaches 3.6378 V; the worst excursions: xr3_vsub 3.6441 V, xr4_vsub 3.6441 V; counting them, the lowest frequency reached without a gap from the top is 0.2664 GHz, at code 29 and 40.3 µA.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 203.1873 | 1.4046 | 724.0773 | 2.0003 | 1.4046 to 2.0003 | 0 | 1.404624 to 1.940305 | none |
| 1 | 57.01752 | 203.1873 | 1.3546 | 645.0796 | 1.9403 | 1.3546 to 1.9403 | 0 | 1.354585 to 1.877761 | none |
| 2 | 50.79683 | 203.1873 | 1.2999 | 645.0796 | 1.8778 | 1.2999 to 1.8778 | 0 | 1.299945 to 1.808511 | none |
| 3 | 50.79683 | -- | -- | 645.0796 | 1.8085 | 1.2412 to 1.8085 | 2 | 1.241207 to 1.751396 | none |
| 4 | 50.79683 | -- | -- | 574.7006 | 1.7514 | 1.2092 to 1.7514 | 5 | 1.209195 to 1.273906, 1.346733 to 1.670886 | none |
| 5 | 45.25483 | -- | -- | 574.7006 | 1.6709 | 1.1497 to 1.2739, 1.3467 to 1.6709 | 7 | 1.149692 to 1.206984, 1.385591 to 1.583632 | 1.273906 to 1.346733 |
| 6 | 45.25483 | -- | -- | 512 | 1.5836 | 1.0971 to 1.2070, 1.3856 to 1.5836 | 10 | 1.097112 to 1.142846, 1.385591 to 1.486472 | 1.206984 to 1.349482 |
| 7 | 40.31747 | -- | -- | 456.1401 | 1.4865 | 1.0272 to 1.1428, 1.3495 to 1.4865 | 11 | 1.349482 to 1.486472 | 1.142846 to 1.250982 |
| 8 | 50.79683 | -- | -- | 645.0796 | 1.8039 | 1.2510 to 1.8039 | 2 | 1.250982 to 1.727664 | none |
| 9 | 45.25483 | -- | -- | 574.7006 | 1.7277 | 1.2002 to 1.7277 | 5 | 1.200191 to 1.272331, 1.347235 to 1.641120 | none |
| 10 | 45.25483 | -- | -- | 512 | 1.6411 | 1.1504 to 1.2723, 1.3472 to 1.6411 | 8 | 1.150435 to 1.193762, 1.384396 to 1.548762 | 1.272331 to 1.347235 |
| 11 | 40.31747 | -- | -- | 512 | 1.5488 | 1.0861 to 1.1938, 1.3844 to 1.5488 | 10 | 1.086070 to 1.154767, 1.384396 to 1.470861 | 1.193762 to 1.354885 |
| 12 | 40.31747 | -- | -- | 456.1401 | 1.4709 | 1.0402 to 1.1548, 1.3549 to 1.4709 | 11 | 1.040161 to 1.074630, 1.354885 to 1.362138 | 1.154767 to 1.303980 |
| 13 | 35.91879 | -- | -- | -- | -- | 0.9777 to 1.0746, 1.3040 to 1.3621 | 14 | 0.977747 to 0.982385 | 1.074630 to 1.303980 |
| 14 | 32 | -- | -- | -- | -- | 0.8919 to 0.9824 | 27 | none | 0.890029 to 0.891859 |
| 15 | 28.50876 | -- | -- | -- | -- | 0.8093 to 0.8900 | 29 | none | 0.890029 to 1.099841, 1.206511 to 1.393833 |
| 16 | 40.31747 | -- | -- | 512 | 1.5336 | 1.0998 to 1.2065, 1.3938 to 1.5336 | 10 | 1.099841 to 1.141697, 1.393833 to 1.429923 | 1.206511 to 1.350737 |
| 17 | 40.31747 | -- | -- | 456.1401 | 1.4299 | 1.0432 to 1.1417, 1.3507 to 1.4299 | 12 | 1.043200 to 1.066999 | 1.141697 to 1.254633, 1.308322 to 1.350737 |
| 18 | 35.91879 | -- | -- | -- | -- | 0.9660 to 1.0670, 1.2546 to 1.3083 | 15 | 0.965961 to 0.979317 | 1.066999 to 1.254633 |
| 19 | 32 | -- | -- | -- | -- | 0.8936 to 0.9793 | 28 | 0.893560 to 0.911787 | none |
| 20 | 28.50876 | -- | -- | -- | -- | 0.8289 to 0.9118 | 29 | none | 0.798800 to 0.828908 |
| 21 | 22.62742 | -- | -- | 25.39842 | 0.7988 | 0.7337 to 0.7988 | 31 | none | 0.680419 to 0.733687 |
| 22 | 20.15874 | -- | -- | -- | -- | 0.6194 to 0.6804 | 33 | none | 0.534373 to 0.619449 |
| 23 | 14.25438 | -- | -- | 16 | 0.5344 | 0.4952 to 0.5344 | 36 | none | 0.534373 to 0.913606 |
| 24 | 32 | -- | -- | -- | -- | 0.9136 to 0.9997 | 28 | none | 0.899176 to 0.913606 |
| 25 | 28.50876 | -- | -- | -- | -- | 0.8314 to 0.8992 | 30 | none | 0.787849 to 0.831352 |
| 26 | 22.62742 | -- | -- | -- | -- | 0.7333 to 0.7878 | 32 | none | 0.659314 to 0.733273 |
| 27 | 17.95939 | -- | -- | 20.15874 | 0.6593 | 0.6145 to 0.6593 | 34 | none | 0.564897 to 0.614514 |
| 28 | 14.25438 | -- | -- | 16 | 0.5649 | 0.5235 to 0.5649 | 36 | none | 0.411270 to 0.523518 |
| 29 | 10.07937 | -- | -- | -- | -- | 0.3793 to 0.4113 | 40 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 46 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, typical resistors, −40 °C, 3.30 V

Record [`20261227-100952-8ae537e`](records/20261227-100952-8ae537e.md), 1472 points, 1379 s on the fleet.

- Top frequency on a lock range: **1.9631 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2706 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2490 GHz (code 30) up to 0.2706 GHz (code 29): 21.5597 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1116 points pass the provisional crossing and amplitude rule. The top is 1.9631 GHz at code 0 and 645 µA (the top-frequency bench: 1.9631 GHz at 645 µA). The minima lie between 22.6 µA (code 30) and 203 µA (codes 0 and 1), the maxima lie between 57 µA (code 30) and 645 µA (codes 0 and 1). The spans break once, so the lowest frequency reached without a gap from the top is 0.2706 GHz, at code 29 and 40.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 23.86 % under it. The 24 points outside the ratings are codes 29 and 30, from 181 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.99 mV; the take-off tail devices' junctions are forward-biased by up to 0.606 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 40.31747 | 203.1873 | 1.3235 | 645.0796 | 1.9631 | 1.3235 to 1.9631 | 0 | 1.323519 to 1.902753 | none |
| 1 | 40.31747 | 203.1873 | 1.2756 | 645.0796 | 1.9028 | 1.2756 to 1.9028 | 0 | 1.275580 to 1.839861 | none |
| 2 | 40.31747 | 181.0193 | 1.2232 | 574.7006 | 1.8399 | 1.2232 to 1.8399 | 0 | 1.223157 to 1.769393 | none |
| 3 | 40.31747 | 181.0193 | 1.1643 | 574.7006 | 1.7694 | 1.1643 to 1.7694 | 0 | 1.164310 to 1.713147 | none |
| 4 | 35.91879 | 181.0193 | 1.1214 | 512 | 1.7131 | 1.1214 to 1.7131 | 0 | 1.121406 to 1.630705 | none |
| 5 | 35.91879 | 161.2699 | 1.0568 | 512 | 1.6307 | 1.0567 to 1.6307 | 0 | 1.056743 to 1.539428 | none |
| 6 | 32 | 161.2699 | 0.9813 | 456.1401 | 1.5394 | 0.9813 to 1.5394 | 0 | 0.981286 to 1.436886 | none |
| 7 | 32 | 143.6751 | 0.9039 | 406.3747 | 1.4369 | 0.9039 to 1.4369 | 0 | 1.183455 to 1.436886 | none |
| 8 | 40.31747 | 181.0193 | 1.1835 | 574.7006 | 1.7772 | 1.1835 to 1.7772 | 0 | 1.183455 to 1.699264 | none |
| 9 | 35.91879 | 181.0193 | 1.1217 | 512 | 1.6993 | 1.1217 to 1.6993 | 0 | 1.121701 to 1.610302 | none |
| 10 | 35.91879 | 161.2699 | 1.0562 | 512 | 1.6103 | 1.0562 to 1.6103 | 0 | 1.056180 to 1.515525 | none |
| 11 | 32 | 161.2699 | 0.9813 | 456.1401 | 1.5155 | 0.9813 to 1.5155 | 0 | 0.981260 to 1.437224 | none |
| 12 | 32 | 143.6751 | 0.9301 | 406.3747 | 1.4372 | 0.9301 to 1.4372 | 0 | 0.930117 to 1.322813 | none |
| 13 | 28.50876 | 143.6751 | 0.8442 | 362.0387 | 1.3228 | 0.8442 to 1.3228 | 0 | 0.844185 to 1.201474 | none |
| 14 | 25.39842 | 128 | 0.7531 | 322.5398 | 1.2015 | 0.7531 to 1.2015 | 0 | 0.753082 to 1.074877 | none |
| 15 | 22.62742 | 114.035 | 0.6566 | 287.3503 | 1.0749 | 0.6566 to 1.0749 | 0 | 1.006472 to 1.074877 | none |
| 16 | 32 | 161.2699 | 1.0065 | 456.1401 | 1.5176 | 1.0065 to 1.5176 | 0 | 1.006472 to 1.410417 | none |
| 17 | 32 | 143.6751 | 0.9305 | 406.3747 | 1.4104 | 0.9305 to 1.4104 | 0 | 0.930464 to 1.294046 | none |
| 18 | 28.50876 | 143.6751 | 0.8464 | 362.0387 | 1.2940 | 0.8464 to 1.2940 | 0 | 0.846367 to 1.169553 | none |
| 19 | 25.39842 | 128 | 0.7546 | 322.5398 | 1.1696 | 0.7546 to 1.1696 | 0 | 0.754570 to 1.071029 | none |
| 20 | 22.62742 | 114.035 | 0.6868 | 287.3503 | 1.0710 | 0.6868 to 1.0710 | 0 | 0.686758 to 0.931265 | none |
| 21 | 20.15874 | 101.5937 | 0.5865 | 256 | 0.9313 | 0.5865 to 0.9313 | 0 | 0.586531 to 0.784585 | none |
| 22 | 16 | 80.63495 | 0.4750 | 203.1873 | 0.7846 | 0.4750 to 0.7846 | 0 | 0.475002 to 0.624758 | none |
| 23 | 12.69921 | 57.01752 | 0.3605 | 161.2699 | 0.6248 | 0.3605 to 0.6248 | 0 | none | 0.624758 to 0.785203 |
| 24 | 25.39842 | 128 | 0.7852 | 322.5398 | 1.1669 | 0.7852 to 1.1669 | 0 | 0.785203 to 1.031735 | none |
| 25 | 22.62742 | 114.035 | 0.6890 | 287.3503 | 1.0317 | 0.6890 to 1.0317 | 0 | 0.689024 to 0.889286 | none |
| 26 | 20.15874 | 90.50967 | 0.5856 | 228.0701 | 0.8893 | 0.5856 to 0.8893 | 0 | 0.585591 to 0.736398 | none |
| 27 | 16 | 71.83757 | 0.4758 | 203.1873 | 0.7364 | 0.4758 to 0.7364 | 0 | 0.475784 to 0.618136 | none |
| 28 | 12.69921 | 64 | 0.3920 | 161.2699 | 0.6181 | 0.3920 to 0.6181 | 0 | 0.391974 to 0.443706 | none |
| 29 | 8.979696 | 40.31747 | 0.2706 | 114.035 | 0.4437 | 0.2706 to 0.4437 | 5 | none | 0.249001 to 0.270560 |
| 30 | 8 | 22.62742 | 0.1393 | 57.01752 | 0.2490 | 0.1393 to 0.2490 | 19 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, typical resistors, −40 °C, 3.63 V

Record [`20261227-101118-8ae537e`](records/20261227-101118-8ae537e.md), 1472 points, 1642 s on the fleet.

- Top frequency on a lock range: **2.1934 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.8110 GHz**, at load code 21.
- Gaps: 3.
  - From 0.4837 GHz (code 29) up to 0.5591 GHz (code 23): 75.4296 MHz that no code reaches on a lock range.
  - From 0.6499 GHz (code 28) up to 0.6932 GHz (code 22): 43.2790 MHz that no code reaches on a lock range.
  - From 0.7622 GHz (code 27) up to 0.8110 GHz (code 21): 48.7488 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 1098 points pass the provisional crossing and amplitude rule. The top is 2.1934 GHz at code 0 and 724 µA (the top-frequency bench: 2.1885 GHz at 813 µA). The minima lie between 181 µA (codes 0, 3 and 8) and 203 µA (codes 1 and 2), the maxima lie between 14.3 µA (code 23) and 724 µA (codes 0 to 2). Codes 4 to 7 and 9 to 29 have no minimum inside the grid. Codes 15, 20 to 22, 25, 27 and 29 have no maximum inside the grid. The spans break 3 times, so the lowest frequency reached without a gap from the top is 0.8110 GHz, at code 21 and 35.9 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 14.92 % under it. The 516 points outside the ratings are codes 4 to 7 and 9 to 30, from 8 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.79 mV; the take-off tail devices' junctions are forward-biased by up to 0.582 mV; the take-off pair's drains, the `clk` outputs, reach 3.6449 V, 0.0149 V above the 3.63 V supply, and their |Vds| reaches 3.6403 V; the worst excursions: xr3_vsub 3.6448 V, xr4_vsub 3.6449 V; counting them, the lowest frequency reached without a gap from the top is 0.3065 GHz, at code 29 and 50.8 µA.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 45.25483 | 181.0193 | 1.4175 | 724.0773 | 2.1934 | 1.4175 to 2.1934 | 0 | 1.417543 to 2.133662 | none |
| 1 | 40.31747 | 203.1873 | 1.3714 | 724.0773 | 2.1337 | 1.3714 to 2.1337 | 0 | 1.371410 to 2.067766 | none |
| 2 | 40.31747 | 203.1873 | 1.3204 | 724.0773 | 2.0678 | 1.3204 to 2.0678 | 0 | 1.320436 to 1.999451 | none |
| 3 | 40.31747 | 181.0193 | 1.2641 | 645.0796 | 1.9995 | 1.2641 to 1.9995 | 0 | 1.264089 to 1.941596 | none |
| 4 | 40.31747 | -- | -- | 645.0796 | 1.9416 | 1.2335 to 1.9416 | 4 | 1.233524 to 1.320957, 1.329332 to 1.857437 | none |
| 5 | 35.91879 | -- | -- | 574.7006 | 1.8574 | 1.1858 to 1.3210, 1.3293 to 1.8574 | 7 | 1.185818 to 1.263749, 1.289256 to 1.320957, 1.329332 to 1.766439 | none |
| 6 | 35.91879 | -- | -- | 574.7006 | 1.7664 | 1.1356 to 1.2637, 1.2893 to 1.7664 | 9 | 1.135555 to 1.192642, 1.332342 to 1.663803 | 1.263749 to 1.289256 |
| 7 | 32 | -- | -- | 512 | 1.6638 | 1.0685 to 1.1926, 1.3323 to 1.6638 | 11 | 1.332342 to 1.663803 | 1.192642 to 1.282886 |
| 8 | 40.31747 | 181.0193 | 1.2829 | 645.0796 | 2.0093 | 1.2829 to 2.0093 | 0 | 1.282886 to 1.930076 | none |
| 9 | 40.31747 | -- | -- | 645.0796 | 1.9301 | 1.2345 to 1.9301 | 4 | 1.234550 to 1.329046, 1.336491 to 1.843905 | none |
| 10 | 35.91879 | -- | -- | 574.7006 | 1.8439 | 1.1866 to 1.3290, 1.3365 to 1.8439 | 7 | 1.186566 to 1.261811, 1.296772 to 1.329046, 1.336491 to 1.745268 | none |
| 11 | 35.91879 | -- | -- | 574.7006 | 1.7453 | 1.1359 to 1.2618, 1.2968 to 1.7453 | 9 | 1.135902 to 1.212954, 1.350300 to 1.663889 | 1.261811 to 1.296772 |
| 12 | 32 | -- | -- | 512 | 1.6639 | 1.0933 to 1.2130, 1.3503 to 1.6639 | 11 | 1.093260 to 1.139362, 1.350300 to 1.544297 | 1.212954 to 1.307991 |
| 13 | 32 | -- | -- | 456.1401 | 1.5443 | 1.0338 to 1.1394, 1.3080 to 1.5443 | 13 | 1.033830 to 1.058182, 1.344403 to 1.412188 | 1.139362 to 1.307991 |
| 14 | 28.50876 | -- | -- | 406.3747 | 1.4122 | 0.9503 to 1.0582, 1.3444 to 1.4122 | 15 | 0.950331 to 0.959518 | 1.058182 to 1.199005, 1.237640 to 1.344403 |
| 15 | 25.39842 | -- | -- | -- | -- | 0.8684 to 0.9595, 1.1990 to 1.2376 | 20 | 1.199005 to 1.237640 | 0.959518 to 1.149309, 1.284160 to 1.317672 |
| 16 | 35.91879 | -- | -- | 574.7006 | 1.7485 | 1.1493 to 1.2842, 1.3177 to 1.7485 | 8 | 1.149309 to 1.223617, 1.358550 to 1.637659 | 1.284160 to 1.317672 |
| 17 | 32 | -- | -- | 512 | 1.6377 | 1.0950 to 1.2236, 1.3586 to 1.6377 | 11 | 1.094971 to 1.139121, 1.358550 to 1.513058 | 1.223617 to 1.314694 |
| 18 | 28.50876 | -- | -- | 456.1401 | 1.5131 | 1.0351 to 1.1391, 1.3147 to 1.5131 | 13 | 1.035089 to 1.057576, 1.314694 to 1.375554 | 1.139121 to 1.303496 |
| 19 | 28.50876 | -- | -- | 406.3747 | 1.3756 | 0.9668 to 1.0576, 1.3035 to 1.3756 | 16 | 0.966766 to 0.996662 | 1.057576 to 1.194749, 1.227091 to 1.303496 |
| 20 | 25.39842 | -- | -- | -- | -- | 0.9051 to 0.9967, 1.1947 to 1.2271 | 22 | none | 0.883028 to 0.905084, 0.996662 to 1.194749 |
| 21 | 22.62742 | -- | -- | -- | -- | 0.8110 to 0.8830 | 32 | none | 0.755212 to 0.810957 |
| 22 | 17.95939 | -- | -- | -- | -- | 0.6932 to 0.7552 | 34 | none | 0.604241 to 0.693163 |
| 23 | 12.69921 | -- | -- | 14.25438 | 0.6042 | 0.5591 to 0.6042 | 37 | none | 0.604241 to 0.985402, 1.092099 to 1.293682 |
| 24 | 28.50876 | -- | -- | 406.3747 | 1.3695 | 0.9854 to 1.0921, 1.2937 to 1.3695 | 15 | 0.985402 to 0.998634 | 1.092099 to 1.293682 |
| 25 | 25.39842 | -- | -- | -- | -- | 0.9076 to 0.9986 | 30 | none | 0.884546 to 0.907565 |
| 26 | 20.15874 | -- | -- | 22.62742 | 0.8845 | 0.8128 to 0.8845 | 32 | none | 0.762209 to 0.812848 |
| 27 | 17.95939 | -- | -- | -- | -- | 0.6941 to 0.7622 | 34 | none | 0.649884 to 0.694097 |
| 28 | 14.25438 | -- | -- | 16 | 0.6499 | 0.6020 to 0.6499 | 36 | none | 0.483706 to 0.601994 |
| 29 | 10.07937 | -- | -- | -- | -- | 0.4482 to 0.4837 | 40 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 46 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ff transistors, typical resistors, 125 °C, 3.30 V

Record [`20261227-102038-8ae537e`](records/20261227-102038-8ae537e.md), 1472 points, 1342 s on the fleet.

- Top frequency on a lock range: **2.6883 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1718 GHz**, at load code 30.
- Gaps: none. Every frequency from the top down to the lowest above lies on some code's lock range.
- Contains 2.578125 GHz: yes; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 983 points pass the provisional crossing and amplitude rule. The top is 2.6883 GHz at code 0 and 2048 µA, the grid's last current, where the frequency had not stopped rising (the top-frequency bench: 2.6883 GHz at 2048 µA). The minima lie between 16 µA (code 30) and 161 µA (codes 0 to 2), the maxima lie between 57 µA (code 30) and 1625 µA (code 7). Codes 0, 1, 3, 4 and 8 have no maximum inside the grid. There is no gap: the codes' spans meet down to 0.1718 GHz, at code 30 and 16 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is inside the interval. No oscillating point is outside the ratings.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 80.63495 | 161.2699 | 1.8006 | -- | -- | 1.8006 to 2.6883 | 0 | 1.800586 to 2.621857 | none |
| 1 | 80.63495 | 161.2699 | 1.7511 | -- | -- | 1.7511 to 2.6219 | 0 | 1.751136 to 2.550910 | none |
| 2 | 71.83757 | 161.2699 | 1.6980 | 80.63495 | 1.7809 | 1.6980 to 2.5509 | 0 | 1.697996 to 2.475205 | none |
| 3 | 71.83757 | 143.6751 | 1.6396 | -- | -- | 1.6396 to 2.4752 | 0 | 1.639574 to 2.415440 | none |
| 4 | 71.83757 | 143.6751 | 1.5957 | -- | -- | 1.5957 to 2.4154 | 0 | 1.595705 to 2.329796 | none |
| 5 | 64 | 143.6751 | 1.5286 | 71.83757 | 1.6205 | 1.5286 to 2.3298 | 0 | 1.528634 to 2.237177 | none |
| 6 | 64 | 143.6751 | 1.4561 | 645.0796 | 2.2314 | 1.4561 to 2.2372 | 0 | 1.456091 to 2.136685 | none |
| 7 | 57.01752 | 128 | 1.3772 | 1625.499 | 2.1367 | 1.3772 to 2.1367 | 0 | 1.603060 to 2.136685 | none |
| 8 | 71.83757 | 143.6751 | 1.6031 | -- | -- | 1.6031 to 2.4146 | 0 | 1.603060 to 2.327619 | none |
| 9 | 64 | 143.6751 | 1.5372 | 645.0796 | 2.3210 | 1.5372 to 2.3276 | 0 | 1.537231 to 2.233021 | none |
| 10 | 64 | 143.6751 | 1.4662 | 645.0796 | 2.2315 | 1.4662 to 2.2330 | 0 | 1.466161 to 2.135276 | none |
| 11 | 57.01752 | 128 | 1.3883 | 574.7006 | 2.1353 | 1.3883 to 2.1353 | 0 | 1.388301 to 2.056633 | none |
| 12 | 57.01752 | 128 | 1.3292 | 512 | 2.0566 | 1.3292 to 2.0566 | 0 | 1.329183 to 1.944093 | none |
| 13 | 50.79683 | 128 | 1.2390 | 512 | 1.9441 | 1.2390 to 1.9441 | 0 | 1.239003 to 1.820923 | none |
| 14 | 45.25483 | 114.035 | 1.1391 | 456.1401 | 1.8209 | 1.1391 to 1.8209 | 0 | 1.139125 to 1.685903 | none |
| 15 | 40.31747 | 101.5937 | 1.0316 | 406.3747 | 1.6859 | 1.0316 to 1.6859 | 0 | 1.344082 to 1.685903 | none |
| 16 | 57.01752 | 128 | 1.3441 | 512 | 2.0556 | 1.3441 to 2.0556 | 0 | 1.344082 to 1.938871 | none |
| 17 | 50.79683 | 128 | 1.2561 | 456.1401 | 1.9389 | 1.2561 to 1.9389 | 0 | 1.256065 to 1.812131 | none |
| 18 | 45.25483 | 114.035 | 1.1579 | 456.1401 | 1.8121 | 1.1579 to 1.8121 | 0 | 1.157914 to 1.673340 | none |
| 19 | 40.31747 | 101.5937 | 1.0524 | 406.3747 | 1.6733 | 1.0524 to 1.6733 | 0 | 1.052414 to 1.560311 | none |
| 20 | 35.91879 | 101.5937 | 0.9725 | 362.0387 | 1.5603 | 0.9725 to 1.5603 | 0 | 0.972492 to 1.398565 | none |
| 21 | 32 | 90.50967 | 0.8498 | 322.5398 | 1.3986 | 0.8498 to 1.3986 | 0 | 0.849804 to 1.227929 | none |
| 22 | 25.39842 | 71.83757 | 0.7162 | 256 | 1.2279 | 0.7162 to 1.2279 | 0 | 0.716194 to 1.041372 | none |
| 23 | 20.15874 | 57.01752 | 0.5736 | 203.1873 | 1.0414 | 0.5736 to 1.0414 | 0 | 0.997439 to 1.041372 | none |
| 24 | 35.91879 | 101.5937 | 0.9974 | 362.0387 | 1.5452 | 0.9974 to 1.5452 | 0 | 0.997439 to 1.382465 | none |
| 25 | 32 | 90.50967 | 0.8764 | 287.3503 | 1.3825 | 0.8764 to 1.3825 | 0 | 0.876439 to 1.207155 | none |
| 26 | 28.50876 | 71.83757 | 0.7447 | 256 | 1.2072 | 0.7447 to 1.2072 | 0 | 0.744687 to 1.019050 | none |
| 27 | 20.15874 | 57.01752 | 0.6030 | 203.1873 | 1.0190 | 0.6030 to 1.0190 | 0 | 0.603029 to 0.864068 | none |
| 28 | 17.95939 | 50.79683 | 0.4971 | 161.2699 | 0.8641 | 0.4971 to 0.8641 | 0 | 0.497076 to 0.641821 | none |
| 29 | 11.31371 | 32 | 0.3378 | 114.035 | 0.6418 | 0.3378 to 0.6418 | 0 | 0.337817 to 0.379720 | none |
| 30 | 8 | 16 | 0.1718 | 57.01752 | 0.3797 | 0.1718 to 0.3797 | 0 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, typical resistors, 125 °C, 2.97 V

Record [`20261227-103020-8ae537e`](records/20261227-103020-8ae537e.md), 1472 points, 1513 s on the fleet.

- Top frequency on a lock range: **1.3292 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1690 GHz**, at load code 29.
- Gaps: 1.
  - From 0.1514 GHz (code 30) up to 0.1690 GHz (code 29): 17.6196 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1082 points pass the provisional crossing and amplitude rule. The top is 1.3292 GHz at code 0 and 456 µA (the top-frequency bench: 1.3272 GHz at 512 µA). The minima lie between 11.3 µA (code 30) and 181 µA (code 0), the maxima lie between 28.5 µA (code 24) and 456 µA (code 0). The spans break once, so the lowest frequency reached without a gap from the top is 0.1690 GHz, at code 29 and 25.4 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 48.44 % under it. The 15 points outside the ratings are codes 29 and 30, from 323 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.691 mV; the take-off tail devices' junctions are forward-biased by up to 0.352 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 64 | 181.0193 | 1.0708 | 456.1401 | 1.3292 | 1.0708 to 1.3292 | 0 | 1.070773 to 1.276759 | none |
| 1 | 57.01752 | 161.2699 | 1.0217 | 406.3747 | 1.2768 | 1.0217 to 1.2768 | 0 | 1.021747 to 1.220900 | none |
| 2 | 57.01752 | 161.2699 | 0.9677 | 362.0387 | 1.2209 | 0.9677 to 1.2209 | 0 | 0.967744 to 1.162926 | none |
| 3 | 50.79683 | 161.2699 | 0.9143 | 362.0387 | 1.1629 | 0.9143 to 1.1629 | 0 | 0.914287 to 1.118272 | none |
| 4 | 50.79683 | 143.6751 | 0.8732 | 322.5398 | 1.1183 | 0.8732 to 1.1183 | 0 | 0.873158 to 1.055442 | none |
| 5 | 45.25483 | 143.6751 | 0.8145 | 322.5398 | 1.0554 | 0.8145 to 1.0554 | 0 | 0.814538 to 0.991259 | none |
| 6 | 40.31747 | 128 | 0.7511 | 287.3503 | 0.9913 | 0.7511 to 0.9913 | 0 | 0.751079 to 0.924025 | none |
| 7 | 40.31747 | 114.035 | 0.6868 | 256 | 0.9240 | 0.6868 to 0.9240 | 0 | 0.915513 to 0.924025 | none |
| 8 | 50.79683 | 143.6751 | 0.9155 | 322.5398 | 1.1466 | 0.9155 to 1.1466 | 0 | 0.915513 to 1.085399 | none |
| 9 | 45.25483 | 143.6751 | 0.8562 | 322.5398 | 1.0854 | 0.8562 to 1.0854 | 0 | 0.856190 to 1.021157 | none |
| 10 | 45.25483 | 128 | 0.7968 | 287.3503 | 1.0212 | 0.7968 to 1.0212 | 0 | 0.796769 to 0.953115 | none |
| 11 | 40.31747 | 128 | 0.7346 | 256 | 0.9531 | 0.7346 to 0.9531 | 0 | 0.734588 to 0.903319 | none |
| 12 | 35.91879 | 114.035 | 0.6878 | 256 | 0.9033 | 0.6878 to 0.9033 | 0 | 0.687846 to 0.832656 | none |
| 13 | 32 | 101.5937 | 0.6208 | 228.0701 | 0.8327 | 0.6208 to 0.8327 | 0 | 0.620771 to 0.759224 | none |
| 14 | 28.50876 | 90.50967 | 0.5510 | 203.1873 | 0.7592 | 0.5510 to 0.7592 | 0 | 0.551020 to 0.682731 | none |
| 15 | 25.39842 | 80.63495 | 0.4796 | 181.0193 | 0.6827 | 0.4796 to 0.6827 | 0 | none | 0.682731 to 0.737966 |
| 16 | 40.31747 | 114.035 | 0.7380 | 256 | 0.9348 | 0.7380 to 0.9348 | 0 | 0.737966 to 0.863838 | none |
| 17 | 35.91879 | 114.035 | 0.6715 | 228.0701 | 0.8638 | 0.6715 to 0.8638 | 0 | 0.671529 to 0.790320 | none |
| 18 | 32 | 101.5937 | 0.6030 | 203.1873 | 0.7903 | 0.6030 to 0.7903 | 0 | 0.603046 to 0.715119 | none |
| 19 | 28.50876 | 90.50967 | 0.5333 | 181.0193 | 0.7151 | 0.5333 to 0.7151 | 0 | 0.533330 to 0.656757 | none |
| 20 | 25.39842 | 80.63495 | 0.4822 | 181.0193 | 0.6568 | 0.4822 to 0.6568 | 0 | 0.482170 to 0.576827 | none |
| 21 | 20.15874 | 64 | 0.4060 | 143.6751 | 0.5768 | 0.4060 to 0.5768 | 0 | 0.406030 to 0.489959 | none |
| 22 | 16 | 50.79683 | 0.3295 | 128 | 0.4900 | 0.3295 to 0.4900 | 0 | 0.329485 to 0.399593 | none |
| 23 | 11.31371 | 40.31747 | 0.2522 | 90.50967 | 0.3996 | 0.2522 to 0.3996 | 0 | none | 0.399593 to 0.535690 |
| 24 | 25.39842 | 80.63495 | 0.5357 | 28.50876 | 0.6930 | 0.5357 to 0.6930 | 0 | 0.535690 to 0.611280 | none |
| 25 | 22.62742 | 71.83757 | 0.4604 | 161.2699 | 0.6113 | 0.4604 to 0.6113 | 0 | 0.460426 to 0.527776 | none |
| 26 | 17.95939 | 57.01752 | 0.3847 | 128 | 0.5278 | 0.3847 to 0.5278 | 0 | 0.384712 to 0.438559 | none |
| 27 | 14.25438 | 45.25483 | 0.3056 | 101.5937 | 0.4386 | 0.3056 to 0.4386 | 0 | 0.305573 to 0.368660 | none |
| 28 | 11.31371 | 35.91879 | 0.2500 | 90.50967 | 0.3687 | 0.2500 to 0.3687 | 0 | 0.249977 to 0.267474 | none |
| 29 | 8 | 25.39842 | 0.1690 | 57.01752 | 0.2675 | 0.1690 to 0.2675 | 1 | none | 0.151382 to 0.169002 |
| 30 | 8 | 11.31371 | 0.0848 | 32 | 0.1514 | 0.0848 to 0.1514 | 14 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, typical resistors, 25 °C, 2.97 V

Record [`20261227-103244-8ae537e`](records/20261227-103244-8ae537e.md), 1472 points, 1461 s on the fleet.

- Top frequency on a lock range: **1.5272 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2001 GHz**, at load code 29.
- Gaps: 1.
  - From 0.1738 GHz (code 30) up to 0.2001 GHz (code 29): 26.2805 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1106 points pass the provisional crossing and amplitude rule. The top is 1.5272 GHz at code 0 and 512 µA (the top-frequency bench: 1.5272 GHz at 512 µA). The minima lie between 14.3 µA (code 30) and 181 µA (codes 0 to 2), the maxima lie between 12.7 µA (code 28) and 512 µA (code 0). The spans break once, so the lowest frequency reached without a gap from the top is 0.2001 GHz, at code 29 and 32 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 40.76 % under it. The 27 points outside the ratings are codes 28 to 30, from 161 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.5 mV; the take-off tail devices' junctions are forward-biased by up to 0.504 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 50.79683 | 181.0193 | 1.1635 | 512 | 1.5272 | 1.1635 to 1.5272 | 0 | 1.163462 to 1.468645 | none |
| 1 | 50.79683 | 181.0193 | 1.1092 | 456.1401 | 1.4686 | 1.1092 to 1.4686 | 0 | 1.109213 to 1.404404 | none |
| 2 | 45.25483 | 181.0193 | 1.0533 | 406.3747 | 1.4044 | 1.0533 to 1.4044 | 0 | 1.053268 to 1.337592 | none |
| 3 | 45.25483 | 161.2699 | 0.9950 | 406.3747 | 1.3376 | 0.9950 to 1.3376 | 0 | 0.995009 to 1.285523 | none |
| 4 | 40.31747 | 161.2699 | 0.9512 | 362.0387 | 1.2855 | 0.9512 to 1.2855 | 0 | 0.951151 to 1.211303 | none |
| 5 | 40.31747 | 143.6751 | 0.8886 | 362.0387 | 1.2113 | 0.8886 to 1.2113 | 0 | 0.888608 to 1.133901 | none |
| 6 | 35.91879 | 143.6751 | 0.8173 | 322.5398 | 1.1339 | 0.8173 to 1.1339 | 0 | 0.817314 to 1.052080 | none |
| 7 | 32 | 128 | 0.7448 | 287.3503 | 1.0521 | 0.7448 to 1.0521 | 0 | 1.007035 to 1.052080 | none |
| 8 | 45.25483 | 161.2699 | 1.0070 | 406.3747 | 1.3327 | 1.0070 to 1.3327 | 0 | 1.007035 to 1.260612 | none |
| 9 | 40.31747 | 161.2699 | 0.9436 | 362.0387 | 1.2606 | 0.9436 to 1.2606 | 0 | 0.943619 to 1.182796 | none |
| 10 | 40.31747 | 143.6751 | 0.8787 | 322.5398 | 1.1828 | 0.8787 to 1.1828 | 0 | 0.878658 to 1.102516 | none |
| 11 | 35.91879 | 143.6751 | 0.8104 | 322.5398 | 1.1025 | 0.8104 to 1.1025 | 0 | 0.810427 to 1.043503 | none |
| 12 | 32 | 128 | 0.7595 | 287.3503 | 1.0435 | 0.7595 to 1.0435 | 0 | 0.759510 to 0.957240 | none |
| 13 | 32 | 114.035 | 0.6848 | 256 | 0.9572 | 0.6848 to 0.9572 | 0 | 0.684833 to 0.867456 | none |
| 14 | 25.39842 | 101.5937 | 0.6063 | 228.0701 | 0.8675 | 0.6063 to 0.8675 | 0 | 0.606264 to 0.773585 | none |
| 15 | 22.62742 | 90.50967 | 0.5248 | 203.1873 | 0.7736 | 0.5248 to 0.7736 | 0 | none | 0.773585 to 0.826120 |
| 16 | 35.91879 | 143.6751 | 0.8261 | 322.5398 | 1.0939 | 0.8261 to 1.0939 | 0 | 0.826120 to 1.010184 | none |
| 17 | 32 | 128 | 0.7522 | 287.3503 | 1.0102 | 0.7522 to 1.0102 | 0 | 0.752175 to 0.922330 | none |
| 18 | 28.50876 | 114.035 | 0.6761 | 256 | 0.9223 | 0.6761 to 0.9223 | 0 | 0.676052 to 0.830132 | none |
| 19 | 25.39842 | 101.5937 | 0.5972 | 228.0701 | 0.8301 | 0.5972 to 0.8301 | 0 | 0.597151 to 0.761615 | none |
| 20 | 22.62742 | 90.50967 | 0.5411 | 203.1873 | 0.7616 | 0.5411 to 0.7616 | 0 | 0.541144 to 0.661153 | none |
| 21 | 20.15874 | 71.83757 | 0.4587 | 161.2699 | 0.6612 | 0.4587 to 0.6612 | 0 | 0.458671 to 0.557225 | none |
| 22 | 16 | 64 | 0.3715 | 143.6751 | 0.5572 | 0.3715 to 0.5572 | 0 | 0.371524 to 0.445280 | none |
| 23 | 11.31371 | 45.25483 | 0.2789 | 101.5937 | 0.4453 | 0.2789 to 0.4453 | 0 | none | 0.445280 to 0.615036 |
| 24 | 25.39842 | 101.5937 | 0.6150 | 228.0701 | 0.8185 | 0.6150 to 0.8277 | 0 | 0.615036 to 0.748803 | none |
| 25 | 22.62742 | 90.50967 | 0.5344 | 181.0193 | 0.7234 | 0.5344 to 0.7488 | 0 | 0.534429 to 0.643059 | none |
| 26 | 17.95939 | 71.83757 | 0.4457 | 20.15874 | 0.6431 | 0.4457 to 0.6431 | 0 | 0.445688 to 0.534732 | none |
| 27 | 14.25438 | 57.01752 | 0.3562 | 16 | 0.5347 | 0.3562 to 0.5347 | 0 | 0.356237 to 0.459646 | none |
| 28 | 11.31371 | 45.25483 | 0.2936 | 12.69921 | 0.4596 | 0.2936 to 0.4596 | 1 | 0.293623 to 0.327717 | none |
| 29 | 8 | 32 | 0.2001 | 71.83757 | 0.3105 | 0.2001 to 0.3277 | 6 | none | 0.173785 to 0.200066 |
| 30 | 8 | 14.25438 | 0.1017 | 35.91879 | 0.1738 | 0.1017 to 0.1738 | 20 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, typical resistors, 25 °C, 3.30 V

Record [`20261227-103315-8ae537e`](records/20261227-103315-8ae537e.md), 1472 points, 1953 s on the fleet.

- Top frequency on a lock range: **1.7767 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2330 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2170 GHz (code 30) up to 0.2330 GHz (code 29): 16.0313 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1081 points pass the provisional crossing and amplitude rule. The top is 1.7767 GHz at code 0 and 575 µA (the top-frequency bench: 1.7764 GHz at 645 µA). The minima lie between 18 µA (code 30) and 203 µA (codes 0 and 1), the maxima lie between 45.3 µA (code 30) and 575 µA (codes 0 to 2). The spans break once, so the lowest frequency reached without a gap from the top is 0.2330 GHz, at code 29 and 35.9 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 31.09 % under it. The 18 points outside the ratings are codes 29 and 30, from 256 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.34 mV; the take-off tail devices' junctions are forward-biased by up to 0.483 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 203.1873 | 1.2949 | 574.7006 | 1.7767 | 1.2949 to 1.7767 | 0 | 1.294872 to 1.718064 | none |
| 1 | 50.79683 | 203.1873 | 1.2432 | 574.7006 | 1.7181 | 1.2432 to 1.7181 | 0 | 1.243196 to 1.653421 | none |
| 2 | 50.79683 | 181.0193 | 1.1880 | 574.7006 | 1.6534 | 1.1880 to 1.6534 | 0 | 1.188029 to 1.585416 | none |
| 3 | 45.25483 | 181.0193 | 1.1262 | 512 | 1.5854 | 1.1262 to 1.5854 | 0 | 1.126165 to 1.528865 | none |
| 4 | 45.25483 | 181.0193 | 1.0812 | 512 | 1.5289 | 1.0812 to 1.5289 | 0 | 1.081235 to 1.450697 | none |
| 5 | 45.25483 | 161.2699 | 1.0142 | 456.1401 | 1.4507 | 1.0142 to 1.4507 | 0 | 1.014237 to 1.365243 | none |
| 6 | 40.31747 | 161.2699 | 0.9394 | 406.3747 | 1.3652 | 0.9394 to 1.3652 | 0 | 0.939357 to 1.272083 | none |
| 7 | 35.91879 | 143.6751 | 0.8611 | 362.0387 | 1.2721 | 0.8611 to 1.2721 | 0 | 1.137176 to 1.272083 | none |
| 8 | 45.25483 | 181.0193 | 1.1372 | 512 | 1.5806 | 1.1372 to 1.5806 | 0 | 1.137176 to 1.503544 | none |
| 9 | 45.25483 | 181.0193 | 1.0734 | 456.1401 | 1.5035 | 1.0734 to 1.5035 | 0 | 1.073389 to 1.419104 | none |
| 10 | 40.31747 | 161.2699 | 1.0041 | 456.1401 | 1.4191 | 1.0041 to 1.4191 | 0 | 1.004141 to 1.331284 | none |
| 11 | 40.31747 | 161.2699 | 0.9309 | 406.3747 | 1.3313 | 0.9309 to 1.3313 | 0 | 0.930926 to 1.260333 | none |
| 12 | 35.91879 | 143.6751 | 0.8755 | 362.0387 | 1.2603 | 0.8755 to 1.2603 | 0 | 0.875458 to 1.160113 | none |
| 13 | 32 | 128 | 0.7941 | 322.5398 | 1.1601 | 0.7941 to 1.1601 | 0 | 0.794057 to 1.055487 | none |
| 14 | 28.50876 | 114.035 | 0.7068 | 287.3503 | 1.0555 | 0.7068 to 1.0555 | 0 | 0.706783 to 0.947214 | none |
| 15 | 25.39842 | 101.5937 | 0.6133 | 256 | 0.9472 | 0.6133 to 0.9472 | 0 | 0.946384 to 0.947214 | none |
| 16 | 40.31747 | 161.2699 | 0.9464 | 406.3747 | 1.3189 | 0.9464 to 1.3189 | 0 | 0.946384 to 1.223032 | none |
| 17 | 35.91879 | 143.6751 | 0.8666 | 362.0387 | 1.2230 | 0.8666 to 1.2230 | 0 | 0.866630 to 1.121264 | none |
| 18 | 32 | 128 | 0.7833 | 322.5398 | 1.1213 | 0.7833 to 1.1213 | 0 | 0.783298 to 1.013823 | none |
| 19 | 28.50876 | 114.035 | 0.6948 | 287.3503 | 1.0138 | 0.6948 to 1.0138 | 0 | 0.694757 to 0.929560 | none |
| 20 | 25.39842 | 101.5937 | 0.6309 | 256 | 0.9296 | 0.6309 to 0.9296 | 0 | 0.630867 to 0.810499 | none |
| 21 | 22.62742 | 90.50967 | 0.5342 | 228.0701 | 0.8105 | 0.5342 to 0.8105 | 0 | 0.534248 to 0.687528 | none |
| 22 | 17.95939 | 71.83757 | 0.4326 | 181.0193 | 0.6875 | 0.4326 to 0.6875 | 0 | 0.432605 to 0.553633 | none |
| 23 | 12.69921 | 50.79683 | 0.3293 | 143.6751 | 0.5536 | 0.3293 to 0.5536 | 0 | none | 0.553633 to 0.713780 |
| 24 | 28.50876 | 114.035 | 0.7138 | 287.3503 | 0.9960 | 0.7138 to 0.9960 | 0 | 0.713780 to 0.879919 | none |
| 25 | 25.39842 | 101.5937 | 0.6205 | 256 | 0.8799 | 0.6205 to 0.8799 | 0 | 0.620501 to 0.762140 | none |
| 26 | 20.15874 | 80.63495 | 0.5230 | 203.1873 | 0.7621 | 0.5230 to 0.7621 | 0 | 0.522987 to 0.634244 | none |
| 27 | 16 | 64 | 0.4197 | 161.2699 | 0.6342 | 0.4197 to 0.6342 | 0 | 0.419690 to 0.530223 | none |
| 28 | 12.69921 | 57.01752 | 0.3460 | 128 | 0.5302 | 0.3460 to 0.5302 | 0 | 0.345968 to 0.384546 | none |
| 29 | 8.979696 | 35.91879 | 0.2330 | 90.50967 | 0.3845 | 0.2330 to 0.3845 | 2 | none | 0.216979 to 0.233011 |
| 30 | 8 | 17.95939 | 0.1185 | 45.25483 | 0.2170 | 0.1185 to 0.2170 | 16 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, typical resistors, 125 °C, 3.30 V

Record [`20261227-103338-8ae537e`](records/20261227-103338-8ae537e.md), 1472 points, 1486 s on the fleet.

- Top frequency on a lock range: **1.5577 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1973 GHz**, at load code 29.
- Gaps: 1.
  - From 0.1884 GHz (code 30) up to 0.1973 GHz (code 29): 8.8524 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1049 points pass the provisional crossing and amplitude rule. The top is 1.5577 GHz at code 0 and 575 µA (the top-frequency bench: 1.5570 GHz at 645 µA). The minima lie between 14.3 µA (code 30) and 181 µA (codes 0 to 2), the maxima lie between 40.3 µA (code 30) and 575 µA (code 0). The spans break once, so the lowest frequency reached without a gap from the top is 0.1973 GHz, at code 29 and 28.5 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 39.58 % under it. The 9 points outside the ratings are code 30, from 575 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.574 mV; the take-off tail devices' junctions are forward-biased by up to 0.265 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 71.83757 | 181.0193 | 1.2120 | 574.7006 | 1.5577 | 1.2120 to 1.5577 | 0 | 1.212029 to 1.503427 | none |
| 1 | 64 | 181.0193 | 1.1607 | 512 | 1.5034 | 1.1607 to 1.5034 | 0 | 1.160682 to 1.445731 | none |
| 2 | 64 | 181.0193 | 1.1068 | 512 | 1.4457 | 1.1068 to 1.4457 | 0 | 1.106758 to 1.384906 | none |
| 3 | 57.01752 | 161.2699 | 1.0512 | 456.1401 | 1.3849 | 1.0512 to 1.3849 | 0 | 1.051168 to 1.334924 | none |
| 4 | 57.01752 | 161.2699 | 1.0071 | 456.1401 | 1.3349 | 1.0071 to 1.3349 | 0 | 1.007115 to 1.267702 | none |
| 5 | 50.79683 | 161.2699 | 0.9441 | 406.3747 | 1.2677 | 0.9441 to 1.2677 | 0 | 0.944091 to 1.195776 | none |
| 6 | 50.79683 | 143.6751 | 0.8768 | 362.0387 | 1.1958 | 0.8768 to 1.1958 | 0 | 0.876803 to 1.119217 | none |
| 7 | 45.25483 | 128 | 0.8078 | 362.0387 | 1.1192 | 0.8078 to 1.1192 | 0 | 1.048258 to 1.119217 | none |
| 8 | 57.01752 | 161.2699 | 1.0483 | 456.1401 | 1.3652 | 1.0483 to 1.3652 | 0 | 1.048258 to 1.298223 | none |
| 9 | 50.79683 | 161.2699 | 0.9866 | 406.3747 | 1.2982 | 0.9866 to 1.2982 | 0 | 0.986581 to 1.225688 | none |
| 10 | 50.79683 | 143.6751 | 0.9236 | 362.0387 | 1.2257 | 0.9236 to 1.2257 | 0 | 0.923595 to 1.151529 | none |
| 11 | 45.25483 | 143.6751 | 0.8544 | 362.0387 | 1.1515 | 0.8544 to 1.1515 | 0 | 0.854420 to 1.091986 | none |
| 12 | 40.31747 | 128 | 0.8042 | 322.5398 | 1.0920 | 0.8042 to 1.0920 | 0 | 0.804223 to 1.010123 | none |
| 13 | 40.31747 | 114.035 | 0.7308 | 287.3503 | 1.0101 | 0.7308 to 1.0101 | 0 | 0.730778 to 0.924740 | none |
| 14 | 32 | 101.5937 | 0.6526 | 256 | 0.9247 | 0.6526 to 0.9247 | 0 | 0.652602 to 0.836287 | none |
| 15 | 28.50876 | 90.50967 | 0.5694 | 228.0701 | 0.8363 | 0.5694 to 0.8363 | 0 | none | 0.836287 to 0.854434 |
| 16 | 45.25483 | 143.6751 | 0.8544 | 322.5398 | 1.1239 | 0.8544 to 1.1239 | 0 | 0.854434 to 1.042413 | none |
| 17 | 40.31747 | 128 | 0.7813 | 322.5398 | 1.0424 | 0.7813 to 1.0424 | 0 | 0.781266 to 0.958554 | none |
| 18 | 35.91879 | 114.035 | 0.7051 | 287.3503 | 0.9586 | 0.7051 to 0.9586 | 0 | 0.705126 to 0.870469 | none |
| 19 | 32 | 101.5937 | 0.6253 | 256 | 0.8705 | 0.6253 to 0.8705 | 0 | 0.625258 to 0.800450 | none |
| 20 | 28.50876 | 90.50967 | 0.5662 | 228.0701 | 0.8005 | 0.5662 to 0.8005 | 0 | 0.566247 to 0.703599 | none |
| 21 | 22.62742 | 80.63495 | 0.4820 | 181.0193 | 0.7036 | 0.4820 to 0.7036 | 0 | 0.481951 to 0.603940 | none |
| 22 | 17.95939 | 64 | 0.3919 | 161.2699 | 0.6039 | 0.3919 to 0.6039 | 0 | 0.391910 to 0.495691 | none |
| 23 | 14.25438 | 45.25483 | 0.2996 | 128 | 0.4957 | 0.2996 to 0.4957 | 0 | none | 0.495691 to 0.625502 |
| 24 | 32 | 101.5937 | 0.6255 | 228.0701 | 0.8370 | 0.6255 to 0.8370 | 0 | 0.625502 to 0.742483 | none |
| 25 | 25.39842 | 80.63495 | 0.5418 | 203.1873 | 0.7425 | 0.5418 to 0.7425 | 0 | 0.541787 to 0.641602 | none |
| 26 | 20.15874 | 71.83757 | 0.4526 | 181.0193 | 0.6416 | 0.4526 to 0.6416 | 0 | 0.452642 to 0.536991 | none |
| 27 | 16 | 57.01752 | 0.3615 | 143.6751 | 0.5370 | 0.3615 to 0.5370 | 0 | 0.361534 to 0.451237 | none |
| 28 | 12.69921 | 45.25483 | 0.2941 | 114.035 | 0.4512 | 0.2941 to 0.4512 | 0 | 0.294095 to 0.328436 | none |
| 29 | 8 | 28.50876 | 0.1973 | 80.63495 | 0.3284 | 0.1973 to 0.3284 | 0 | none | 0.188425 to 0.197278 |
| 30 | 8 | 14.25438 | 0.0996 | 40.31747 | 0.1884 | 0.0996 to 0.1884 | 9 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, typical resistors, 125 °C, 3.63 V

Record [`20261227-103923-8ae537e`](records/20261227-103923-8ae537e.md), 1472 points, 1383 s on the fleet.

- Top frequency on a lock range: **1.7693 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.6984 GHz**, at load code 25.
- Gaps: 4.
  - From 0.3306 GHz (code 29) up to 0.4266 GHz (code 28): 96.0700 MHz that no code reaches on a lock range.
  - From 0.4670 GHz (code 23) up to 0.5104 GHz (code 27): 43.4071 MHz that no code reaches on a lock range.
  - From 0.5884 GHz (code 22) up to 0.6056 GHz (code 26): 17.1738 MHz that no code reaches on a lock range.
  - From 0.6931 GHz (code 21) up to 0.6984 GHz (code 25): 5.2825 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 1021 points pass the provisional crossing and amplitude rule. The top is 1.7693 GHz at code 0 and 1625 µA (the top-frequency bench: 1.7693 GHz at 1625 µA). The minima lie between 181 µA (code 2) and 203 µA (codes 0 and 1), the maxima lie between 10.1 µA (code 29) and 1625 µA (code 0). Codes 3 to 29 have no minimum inside the grid. Codes 7, 13, 16 to 20, 23 and 24 have no maximum inside the grid. The spans break 4 times, so the lowest frequency reached without a gap from the top is 0.6984 GHz, at code 25 and 50.8 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 31.37 % under it. The 620 points outside the ratings are codes 3 to 30, from 8 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.42 mV; the take-off tail devices' junctions are forward-biased by up to 0.119 mV; the take-off pair's drains, the `clk` outputs, reach 3.6429 V, 0.0129 V above the 3.63 V supply, and their |Vds| reaches 3.6339 V; the worst excursions: xr3_vsub 3.6429 V, xr4_vsub 3.6428 V; counting them, the lowest frequency reached without a gap from the top is 0.2274 GHz, at code 29 and 32 µA.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 71.83757 | 203.1873 | 1.3344 | 1625.499 | 1.7693 | 1.3344 to 1.7693 | 0 | 1.334368 to 1.713252 | none |
| 1 | 71.83757 | 203.1873 | 1.2851 | 645.0796 | 1.7133 | 1.2851 to 1.7133 | 0 | 1.285145 to 1.655277 | none |
| 2 | 71.83757 | 181.0193 | 1.2316 | 645.0796 | 1.6553 | 1.2316 to 1.6553 | 0 | 1.231605 to 1.593891 | none |
| 3 | 64 | -- | -- | 574.7006 | 1.5939 | 1.1739 to 1.5939 | 2 | 1.173932 to 1.244991, 1.307878 to 1.541304 | none |
| 4 | 64 | -- | -- | 574.7006 | 1.5413 | 1.1325 to 1.2450, 1.3079 to 1.5413 | 5 | 1.132506 to 1.174107, 1.335206 to 1.471814 | 1.244991 to 1.307878 |
| 5 | 57.01752 | -- | -- | 512 | 1.4718 | 1.0832 to 1.1741, 1.3352 to 1.4718 | 8 | 1.083188 to 1.114738, 1.335206 to 1.396327 | 1.174107 to 1.301409 |
| 6 | 50.79683 | -- | -- | 456.1401 | 1.3963 | 1.0220 to 1.1147, 1.3014 to 1.3963 | 9 | 1.021951 to 1.052592, 1.301409 to 1.315342 | 1.114738 to 1.279639 |
| 7 | 50.79683 | -- | -- | -- | -- | 0.9555 to 1.0526, 1.2796 to 1.3153 | 12 | 1.279639 to 1.315342 | 1.052592 to 1.168127 |
| 8 | 64 | -- | -- | 574.7006 | 1.5715 | 1.1681 to 1.5715 | 3 | 1.168127 to 1.214829, 1.297925 to 1.502435 | none |
| 9 | 57.01752 | -- | -- | 512 | 1.5024 | 1.1157 to 1.2148, 1.2979 to 1.5024 | 6 | 1.115702 to 1.163478, 1.324520 to 1.426565 | 1.214829 to 1.297925 |
| 10 | 57.01752 | -- | -- | 456.1401 | 1.4266 | 1.0565 to 1.1635, 1.3245 to 1.4266 | 8 | 1.056539 to 1.094988, 1.324520 to 1.347484 | 1.163478 to 1.309194 |
| 11 | 50.79683 | -- | -- | 456.1401 | 1.3475 | 1.0054 to 1.0950, 1.3092 to 1.3475 | 11 | 1.005429 to 1.040025 | 1.094988 to 1.236950, 1.256894 to 1.309194 |
| 12 | 45.25483 | -- | -- | 50.79683 | 1.0400 | 0.9604 to 1.0400, 1.2370 to 1.2569 | 17 | 0.960356 to 0.967417 | 1.040025 to 1.236950 |
| 13 | 45.25483 | -- | -- | -- | -- | 0.8876 to 0.9674 | 25 | none | 0.885131 to 0.887568 |
| 14 | 35.91879 | -- | -- | 40.31747 | 0.8851 | 0.8071 to 0.8851 | 26 | none | 0.791743 to 0.807074 |
| 15 | 32 | -- | -- | 35.91879 | 0.7917 | 0.7319 to 0.7917 | 28 | none | 0.791743 to 0.999287, 1.095910 to 1.267641 |
| 16 | 50.79683 | -- | -- | -- | -- | 0.9993 to 1.0959, 1.2676 to 1.3034 | 13 | 0.999287 to 1.025038 | 1.095910 to 1.267641 |
| 17 | 45.25483 | -- | -- | -- | -- | 0.9305 to 1.0250 | 24 | 0.930536 to 0.944949 | none |
| 18 | 40.31747 | -- | -- | -- | -- | 0.8690 to 0.9449 | 26 | none | 0.863327 to 0.869021 |
| 19 | 35.91879 | -- | -- | -- | -- | 0.7853 to 0.8633 | 27 | 0.785344 to 0.796393 | none |
| 20 | 32 | -- | -- | -- | -- | 0.7228 to 0.7964 | 28 | none | 0.693144 to 0.722814 |
| 21 | 25.39842 | -- | -- | 28.50876 | 0.6931 | 0.6355 to 0.6931 | 30 | none | 0.588378 to 0.635489 |
| 22 | 20.15874 | -- | -- | 22.62742 | 0.5884 | 0.5476 to 0.5884 | 33 | none | 0.467010 to 0.547642 |
| 23 | 16 | -- | -- | -- | -- | 0.4292 to 0.4670 | 35 | none | 0.467010 to 0.793488 |
| 24 | 35.91879 | -- | -- | -- | -- | 0.7935 to 0.8571 | 28 | none | 0.758211 to 0.793488 |
| 25 | 28.50876 | -- | -- | 32 | 0.7582 | 0.6984 to 0.7582 | 29 | none | 0.662952 to 0.698426 |
| 26 | 22.62742 | -- | -- | 25.39842 | 0.6630 | 0.6056 to 0.6630 | 31 | none | 0.549200 to 0.605552 |
| 27 | 17.95939 | -- | -- | 20.15874 | 0.5492 | 0.5104 to 0.5492 | 34 | none | 0.462503 to 0.510417 |
| 28 | 14.25438 | -- | -- | 16 | 0.4625 | 0.4266 to 0.4625 | 36 | none | 0.330556 to 0.426626 |
| 29 | 8.979696 | -- | -- | 10.07937 | 0.3306 | 0.3020 to 0.3306 | 40 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 46 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, low resistors, −40 °C, 2.97 V

Record [`20261227-104336-8ae537e`](records/20261227-104336-8ae537e.md), 1472 points, 1450 s on the fleet.

- Top frequency on a lock range: **1.7522 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2338 GHz**, at load code 29.
- Gaps: 1.
  - From 0.1984 GHz (code 30) up to 0.2338 GHz (code 29): 35.3325 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1101 points pass the provisional crossing and amplitude rule. The top is 1.7522 GHz at code 0 and 512 µA (the top-frequency bench: 1.7522 GHz at 512 µA). The minima lie between 18 µA (code 30) and 228 µA (codes 0 and 1), the maxima lie between 8.98 µA (code 29) and 512 µA (codes 0 and 1). The spans break once, so the lowest frequency reached without a gap from the top is 0.2338 GHz, at code 29 and 35.9 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 32.04 % under it. The 37 points outside the ratings are codes 23 and 27 to 30, from 128 to 2048 µA, where the tail devices' junctions are forward-biased by up to 2.21 mV; the take-off tail devices' junctions are forward-biased by up to 0.588 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 50.79683 | 228.0701 | 1.3309 | 512 | 1.7522 | 1.3309 to 1.7522 | 0 | 1.330906 to 1.683930 | none |
| 1 | 45.25483 | 228.0701 | 1.2697 | 512 | 1.6839 | 1.2697 to 1.6839 | 0 | 1.269723 to 1.607085 | none |
| 2 | 45.25483 | 203.1873 | 1.2029 | 456.1401 | 1.6071 | 1.2029 to 1.6071 | 0 | 1.202930 to 1.529264 | none |
| 3 | 45.25483 | 203.1873 | 1.1317 | 456.1401 | 1.5293 | 1.1317 to 1.5293 | 0 | 1.131676 to 1.466829 | none |
| 4 | 40.31747 | 181.0193 | 1.0850 | 406.3747 | 1.4668 | 1.0850 to 1.4668 | 0 | 1.084954 to 1.381100 | none |
| 5 | 40.31747 | 181.0193 | 1.0045 | 406.3747 | 1.3811 | 1.0045 to 1.3811 | 0 | 1.004493 to 1.289925 | none |
| 6 | 35.91879 | 161.2699 | 0.9236 | 362.0387 | 1.2899 | 0.9236 to 1.2899 | 0 | 0.923555 to 1.193012 | none |
| 7 | 32 | 143.6751 | 0.8402 | 322.5398 | 1.1930 | 0.8402 to 1.1930 | 0 | 1.154362 to 1.193012 | none |
| 8 | 45.25483 | 203.1873 | 1.1544 | 456.1401 | 1.5331 | 1.1544 to 1.5331 | 0 | 1.154362 to 1.447938 | none |
| 9 | 40.31747 | 181.0193 | 1.0826 | 406.3747 | 1.4479 | 1.0826 to 1.4479 | 0 | 1.082645 to 1.356035 | none |
| 10 | 40.31747 | 181.0193 | 1.0043 | 406.3747 | 1.3560 | 1.0043 to 1.3560 | 0 | 1.004340 to 1.263870 | none |
| 11 | 35.91879 | 161.2699 | 0.9217 | 362.0387 | 1.2639 | 0.9217 to 1.2639 | 0 | 0.921743 to 1.194235 | none |
| 12 | 32 | 143.6751 | 0.8690 | 322.5398 | 1.1942 | 0.8690 to 1.1942 | 0 | 0.868981 to 1.091941 | none |
| 13 | 32 | 143.6751 | 0.7797 | 287.3503 | 1.0919 | 0.7797 to 1.0919 | 0 | 0.779734 to 0.986553 | none |
| 14 | 28.50876 | 114.035 | 0.6890 | 256 | 0.9866 | 0.6890 to 0.9866 | 0 | 0.689016 to 0.876747 | none |
| 15 | 22.62742 | 101.5937 | 0.5905 | 228.0701 | 0.8767 | 0.5905 to 0.8767 | 0 | none | 0.876747 to 0.950077 |
| 16 | 35.91879 | 161.2699 | 0.9501 | 362.0387 | 1.2657 | 0.9501 to 1.2657 | 0 | 0.950077 to 1.167650 | none |
| 17 | 32 | 143.6751 | 0.8671 | 322.5398 | 1.1677 | 0.8671 to 1.1677 | 0 | 0.867130 to 1.064581 | none |
| 18 | 28.50876 | 128 | 0.7792 | 287.3503 | 1.0646 | 0.7792 to 1.0646 | 0 | 0.779241 to 0.956441 | none |
| 19 | 25.39842 | 114.035 | 0.6853 | 256 | 0.9564 | 0.6853 to 0.9564 | 0 | 0.685325 to 0.888111 | none |
| 20 | 25.39842 | 101.5937 | 0.6226 | 228.0701 | 0.8762 | 0.6226 to 0.8881 | 0 | 0.622603 to 0.772897 | none |
| 21 | 20.15874 | 90.50967 | 0.5213 | 203.1873 | 0.7571 | 0.5213 to 0.7729 | 0 | 0.521277 to 0.643966 | none |
| 22 | 16 | 71.83757 | 0.4192 | 17.95939 | 0.6440 | 0.4192 to 0.6440 | 0 | 0.419237 to 0.509574 | none |
| 23 | 11.31371 | 50.79683 | 0.3163 | 12.69921 | 0.5096 | 0.3163 to 0.5096 | 2 | none | 0.509574 to 0.719521 |
| 24 | 28.50876 | 114.035 | 0.7195 | 256 | 0.9566 | 0.7195 to 0.9911 | 0 | 0.719521 to 0.885780 | none |
| 25 | 22.62742 | 101.5937 | 0.6197 | 25.39842 | 0.8858 | 0.6197 to 0.8858 | 0 | 0.619727 to 0.782292 | none |
| 26 | 20.15874 | 90.50967 | 0.5217 | 181.0193 | 0.7240 | 0.5217 to 0.7823 | 0 | 0.521666 to 0.653877 | none |
| 27 | 16 | 71.83757 | 0.4176 | 143.6751 | 0.5972 | 0.4176 to 0.6539 | 1 | 0.417593 to 0.552750 | none |
| 28 | 12.69921 | 57.01752 | 0.3432 | 14.25438 | 0.5527 | 0.3432 to 0.5527 | 2 | 0.343236 to 0.402314 | none |
| 29 | 8 | 35.91879 | 0.2338 | 8.979696 | 0.4023 | 0.2338 to 0.4023 | 10 | none | 0.198450 to 0.233782 |
| 30 | 8 | 17.95939 | 0.1190 | 45.25483 | 0.1984 | 0.1190 to 0.1984 | 22 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, low resistors, −40 °C, 3.30 V

Record [`20261227-105619-8ae537e`](records/20261227-105619-8ae537e.md), 1472 points, 1428 s on the fleet.

- Top frequency on a lock range: **2.0379 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2734 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2490 GHz (code 30) up to 0.2734 GHz (code 29): 24.3530 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1080 points pass the provisional crossing and amplitude rule. The top is 2.0379 GHz at code 0 and 645 µA (the top-frequency bench: 2.0379 GHz at 645 µA). The minima lie between 22.6 µA (code 30) and 228 µA (codes 0 to 3 and 8), the maxima lie between 10.1 µA (code 29) and 645 µA (codes 0 to 2). The spans break once, so the lowest frequency reached without a gap from the top is 0.2734 GHz, at code 29 and 45.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 20.95 % under it. The 24 points outside the ratings are codes 29 and 30, from 181 to 2048 µA, where the tail devices' junctions are forward-biased by up to 2.03 mV; the take-off tail devices' junctions are forward-biased by up to 0.594 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 50.79683 | 228.0701 | 1.4834 | 645.0796 | 2.0379 | 1.4834 to 2.0379 | 0 | 1.483423 to 1.969228 | none |
| 1 | 50.79683 | 228.0701 | 1.4207 | 645.0796 | 1.9692 | 1.4207 to 1.9692 | 0 | 1.420671 to 1.892175 | none |
| 2 | 50.79683 | 228.0701 | 1.3531 | 645.0796 | 1.8922 | 1.3531 to 1.8922 | 0 | 1.353058 to 1.812709 | none |
| 3 | 45.25483 | 228.0701 | 1.2824 | 574.7006 | 1.8127 | 1.2824 to 1.8127 | 0 | 1.282352 to 1.745281 | none |
| 4 | 45.25483 | 203.1873 | 1.2286 | 574.7006 | 1.7453 | 1.2286 to 1.7453 | 0 | 1.228572 to 1.653007 | none |
| 5 | 40.31747 | 203.1873 | 1.1461 | 512 | 1.6530 | 1.1461 to 1.6530 | 0 | 1.146086 to 1.551159 | none |
| 6 | 40.31747 | 181.0193 | 1.0585 | 456.1401 | 1.5512 | 1.0585 to 1.5512 | 0 | 1.058507 to 1.439148 | none |
| 7 | 35.91879 | 161.2699 | 0.9675 | 406.3747 | 1.4391 | 0.9675 to 1.4391 | 0 | 1.305152 to 1.439148 | none |
| 8 | 45.25483 | 228.0701 | 1.3052 | 574.7006 | 1.8174 | 1.3052 to 1.8174 | 0 | 1.305152 to 1.725600 | none |
| 9 | 45.25483 | 203.1873 | 1.2279 | 512 | 1.7256 | 1.2279 to 1.7256 | 0 | 1.227867 to 1.627380 | none |
| 10 | 40.31747 | 203.1873 | 1.1468 | 512 | 1.6274 | 1.1468 to 1.6274 | 0 | 1.146770 to 1.524023 | none |
| 11 | 40.31747 | 181.0193 | 1.0578 | 456.1401 | 1.5240 | 1.0578 to 1.5240 | 0 | 1.057836 to 1.438635 | none |
| 12 | 35.91879 | 181.0193 | 0.9971 | 406.3747 | 1.4386 | 0.9971 to 1.4386 | 0 | 0.997081 to 1.321128 | none |
| 13 | 32 | 161.2699 | 0.8979 | 406.3747 | 1.3211 | 0.8979 to 1.3211 | 0 | 0.897904 to 1.198003 | none |
| 14 | 28.50876 | 143.6751 | 0.7951 | 362.0387 | 1.1980 | 0.7951 to 1.1980 | 0 | 0.795123 to 1.070463 | none |
| 15 | 25.39842 | 114.035 | 0.6880 | 287.3503 | 1.0705 | 0.6880 to 1.0705 | 0 | none | 1.070463 to 1.087931 |
| 16 | 40.31747 | 181.0193 | 1.0879 | 456.1401 | 1.5240 | 1.0879 to 1.5240 | 0 | 1.087931 to 1.411423 | none |
| 17 | 35.91879 | 161.2699 | 0.9982 | 406.3747 | 1.4114 | 0.9982 to 1.4114 | 0 | 0.998243 to 1.291733 | none |
| 18 | 32 | 161.2699 | 0.9011 | 362.0387 | 1.2917 | 0.9011 to 1.2917 | 0 | 0.901107 to 1.166188 | none |
| 19 | 28.50876 | 128 | 0.7980 | 322.5398 | 1.1662 | 0.7980 to 1.1662 | 0 | 0.798029 to 1.066776 | none |
| 20 | 25.39842 | 128 | 0.7216 | 287.3503 | 1.0668 | 0.7216 to 1.0668 | 0 | 0.721629 to 0.928488 | none |
| 21 | 22.62742 | 101.5937 | 0.6070 | 256 | 0.9285 | 0.6070 to 0.9285 | 0 | 0.607049 to 0.782413 | none |
| 22 | 17.95939 | 80.63495 | 0.4899 | 203.1873 | 0.7824 | 0.4899 to 0.7824 | 0 | 0.489873 to 0.623679 | none |
| 23 | 12.69921 | 64 | 0.3677 | 161.2699 | 0.6237 | 0.3677 to 0.6237 | 0 | none | 0.623679 to 0.831719 |
| 24 | 28.50876 | 143.6751 | 0.8317 | 322.5398 | 1.1633 | 0.8317 to 1.1633 | 0 | 0.831719 to 1.028481 | none |
| 25 | 25.39842 | 114.035 | 0.7246 | 287.3503 | 1.0285 | 0.7246 to 1.0285 | 0 | 0.724579 to 0.885171 | none |
| 26 | 22.62742 | 101.5937 | 0.6071 | 228.0701 | 0.8852 | 0.6071 to 0.8852 | 0 | 0.607129 to 0.734824 | none |
| 27 | 17.95939 | 80.63495 | 0.4871 | 203.1873 | 0.7348 | 0.4871 to 0.7348 | 0 | 0.487132 to 0.619476 | none |
| 28 | 14.25438 | 64 | 0.4016 | 161.2699 | 0.6172 | 0.4016 to 0.6195 | 0 | 0.401632 to 0.450642 | none |
| 29 | 8.979696 | 45.25483 | 0.2734 | 10.07937 | 0.4506 | 0.2734 to 0.4506 | 5 | none | 0.249023 to 0.273376 |
| 30 | 8 | 22.62742 | 0.1398 | 57.01752 | 0.2490 | 0.1398 to 0.2490 | 19 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, low resistors, −40 °C, 3.63 V

Record [`20261227-105733-8ae537e`](records/20261227-105733-8ae537e.md), 1472 points, 1368 s on the fleet.

- Top frequency on a lock range: **2.2878 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.9370 GHz**, at load code 15.
- Gaps: 5.
  - From 0.4912 GHz (code 29) up to 0.5686 GHz (code 23): 77.4220 MHz that no code reaches on a lock range.
  - From 0.6151 GHz (code 23) up to 0.6334 GHz (code 28): 18.2362 MHz that no code reaches on a lock range.
  - From 0.6829 GHz (code 28) up to 0.7170 GHz (code 22): 34.1423 MHz that no code reaches on a lock range.
  - From 0.7906 GHz (code 27) up to 0.8514 GHz (code 21): 60.8076 MHz that no code reaches on a lock range.
  - From 0.9304 GHz (code 26) up to 0.9370 GHz (code 15): 6.5894 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 1063 points pass the provisional crossing and amplitude rule. The top is 2.2878 GHz at code 0 and 813 µA (the top-frequency bench: 2.2878 GHz at 813 µA). The minima lie at 228 µA (codes 0 and 1), the maxima lie between 11.3 µA (code 29) and 813 µA (code 0). Codes 2 to 29 have no minimum inside the grid. Codes 13 to 15, 18 to 22, 24, 25 and 28 have no maximum inside the grid. The spans break 5 times, so the lowest frequency reached without a gap from the top is 0.9370 GHz, at code 15 and 45.3 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 11.26 % under it. The 637 points outside the ratings are codes 2 to 30, from 8 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.84 mV; the take-off tail devices' junctions are forward-biased by up to 0.564 mV; the take-off pair's drains, the `clk` outputs, reach 3.6451 V, 0.0151 V above the 3.63 V supply, and their |Vds| reaches 3.6397 V; the worst excursions: xr3_vsub 3.6451 V, xr4_vsub 3.6451 V; counting them, the lowest frequency reached without a gap from the top is 0.3105 GHz, at code 29 and 50.8 µA.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 57.01752 | 228.0701 | 1.6041 | 812.7493 | 2.2878 | 1.6041 to 2.2878 | 0 | 1.604105 to 2.217991 | none |
| 1 | 50.79683 | 228.0701 | 1.5445 | 724.0773 | 2.2180 | 1.5445 to 2.2180 | 0 | 1.544511 to 2.145049 | none |
| 2 | 50.79683 | -- | -- | 724.0773 | 2.1450 | 1.4825 to 2.1450 | 3 | 1.482511 to 1.557012, 1.587185 to 2.062512 | none |
| 3 | 45.25483 | -- | -- | 724.0773 | 2.0625 | 1.4253 to 1.5570, 1.5872 to 2.0625 | 6 | 1.425335 to 1.521068, 1.643154 to 1.995934 | 1.557012 to 1.587185 |
| 4 | 45.25483 | -- | -- | 645.0796 | 1.9959 | 1.3813 to 1.5211, 1.6432 to 1.9959 | 8 | 1.381272 to 1.451427, 1.643154 to 1.899316 | 1.521068 to 1.598230 |
| 5 | 45.25483 | -- | -- | 645.0796 | 1.8993 | 1.3213 to 1.4514, 1.5982 to 1.8993 | 10 | 1.321296 to 1.378449, 1.654536 to 1.795688 | 1.451427 to 1.598230 |
| 6 | 40.31747 | -- | -- | 574.7006 | 1.7957 | 1.2586 to 1.3784, 1.6545 to 1.7957 | 13 | 1.258636 to 1.287850, 1.654536 to 1.679389 | 1.378449 to 1.611206 |
| 7 | 35.91879 | -- | -- | 512 | 1.6794 | 1.1772 to 1.2878, 1.6112 to 1.6794 | 14 | 1.611206 to 1.679389 | 1.287850 to 1.447197, 1.575925 to 1.607567 |
| 8 | 45.25483 | -- | -- | 724.0773 | 2.0687 | 1.4472 to 1.5759, 1.6076 to 2.0687 | 6 | 1.447197 to 1.527908, 1.650444 to 1.979841 | 1.575925 to 1.607567 |
| 9 | 45.25483 | -- | -- | 645.0796 | 1.9798 | 1.3904 to 1.5279, 1.6504 to 1.9798 | 9 | 1.390435 to 1.449445, 1.650444 to 1.875713 | 1.527908 to 1.605143 |
| 10 | 45.25483 | -- | -- | 645.0796 | 1.8757 | 1.3219 to 1.4494, 1.6051 to 1.8757 | 10 | 1.321934 to 1.384650, 1.656525 to 1.768394 | 1.449445 to 1.605143 |
| 11 | 40.31747 | -- | -- | 574.7006 | 1.7684 | 1.2589 to 1.3846, 1.6565 to 1.7684 | 13 | 1.258907 to 1.316930, 1.656525 to 1.676346 | 1.384650 to 1.602714 |
| 12 | 40.31747 | -- | -- | 512 | 1.6763 | 1.2069 to 1.3169, 1.6027 to 1.6763 | 14 | 1.206874 to 1.232505 | 1.316930 to 1.471170, 1.515971 to 1.602714 |
| 13 | 35.91879 | -- | -- | -- | -- | 1.1186 to 1.2325, 1.4712 to 1.5160 | 18 | 1.118568 to 1.132990 | 1.232505 to 1.471170 |
| 14 | 32 | -- | -- | -- | -- | 1.0346 to 1.1330 | 28 | none | 1.015228 to 1.034570 |
| 15 | 28.50876 | -- | -- | -- | -- | 0.9370 to 1.0152 | 30 | none | 1.015228 to 1.287590, 1.412078 to 1.669882 |
| 16 | 40.31747 | -- | -- | 574.7006 | 1.7671 | 1.2876 to 1.4121, 1.6699 to 1.7671 | 13 | 1.287590 to 1.317362 | 1.412078 to 1.566841, 1.645914 to 1.669882 |
| 17 | 35.91879 | -- | -- | 512 | 1.6459 | 1.2091 to 1.3174, 1.5668 to 1.6459 | 14 | 1.209088 to 1.232754 | 1.317362 to 1.566841 |
| 18 | 35.91879 | -- | -- | -- | -- | 1.1361 to 1.2328 | 27 | none | 1.133202 to 1.136126 |
| 19 | 32 | -- | -- | -- | -- | 1.0363 to 1.1332 | 28 | 1.036256 to 1.059812 | none |
| 20 | 28.50876 | -- | -- | -- | -- | 0.9625 to 1.0598 | 29 | none | 0.927075 to 0.962505 |
| 21 | 25.39842 | -- | -- | -- | -- | 0.8514 to 0.9271 | 31 | none | 0.788190 to 0.851411 |
| 22 | 20.15874 | -- | -- | -- | -- | 0.7170 to 0.7882 | 33 | none | 0.615124 to 0.716995 |
| 23 | 14.25438 | -- | -- | 16 | 0.6151 | 0.5686 to 0.6151 | 36 | none | 0.615124 to 1.077112 |
| 24 | 32 | -- | -- | -- | -- | 1.0771 to 1.1753 | 28 | none | 1.063252 to 1.077112 |
| 25 | 28.50876 | -- | -- | -- | -- | 0.9842 to 1.0633 | 30 | none | 0.930386 to 0.984223 |
| 26 | 22.62742 | -- | -- | 25.39842 | 0.9304 | 0.8547 to 0.9304 | 31 | none | 0.790604 to 0.854714 |
| 27 | 17.95939 | -- | -- | 20.15874 | 0.7906 | 0.7369 to 0.7906 | 34 | none | 0.682852 to 0.736949 |
| 28 | 16 | -- | -- | -- | -- | 0.6334 to 0.6829 | 36 | none | 0.491195 to 0.633360 |
| 29 | 10.07937 | -- | -- | 11.31371 | 0.4912 | 0.4503 to 0.4912 | 39 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 46 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, low resistors, 25 °C, 2.97 V

Record [`20261227-105907-8ae537e`](records/20261227-105907-8ae537e.md), 1472 points, 1354 s on the fleet.

- Top frequency on a lock range: **1.5454 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2011 GHz**, at load code 29.
- Gaps: 1.
  - From 0.1738 GHz (code 30) up to 0.2011 GHz (code 29): 27.3496 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1078 points pass the provisional crossing and amplitude rule. The top is 1.5454 GHz at code 0 and 456 µA (the top-frequency bench: 1.5447 GHz at 512 µA). The minima lie between 14.3 µA (code 30) and 228 µA (code 0), the maxima lie between 8.98 µA (code 29) and 456 µA (codes 0 and 1). The spans break once, so the lowest frequency reached without a gap from the top is 0.2011 GHz, at code 29 and 32 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 40.06 % under it. The 27 points outside the ratings are codes 29 and 30, from 161 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.52 mV; the take-off tail devices' junctions are forward-biased by up to 0.497 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 64 | 228.0701 | 1.2467 | 456.1401 | 1.5454 | 1.2467 to 1.5454 | 0 | 1.246745 to 1.480800 | none |
| 1 | 57.01752 | 203.1873 | 1.1856 | 456.1401 | 1.4808 | 1.1856 to 1.4808 | 0 | 1.185583 to 1.410888 | none |
| 2 | 57.01752 | 203.1873 | 1.1185 | 406.3747 | 1.4109 | 1.1185 to 1.4109 | 0 | 1.118491 to 1.339975 | none |
| 3 | 50.79683 | 181.0193 | 1.0524 | 406.3747 | 1.3400 | 1.0524 to 1.3400 | 0 | 1.052384 to 1.285166 | none |
| 4 | 50.79683 | 181.0193 | 1.0017 | 362.0387 | 1.2852 | 1.0017 to 1.2852 | 0 | 1.001743 to 1.209140 | none |
| 5 | 45.25483 | 161.2699 | 0.9304 | 362.0387 | 1.2091 | 0.9304 to 1.2091 | 0 | 0.930367 to 1.130637 | none |
| 6 | 40.31747 | 161.2699 | 0.8538 | 322.5398 | 1.1306 | 0.8538 to 1.1306 | 0 | 0.853836 to 1.048069 | none |
| 7 | 35.91879 | 143.6751 | 0.7735 | 287.3503 | 1.0481 | 0.7735 to 1.0481 | 0 | none | 1.048069 to 1.066545 |
| 8 | 50.79683 | 181.0193 | 1.0665 | 406.3747 | 1.3339 | 1.0665 to 1.3339 | 0 | 1.066545 to 1.259457 | none |
| 9 | 45.25483 | 181.0193 | 0.9940 | 362.0387 | 1.2595 | 0.9940 to 1.2595 | 0 | 0.994023 to 1.179113 | none |
| 10 | 45.25483 | 161.2699 | 0.9201 | 322.5398 | 1.1791 | 0.9201 to 1.1791 | 0 | 0.920111 to 1.098880 | none |
| 11 | 40.31747 | 143.6751 | 0.8453 | 322.5398 | 1.0989 | 0.8453 to 1.0989 | 0 | 0.845276 to 1.039665 | none |
| 12 | 35.91879 | 143.6751 | 0.7898 | 287.3503 | 1.0397 | 0.7898 to 1.0397 | 0 | 0.789808 to 0.953330 | none |
| 13 | 32 | 128 | 0.7082 | 256 | 0.9533 | 0.7082 to 0.9533 | 0 | 0.708238 to 0.863982 | none |
| 14 | 28.50876 | 114.035 | 0.6253 | 228.0701 | 0.8640 | 0.6253 to 0.8640 | 0 | 0.625263 to 0.770889 | none |
| 15 | 25.39842 | 90.50967 | 0.5395 | 203.1873 | 0.7709 | 0.5395 to 0.7709 | 0 | none | 0.770889 to 0.863258 |
| 16 | 40.31747 | 143.6751 | 0.8633 | 322.5398 | 1.0901 | 0.8633 to 1.1016 | 0 | 0.863258 to 1.016918 | none |
| 17 | 35.91879 | 143.6751 | 0.7847 | 287.3503 | 1.0064 | 0.7847 to 1.0169 | 0 | 0.784689 to 0.931409 | none |
| 18 | 32 | 128 | 0.7026 | 256 | 0.9188 | 0.7026 to 0.9314 | 0 | 0.702567 to 0.846624 | none |
| 19 | 28.50876 | 101.5937 | 0.6162 | 228.0701 | 0.8271 | 0.6162 to 0.8466 | 0 | 0.616176 to 0.779410 | none |
| 20 | 25.39842 | 90.50967 | 0.5578 | 203.1873 | 0.7591 | 0.5578 to 0.7794 | 0 | 0.557787 to 0.671504 | none |
| 21 | 20.15874 | 80.63495 | 0.4669 | 22.62742 | 0.6715 | 0.4669 to 0.6715 | 0 | 0.466855 to 0.558828 | none |
| 22 | 16 | 64 | 0.3757 | 17.95939 | 0.5588 | 0.3757 to 0.5588 | 0 | 0.375733 to 0.444388 | none |
| 23 | 11.31371 | 45.25483 | 0.2831 | 114.035 | 0.4444 | 0.2831 to 0.4444 | 0 | none | 0.444388 to 0.636432 |
| 24 | 28.50876 | 101.5937 | 0.6364 | 228.0701 | 0.8156 | 0.6364 to 0.8737 | 0 | 0.636432 to 0.772124 | none |
| 25 | 25.39842 | 90.50967 | 0.5460 | 181.0193 | 0.7206 | 0.5460 to 0.7721 | 0 | 0.545973 to 0.670027 | none |
| 26 | 20.15874 | 71.83757 | 0.4567 | 161.2699 | 0.6198 | 0.4567 to 0.6700 | 0 | 0.456732 to 0.554156 | none |
| 27 | 16 | 57.01752 | 0.3627 | 128 | 0.5135 | 0.3627 to 0.5542 | 0 | 0.362676 to 0.469419 | none |
| 28 | 12.69921 | 45.25483 | 0.2989 | 101.5937 | 0.4320 | 0.2989 to 0.4694 | 0 | 0.298898 to 0.328193 | none |
| 29 | 8 | 32 | 0.2011 | 8.979696 | 0.3282 | 0.2011 to 0.3282 | 7 | none | 0.173788 to 0.201137 |
| 30 | 8 | 14.25438 | 0.1025 | 35.91879 | 0.1738 | 0.1025 to 0.1738 | 20 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, low resistors, 25 °C, 3.30 V

Record [`20261227-110303-8ae537e`](records/20261227-110303-8ae537e.md), 1472 points, 1385 s on the fleet.

- Top frequency on a lock range: **1.8168 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.2360 GHz**, at load code 29.
- Gaps: 1.
  - From 0.2169 GHz (code 30) up to 0.2360 GHz (code 29): 19.0420 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1049 points pass the provisional crossing and amplitude rule. The top is 1.8168 GHz at code 0 and 645 µA (the top-frequency bench: 1.8168 GHz at 645 µA). The minima lie between 18 µA (code 30) and 228 µA (codes 0 to 2), the maxima lie between 45.3 µA (code 30) and 645 µA (code 0). The spans break once, so the lowest frequency reached without a gap from the top is 0.2360 GHz, at code 29 and 35.9 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 29.53 % under it. The 18 points outside the ratings are codes 29 and 30, from 256 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.37 mV; the take-off tail devices' junctions are forward-biased by up to 0.471 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 64 | 228.0701 | 1.4116 | 645.0796 | 1.8168 | 1.4116 to 1.8168 | 0 | 1.411578 to 1.750195 | none |
| 1 | 64 | 228.0701 | 1.3471 | 574.7006 | 1.7502 | 1.3471 to 1.7502 | 0 | 1.347071 to 1.676671 | none |
| 2 | 57.01752 | 228.0701 | 1.2795 | 574.7006 | 1.6767 | 1.2795 to 1.6767 | 0 | 1.279467 to 1.601191 | none |
| 3 | 57.01752 | 203.1873 | 1.2087 | 512 | 1.6012 | 1.2087 to 1.6012 | 0 | 1.208652 to 1.538407 | none |
| 4 | 57.01752 | 203.1873 | 1.1544 | 512 | 1.5384 | 1.1544 to 1.5384 | 0 | 1.154378 to 1.454848 | none |
| 5 | 50.79683 | 181.0193 | 1.0776 | 456.1401 | 1.4548 | 1.0776 to 1.4548 | 0 | 1.077607 to 1.364783 | none |
| 6 | 45.25483 | 181.0193 | 0.9914 | 406.3747 | 1.3648 | 0.9914 to 1.3648 | 0 | 0.991356 to 1.268142 | none |
| 7 | 40.31747 | 161.2699 | 0.9030 | 406.3747 | 1.2681 | 0.9030 to 1.2681 | 0 | 1.221723 to 1.268142 | none |
| 8 | 57.01752 | 203.1873 | 1.2217 | 512 | 1.5932 | 1.2217 to 1.5932 | 0 | 1.221723 to 1.509414 | none |
| 9 | 50.79683 | 203.1873 | 1.1451 | 456.1401 | 1.5094 | 1.1451 to 1.5094 | 0 | 1.145128 to 1.420065 | none |
| 10 | 50.79683 | 181.0193 | 1.0660 | 456.1401 | 1.4201 | 1.0660 to 1.4201 | 0 | 1.066026 to 1.329307 | none |
| 11 | 45.25483 | 181.0193 | 0.9828 | 406.3747 | 1.3293 | 0.9828 to 1.3293 | 0 | 0.982792 to 1.256115 | none |
| 12 | 40.31747 | 161.2699 | 0.9194 | 362.0387 | 1.2561 | 0.9194 to 1.2561 | 0 | 0.919358 to 1.153984 | none |
| 13 | 35.91879 | 143.6751 | 0.8279 | 322.5398 | 1.1540 | 0.8279 to 1.1540 | 0 | 0.827926 to 1.049492 | none |
| 14 | 32 | 128 | 0.7320 | 322.5398 | 1.0495 | 0.7320 to 1.0495 | 0 | 0.732014 to 0.942695 | none |
| 15 | 28.50876 | 114.035 | 0.6334 | 256 | 0.9427 | 0.6334 to 0.9427 | 0 | none | 0.942695 to 1.000741 |
| 16 | 45.25483 | 181.0193 | 1.0007 | 406.3747 | 1.3159 | 1.0007 to 1.3159 | 0 | 1.000741 to 1.218798 | none |
| 17 | 40.31747 | 161.2699 | 0.9110 | 362.0387 | 1.2188 | 0.9110 to 1.2188 | 0 | 0.910986 to 1.116669 | none |
| 18 | 35.91879 | 143.6751 | 0.8182 | 322.5398 | 1.1167 | 0.8182 to 1.1167 | 0 | 0.818232 to 1.009585 | none |
| 19 | 32 | 128 | 0.7223 | 287.3503 | 1.0096 | 0.7223 to 1.0096 | 0 | 0.722286 to 0.925722 | none |
| 20 | 28.50876 | 114.035 | 0.6521 | 256 | 0.9257 | 0.6521 to 0.9257 | 0 | 0.652059 to 0.807704 | none |
| 21 | 22.62742 | 90.50967 | 0.5491 | 228.0701 | 0.8077 | 0.5491 to 0.8077 | 0 | 0.549107 to 0.685646 | none |
| 22 | 17.95939 | 71.83757 | 0.4429 | 181.0193 | 0.6856 | 0.4429 to 0.6856 | 0 | 0.442922 to 0.552615 | none |
| 23 | 14.25438 | 57.01752 | 0.3338 | 143.6751 | 0.5526 | 0.3338 to 0.5526 | 0 | none | 0.552615 to 0.743080 |
| 24 | 32 | 128 | 0.7431 | 287.3503 | 0.9918 | 0.7431 to 0.9918 | 0 | 0.743080 to 0.876580 | none |
| 25 | 28.50876 | 101.5937 | 0.6437 | 256 | 0.8766 | 0.6437 to 0.8766 | 0 | 0.643693 to 0.759691 | none |
| 26 | 22.62742 | 90.50967 | 0.5370 | 203.1873 | 0.7597 | 0.5370 to 0.7597 | 0 | 0.536974 to 0.632622 | none |
| 27 | 17.95939 | 71.83757 | 0.4288 | 161.2699 | 0.6326 | 0.4288 to 0.6326 | 0 | 0.428814 to 0.528795 | none |
| 28 | 14.25438 | 57.01752 | 0.3501 | 128 | 0.5288 | 0.3501 to 0.5288 | 0 | 0.350145 to 0.384292 | none |
| 29 | 8.979696 | 35.91879 | 0.2360 | 90.50967 | 0.3843 | 0.2360 to 0.3843 | 2 | none | 0.216941 to 0.235983 |
| 30 | 8 | 17.95939 | 0.1191 | 45.25483 | 0.2169 | 0.1191 to 0.2169 | 16 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, low resistors, 25 °C, 3.63 V

Record [`20261227-110633-8ae537e`](records/20261227-110633-8ae537e.md), 1472 points, 1351 s on the fleet.

- Top frequency on a lock range: **2.0598 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.8581 GHz**, at load code 15.
- Gaps: 4.
  - From 0.4118 GHz (code 29) up to 0.5120 GHz (code 23): 100.1480 MHz that no code reaches on a lock range.
  - From 0.5849 GHz (code 28) up to 0.6426 GHz (code 27): 57.6093 MHz that no code reaches on a lock range.
  - From 0.6940 GHz (code 22) up to 0.7572 GHz (code 26): 63.2724 MHz that no code reaches on a lock range.
  - From 0.8264 GHz (code 26) up to 0.8581 GHz (code 15): 31.6780 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 29 have a lock range; codes 30 and 31 do not have one. 1024 points pass the provisional crossing and amplitude rule. The top is 2.0598 GHz at code 0 and 724 µA (the top-frequency bench: 2.0576 GHz at 813 µA). The minima lie at 228 µA (codes 0 and 1), the maxima lie between 22.6 µA (code 22) and 724 µA (codes 0 and 1). Codes 2 to 29 have no minimum inside the grid. Codes 6, 7, 11 to 20, 23, 24 and 26 to 29 have no maximum inside the grid. The spans break 4 times, so the lowest frequency reached without a gap from the top is 0.8581 GHz, at code 15 and 50.8 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 20.10 % under it. The 697 points outside the ratings are codes 1 to 30, from 8 to 2048 µA, where the tail devices' junctions are forward-biased by up to 1.21 mV; the take-off tail devices' junctions are forward-biased by up to 0.39 mV; the take-off pair's drains, the `clk` outputs, reach 3.6443 V, 0.0143 V above the 3.63 V supply, and their |Vds| reaches 3.6366 V; the worst excursions: xr3_vsub 3.6443 V, xr4_vsub 3.6443 V; counting them, the lowest frequency reached without a gap from the top is 0.2711 GHz, at code 29 and 40.3 µA.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 71.83757 | 228.0701 | 1.5487 | 724.0773 | 2.0598 | 1.5487 to 2.0598 | 0 | 1.548743 to 1.992329 | none |
| 1 | 64 | 228.0701 | 1.4863 | 724.0773 | 1.9923 | 1.4863 to 1.9923 | 1 | 1.486333 to 1.919139 | none |
| 2 | 64 | -- | -- | 645.0796 | 1.9191 | 1.4234 to 1.9191 | 4 | 1.423449 to 1.488805, 1.578037 to 1.842030 | none |
| 3 | 64 | -- | -- | 645.0796 | 1.8420 | 1.3677 to 1.4888, 1.5780 to 1.8420 | 7 | 1.367737 to 1.445467, 1.629784 to 1.774914 | 1.488805 to 1.578037 |
| 4 | 57.01752 | -- | -- | 574.7006 | 1.7749 | 1.3236 to 1.4455, 1.6298 to 1.7749 | 9 | 1.323564 to 1.371035, 1.629784 to 1.687247 | 1.445467 to 1.591158 |
| 5 | 57.01752 | -- | -- | 574.7006 | 1.6872 | 1.2535 to 1.3710, 1.5912 to 1.6872 | 10 | 1.253534 to 1.301941 | 1.371035 to 1.534618, 1.585818 to 1.591158 |
| 6 | 50.79683 | -- | -- | -- | -- | 1.1914 to 1.3019, 1.5346 to 1.5858 | 14 | 1.191359 to 1.207849 | 1.301941 to 1.534618 |
| 7 | 45.25483 | -- | -- | -- | -- | 1.1093 to 1.2078 | 24 | none | 1.207849 to 1.379234, 1.498353 to 1.590129 |
| 8 | 57.01752 | -- | -- | 645.0796 | 1.8330 | 1.3792 to 1.4984, 1.5901 to 1.8330 | 7 | 1.379234 to 1.443839, 1.627959 to 1.747043 | 1.498353 to 1.590129 |
| 9 | 57.01752 | -- | -- | 574.7006 | 1.7470 | 1.3132 to 1.4438, 1.6280 to 1.7470 | 9 | 1.313181 to 1.357031, 1.627959 to 1.650603 | 1.443839 to 1.595575 |
| 10 | 50.79683 | -- | -- | 574.7006 | 1.6506 | 1.2548 to 1.3570, 1.5956 to 1.6506 | 12 | 1.254767 to 1.285598 | 1.357031 to 1.490431, 1.502265 to 1.595575 |
| 11 | 50.79683 | -- | -- | -- | -- | 1.1790 to 1.2856, 1.4904 to 1.5023 | 20 | 1.179033 to 1.230994 | 1.285598 to 1.490431 |
| 12 | 45.25483 | -- | -- | -- | -- | 1.1252 to 1.2310 | 24 | 1.125208 to 1.130704 | none |
| 13 | 40.31747 | -- | -- | -- | -- | 1.0519 to 1.1307 | 26 | none | 1.032861 to 1.051949 |
| 14 | 35.91879 | -- | -- | -- | -- | 0.9529 to 1.0329 | 27 | none | 0.930325 to 0.952852 |
| 15 | 32 | -- | -- | -- | -- | 0.8581 to 0.9303 | 29 | none | 0.930325 to 1.195918 |
| 16 | 50.79683 | -- | -- | -- | -- | 1.1959 to 1.3018 | 23 | 1.195918 to 1.223078 | none |
| 17 | 45.25483 | -- | -- | -- | -- | 1.1293 to 1.2231 | 25 | 1.129323 to 1.133403 | none |
| 18 | 40.31747 | -- | -- | -- | -- | 1.0394 to 1.1334 | 26 | none | 1.030182 to 1.039412 |
| 19 | 35.91879 | -- | -- | -- | -- | 0.9386 to 1.0302 | 27 | 0.938639 to 0.955157 | none |
| 20 | 32 | -- | -- | -- | -- | 0.8816 to 0.9552 | 29 | none | 0.825004 to 0.881576 |
| 21 | 25.39842 | -- | -- | 28.50876 | 0.8250 | 0.7738 to 0.8250 | 31 | none | 0.693956 to 0.773796 |
| 22 | 20.15874 | -- | -- | 22.62742 | 0.6940 | 0.6472 to 0.6940 | 33 | none | 0.552952 to 0.647211 |
| 23 | 16 | -- | -- | -- | -- | 0.5120 to 0.5530 | 36 | none | 0.552952 to 0.979654 |
| 24 | 35.91879 | -- | -- | -- | -- | 0.9797 to 1.0551 | 28 | none | 0.939663 to 0.979654 |
| 25 | 28.50876 | -- | -- | 32 | 0.9397 | 0.8678 to 0.9397 | 29 | none | 0.826380 to 0.867822 |
| 26 | 25.39842 | -- | -- | -- | -- | 0.7572 to 0.8264 | 31 | none | 0.690059 to 0.757228 |
| 27 | 20.15874 | -- | -- | -- | -- | 0.6426 to 0.6901 | 34 | none | 0.584941 to 0.642550 |
| 28 | 16 | -- | -- | -- | -- | 0.5435 to 0.5849 | 36 | none | 0.411813 to 0.543467 |
| 29 | 10.07937 | -- | -- | -- | -- | 0.3892 to 0.4118 | 40 | no range for 30 | -- |
| 30 | 8 | -- | -- | -- | -- | -- | 46 | no range for 30 and 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

### ss transistors, low resistors, 125 °C, 2.97 V

Record [`20261227-110830-8ae537e`](records/20261227-110830-8ae537e.md), 1472 points, 1375 s on the fleet.

- Top frequency on a lock range: **1.3309 GHz**, at load code 0.
- Lowest frequency reached without a gap from the top: **0.1696 GHz**, at load code 29.
- Gaps: 1.
  - From 0.1514 GHz (code 30) up to 0.1696 GHz (code 29): 18.2212 MHz that no code reaches on a lock range.
- Contains 2.578125 GHz: no; reaches down to 1.25 GHz: yes.

Codes 0 to 30 have a lock range; code 31 does not have one. 1058 points pass the provisional crossing and amplitude rule. The top is 1.3309 GHz at code 0 and 406 µA (the top-frequency bench: 1.3253 GHz at 512 µA). The minima lie between 11.3 µA (code 30) and 203 µA (code 0), the maxima lie between 12.7 µA (code 28) and 406 µA (codes 0 and 1). The spans break once, so the lowest frequency reached without a gap from the top is 0.1696 GHz, at code 29 and 25.4 µA; the stretch's 1.25 GHz is inside the interval, and the nominal 2.578125 GHz is not inside the interval, the top being 48.38 % under it. The 15 points outside the ratings are codes 29 and 30, from 323 to 2048 µA, where the tail devices' junctions are forward-biased by up to 0.707 mV; the take-off tail devices' junctions are forward-biased by up to 0.346 mV; counting them changes nothing.

| Code | First rule pass (uA) | Minimum at (uA) | There (GHz) | Maximum at (uA) | There (GHz) | Span of its lock ranges (GHz) | Points outside the ratings | Shared with code N+1 (GHz) | Gaps within this pair (GHz) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 71.83757 | 203.1873 | 1.1184 | 406.3747 | 1.3309 | 1.1184 to 1.3309 | 0 | 1.118359 to 1.275273 | none |
| 1 | 71.83757 | 181.0193 | 1.0638 | 406.3747 | 1.2753 | 1.0638 to 1.2753 | 0 | 1.063850 to 1.217824 | none |
| 2 | 64 | 181.0193 | 1.0042 | 362.0387 | 1.2178 | 1.0042 to 1.2178 | 0 | 1.004159 to 1.157874 | none |
| 3 | 57.01752 | 161.2699 | 0.9455 | 362.0387 | 1.1579 | 0.9455 to 1.1579 | 0 | 0.945487 to 1.112912 | none |
| 4 | 57.01752 | 161.2699 | 0.9006 | 322.5398 | 1.1129 | 0.9006 to 1.1129 | 0 | 0.900620 to 1.049391 | none |
| 5 | 50.79683 | 143.6751 | 0.8378 | 322.5398 | 1.0494 | 0.8378 to 1.0494 | 0 | 0.837818 to 0.985512 | none |
| 6 | 45.25483 | 143.6751 | 0.7721 | 287.3503 | 0.9855 | 0.7721 to 0.9855 | 0 | 0.772132 to 0.918665 | none |
| 7 | 40.31747 | 128 | 0.7028 | 256 | 0.9187 | 0.7028 to 0.9187 | 0 | none | 0.918665 to 0.947222 |
| 8 | 57.01752 | 161.2699 | 0.9472 | 322.5398 | 1.1413 | 0.9472 to 1.1413 | 0 | 0.947222 to 1.079609 | none |
| 9 | 57.01752 | 161.2699 | 0.8850 | 322.5398 | 1.0796 | 0.8850 to 1.0796 | 0 | 0.884983 to 1.015406 | none |
| 10 | 50.79683 | 143.6751 | 0.8192 | 287.3503 | 1.0154 | 0.8192 to 1.0154 | 0 | 0.819226 to 0.947258 | none |
| 11 | 45.25483 | 128 | 0.7528 | 256 | 0.9472 | 0.7528 to 0.9473 | 0 | 0.752810 to 0.898296 | none |
| 12 | 40.31747 | 128 | 0.7061 | 256 | 0.8983 | 0.7061 to 0.8983 | 0 | 0.706110 to 0.828320 | none |
| 13 | 35.91879 | 114.035 | 0.6353 | 228.0701 | 0.8283 | 0.6353 to 0.8283 | 0 | 0.635315 to 0.755650 | none |
| 14 | 32 | 90.50967 | 0.5640 | 203.1873 | 0.7557 | 0.5638 to 0.7557 | 0 | 0.563840 to 0.679960 | none |
| 15 | 25.39842 | 80.63495 | 0.4872 | 181.0193 | 0.6800 | 0.4872 to 0.6800 | 0 | none | 0.679960 to 0.756359 |
| 16 | 45.25483 | 128 | 0.7564 | 256 | 0.9295 | 0.7564 to 0.9310 | 0 | 0.756359 to 0.861295 | none |
| 17 | 40.31747 | 114.035 | 0.6872 | 228.0701 | 0.8590 | 0.6872 to 0.8613 | 0 | 0.687221 to 0.785913 | none |
| 18 | 35.91879 | 101.5937 | 0.6154 | 203.1873 | 0.7859 | 0.6154 to 0.7859 | 0 | 0.615404 to 0.711616 | none |
| 19 | 28.50876 | 90.50967 | 0.5414 | 181.0193 | 0.7116 | 0.5414 to 0.7116 | 0 | 0.541369 to 0.654264 | none |
| 20 | 25.39842 | 80.63495 | 0.4889 | 181.0193 | 0.6543 | 0.4889 to 0.6543 | 0 | 0.488923 to 0.574995 | none |
| 21 | 22.62742 | 64 | 0.4131 | 143.6751 | 0.5750 | 0.4131 to 0.5750 | 0 | 0.413135 to 0.488822 | none |
| 22 | 16 | 50.79683 | 0.3344 | 128 | 0.4888 | 0.3344 to 0.4888 | 0 | 0.334417 to 0.398813 | none |
| 23 | 12.69921 | 40.31747 | 0.2537 | 90.50967 | 0.3988 | 0.2537 to 0.3988 | 0 | none | 0.398813 to 0.545726 |
| 24 | 28.50876 | 90.50967 | 0.5457 | 181.0193 | 0.6892 | 0.5457 to 0.7098 | 0 | 0.545726 to 0.629646 | none |
| 25 | 25.39842 | 71.83757 | 0.4695 | 161.2699 | 0.6093 | 0.4695 to 0.6296 | 0 | 0.469484 to 0.541200 | none |
| 26 | 20.15874 | 64 | 0.3913 | 128 | 0.5263 | 0.3913 to 0.5412 | 0 | 0.391332 to 0.441710 | none |
| 27 | 14.25438 | 45.25483 | 0.3101 | 16 | 0.4417 | 0.3101 to 0.4417 | 0 | 0.310058 to 0.371750 | none |
| 28 | 11.31371 | 35.91879 | 0.2532 | 12.69921 | 0.3718 | 0.2532 to 0.3718 | 0 | 0.253237 to 0.267304 | none |
| 29 | 8 | 25.39842 | 0.1696 | 57.01752 | 0.2673 | 0.1696 to 0.2673 | 1 | none | 0.151373 to 0.169594 |
| 30 | 8 | 11.31371 | 0.0852 | 32 | 0.1514 | 0.0852 to 0.1514 | 14 | no range for 31 | -- |
| 31 | none | -- | -- | -- | -- | -- | 0 | -- | -- |

## What the codes do

- **The codes are not in frequency order.** Codes 8, 16 and 24 are faster than codes 7, 15 and 23 at every corner recorded: at the typical corner code 7's span tops out at 1.7798 GHz and code 8's at 2.0940 GHz, code 15's at 1.3575 and code 16's at 1.7895, code 23's at 0.8085 and code 24's at 1.3555. A code turns the fingers of its set bits off, and turning off the eight fingers of bit 3 or the sixteen of bit 4 costs less resistance than turning off the lighter fingers of the bits below it, because in ngspice the multi-finger PMOS devices conduct about half of what the same fingers conduct as single-finger devices ([`upstream-typical-point`](../upstream-typical-point/README.md)). At the typical corner, the highest rated frequency of code 23 is 0.8085055 GHz at 181.0193 µA. The lowest for code 24 is 0.8960972 GHz at 114.035 µA. This leaves 87.5917 MHz between them. Code 22 covers the entire gap on its lock ranges, so the corner remains continuous. Among codes 0 to 30 at this corner, 23 and 24 are the only consecutive pair without a shared frequency.
- **Most codes have a minimum and a maximum in tail current; the exceptions are named here.** From its onset a code's frequency typically falls to a minimum, rises to a maximum, and falls slowly above it. The minimum lies between 11.3 µA (code 30, at the slowest corner) and 228 µA (codes 0 to 3 and 8, at the slow process with low resistors, cold, at 3.30 V); the maximum between 8.98 µA (code 29, at the slow process with low resistors, at 25 °C, at 2.97 V) and 1625 µA (code 0, at the typical process hot, which the typical process hot at 2.97 V, three corners of the typical process with skewed resistors and four of the fast process, with typical resistors, hot, and with high resistors, at 25 °C and hot, reach too), and at the fast process hot at 3.63 V codes 0 to 4 have no maximum inside the grid: their frequency is still rising at 2048 µA, as are codes 0 to 2 at the typical process hot at 3.30 V and codes 0 and 1 at 3.63 V, and code 0 at the slow process hot at 3.63 V (the one maximum the tables give code 0 at 3.30 V, at 80.6 µA, [is not supported](#hot-first-pass-replay)); at the typical process with low resistors, hot at 3.30 V, code 0 has no maximum inside the grid either, still rising at 2048 µA, with high resistors, hot at 2.97 V, codes 0 and 1 and, hot at 3.30 V, codes 0 to 3, and at the fast process with typical resistors, cold at 3.63 V, codes 29 and 30. With typical resistors the fast process has no maximum inside the grid for codes 28 to 30 at 25 °C at 3.63 V, for codes 1, 2, 4 and 8 hot at 2.97 V, for codes 0, 1, 3, 4 and 8 hot at 3.30 V and for codes 1 to 3, 29 and 30 hot at 3.63 V; with high resistors, for codes 29 and 30 cold at 3.63 V, for code 30 at 25 °C at 3.63 V, for codes 0, 1, 3, 4, 8 and 9 hot at 2.97 V, for codes 1 to 3, 5, 8 and 9 hot at 3.30 V and for codes 0, 2 to 4, 8, 28 and 30 hot at 3.63 V; and codes 15 and 19 to 30 have no minimum at the fast process with typical resistors at 25 °C and hot at 3.63 V, codes 21 to 23 and 26 to 30 with high resistors cold at 3.63 V, codes 21 to 23 and 25 to 30 with high resistors at 25 °C and hot at 3.63 V. At the fast process hot at 2.97 V codes 0 to 3 have no maximum inside the grid either, code 0 still rising at 2048 µA, with the one maximum its table gives it a grid point above its onset. At the fast process hot at 3.30 V codes 0 to 4 have no maximum inside the grid either, code 0 still rising at 2048 µA. At the typical process at 3.63 V, where the low-current points are outside the ratings (below), codes 21 to 23, 26, 27 and 29 have no maximum inside the grid at 25 °C, codes 22, 23, 28 and 29 none cold and codes 20 to 23, 25 and 29 none hot (besides codes 0 and 1); codes 7, 12 to 15 and 17 to 29 have no minimum at 25 °C or cold, and codes 12 to 15 and 17 to 29 none hot, where code 7 has one at 143.7 µA; at the slow process at 25 °C and 3.63 V, where the low-current points are also outside the ratings, codes 15, 20 to 22, 25 and 28 have no maximum inside the grid and codes 5 to 7 and 10 to 29 no minimum; at the slow process cold at 3.63 V, codes 21, 23, 26 and 27 have no maximum inside the grid and codes 5 to 7 and 10 to 29 no minimum; at the slow process hot at 3.63 V, codes 14, 18, 19, 21, 22, 24 and 26 to 28 (besides code 0) have no maximum inside the grid and codes 5 to 7 and 9 to 29 no minimum; at the fast process at 25 °C and 3.63 V, codes 22, 23, 26 to 28 and 30 have no maximum inside the grid and codes 14, 15 and 18 to 30 no minimum; at the typical process with low resistors at 3.63 V, where the low-current points are also outside the ratings, codes 21 to 23 and 25 to 29 have no maximum inside the grid cold, codes 15 and 19 to 29 none at 25 °C and codes 0, 1, 13 to 15 and 18 to 29 none hot, and codes 6, 7 and 11 to 29 no minimum cold, codes 6, 7 and 10 to 29 none at 25 °C and hot; at the typical process with high resistors at 3.63 V, codes 23, 28 and 29 have no maximum inside the grid cold, codes 23 and 27 to 29 none at 25 °C and codes 0 to 4, 21 to 23 and 26 to 29 none hot, and codes 14, 15 and 18 to 29 no minimum cold, codes 13 to 15 and 18 to 29 none at 25 °C and hot; at the fast process with typical resistors, cold at 3.63 V, codes 29 and 30 have no maximum inside the grid and codes 15, 20 to 23 and 25 to 30 no minimum. At the slow process with typical resistors at 3.63 V, where the low-current points are also outside the ratings, codes 13 to 15, 18 to 20, 22, 24 to 26 and 29 have no maximum inside the grid at 25 °C, codes 15, 20 to 22, 25, 27 and 29 none cold and codes 7, 13, 16 to 20, 23 and 24 none hot, and codes 3 to 29 have no minimum at 25 °C and hot and codes 4 to 7 and 9 to 29 none cold. The lock range a loop would use is the rising stretch between the two; the falling stretch below the minimum lies under the code's maximum in frequency at every corner recorded, so it adds nothing to the span.
- **The first rule pass moves with the corner more than the minimum does.** A first pass of the provisional rule is not by itself a sustained oscillation: code 0's at the typical process hot at 3.30 V [rings down](#hot-first-pass-replay). The lowest current at which code 0 passes the rule is 36 µA at the slow process and at the typical process with high resistors, cold, at all three supplies, and at the fast process with high resistors, cold, at all three supplies; 40 µA at the slow process with typical resistors, cold, at 2.97 V and 3.30 V; 45 µA at the typical process cold, the slow process with typical resistors, cold, at 3.63 V, the slow process at 25 °C and the fast process with typical resistors, cold, at all three supplies, and at the typical process with high resistors at 25 °C, at 2.97 V and 3.30 V, and at the fast process with high resistors at 25 °C at 2.97 V, and at the slow process with typical resistors at 25 °C at 2.97 V; 51 µA at the typical process with low resistors, cold at 2.97 V, with high resistors at 25 °C and 3.63 V, and at the fast process with high resistors at 25 °C, at 3.30 V and 3.63 V, and at the slow process with low resistors, cold, at 2.97 V and 3.30 V; 57 µA at the typical process at 25 °C and the fast process with low resistors, cold, at all three supplies, at the slow process hot at 2.97 V and 3.30 V, at the typical process with low resistors, cold at 3.30 V and 3.63 V, with high resistors, hot at 2.97 V, at the fast process with typical resistors at 25 °C, at 2.97 V and 3.30 V, and at the slow process with typical resistors at 25 °C at 3.63 V, and at the slow process with low resistors, cold, at 3.63 V; 64 µA at the slow process hot at 3.63 V, at the slow process with typical resistors, hot, at 2.97 V and 3.63 V, at the typical process with low resistors at 25 °C and 2.97 V, with high resistors, hot at 3.30 V and 3.63 V, at the fast process with typical resistors at 25 °C at 3.63 V, and with high resistors, hot, at 2.97 V and 3.30 V, and at the slow process with low resistors, at 25 °C at 2.97 V and 3.30 V; 72 µA at the typical process hot and the fast process with low resistors at 25 °C, at 2.97 V and 3.30 V, at the typical process with low resistors at 25 °C, at 3.30 V and 3.63 V, and at the fast process with typical resistors, hot, at 2.97 V, and with high resistors, hot, at 3.63 V, and at the slow process with typical resistors, hot, at 3.30 V, and at the slow process with low resistors, at 25 °C at 3.63 V, hot, at 2.97 V; 81 µA at the typical process hot at 3.63 V, at the fast process with typical resistors, hot, at 3.30 V, at the fast process with low resistors at 25 °C and 3.63 V, at the typical process with low resistors, hot at 2.97 V, and at the fast process with typical resistors, hot, at 3.63 V; 91 µA at the fast process with low resistors, hot at 2.97 V, and the typical process with low resistors, hot at 3.30 V; 102 µA at the fast process with low resistors, hot at 3.30 V, and the typical process with low resistors, hot at 3.63 V; and 114 µA at the fast process with low resistors, hot at 3.63 V; its minimum moves only between 102 µA and 203 µA over the same corners. Code 30 passes at 8 µA, the grid's lowest current, at every corner; code 29 first passes below 14.25 µA at every corner, code 28 at the slow process corners at 2.97 V and 3.30 V, at the slow process cold at 3.63 V, at the slow process with typical resistors, cold at 2.97 V and 3.30 V, at 25 °C at 2.97 V and 3.30 V, and hot at 2.97 V and 3.30 V, at the slow process with low resistors, cold, at 2.97 V, at 25 °C at 2.97 V, hot, at 2.97 V, at the typical process hot at 2.97 V, and at the typical process with high resistors at 2.97 V, at all three temperatures, and code 23 at eight of the nine slow process corners (not hot at 3.63 V), at the slow process with typical resistors, cold at 2.97 V and 3.30 V, at 25 °C at 2.97 V and 3.30 V, and hot at 2.97 V, at the slow process with low resistors, cold, at 2.97 V and 3.30 V, at 25 °C at 2.97 V, hot, at 2.97 V, and at the typical process with high resistors at 2.97 V, cold and at 25 °C; no other code passes below 14.25 µA at any corner recorded. A first pass at 14.25438 µA itself, the grid point these two decimals stand for, is not counted as below it. The first passing point's differential amplitude, taken over the whole window, is between 1 and 138 mV.
- **Codes 30 and 29 part at fifty-four of the seventy-nine corners.** Their spans overlap at the typical corner, at the typical process cold at 3.30 V, at the typical process hot at 3.30 V and at the fast process cold at 2.97 V and 3.30 V, at the fast process at 25 °C, at 2.97 V and 3.30 V, at the fast process hot at 2.97 V and 3.30 V, at the typical process with low resistors, hot, at 3.30 V, with high resistors, cold, at 25 °C and hot, at 3.30 V, and at the fast process with typical resistors, cold, at 2.97 V and 3.30 V, at 25 °C at 2.97 V and 3.30 V and hot, at 2.97 V and 3.30 V, and with high resistors, cold, at 2.97 V and 3.30 V, at 25 °C at 2.97 V and 3.30 V and hot at 2.97 V and 3.30 V, and miss each other by 5.0 MHz (typical process hot), 16.3 MHz (slowest corner), 15.1 MHz (typical process at 25 °C and 2.97 V), 18.8 MHz (typical process cold at 2.97 V), 28.4 MHz (slow process cold), 13.5 MHz (slow process at 25 °C and 3.30 V), 24.4 MHz (slow process at 25 °C and 2.97 V), 15.6 MHz (slow process cold at 3.30 V), 7.3 MHz (slow process hot at 3.30 V), 24.0 MHz (typical process with low resistors, cold at 2.97 V), 6.1 MHz (cold at 3.30 V), 18.0 MHz (at 25 °C at 2.97 V), 1.7 MHz (at 25 °C at 3.30 V), 7.5 MHz (hot at 2.97 V), 14.7 MHz (typical process with high resistors, cold at 2.97 V), 10.9 MHz (at 25 °C at 2.97 V), 2.6 MHz (hot at 2.97 V) and 31.5 MHz (slow process with typical resistors, cold at 2.97 V), 21.6 MHz (cold at 3.30 V), 26.3 MHz (at 25 °C at 2.97 V), 16.0 MHz (at 25 °C at 3.30 V), 17.6 MHz (hot at 2.97 V) and 8.9 MHz (hot at 3.30 V), 35.3 MHz (slow process with low resistors, cold at 2.97 V), 24.4 MHz (slow process with low resistors, cold at 3.30 V), 27.3 MHz (slow process with low resistors, at 25 °C at 2.97 V), 19.0 MHz (slow process with low resistors, at 25 °C at 3.30 V), 18.2 MHz (slow process with low resistors, hot at 2.97 V); at the typical process at 3.63 V, at 25 °C, cold and hot, code 30 has no rated lock range at all: 45 of its 46 sustained points are outside the ratings, and the one inside, at 8 µA, stands alone, as at the typical process with low resistors and with high resistors at 3.63 V, at all three temperatures each; at the slow process at 25 °C, cold and hot at 3.63 V, and with typical resistors at 25 °C, cold and hot at 3.63 V, all 46 of its sustained points are outside the ratings. At the fast process's three corners with low resistors at 3.63 V, its three with typical resistors and its three with high resistors, their rising ranges are among the points outside the ratings (next bullet), and what is left of them misses by 193 MHz and more. At those nine corners, interruptions within a code also leave gaps. The continuous rated interval from the top ends at 1.0134 GHz at −40 °C, 0.9959 GHz at 25 °C and 1.0241 GHz at 125 °C with low resistors, at 0.9441, 0.7598 and 0.9756 GHz cold, at 25 °C and hot with typical resistors, and at 0.7990, 0.7256 and 0.8242 GHz cold, at 25 °C and hot with high resistors. Counting every oscillating point extends those intervals to 0.2635, 0.2288, 0.1946, 0.2614, 0.2266, 0.1934, 0.2575, 0.2247 and 0.1924 GHz, respectively.
- **The take-off outputs exceed the supply on the fast process at 3.63 V -- with low resistors at all three temperatures, with typical resistors and with high resistors, cold, at 25 °C and hot -- on the typical process at 3.63 V, on the typical process with low resistors and with high resistors at 3.63 V, at all three temperatures each, and at the slow process at 25 °C, cold and hot at 3.63 V, with high resistors and with typical resistors.** At all nine of its corners at 3.63 V the drains of the take-off pair, the `clk` outputs, reach 3.6367 to 3.6384 V on the codes whose loop swing is largest, 6.7 to 8.4 mV above the 3.63 V supply, which is also the rating (DR-008), and at the typical process at 3.63 V they reach 3.6407 V at 25 °C, 3.6414 V cold and 3.6396 V hot, 10.7, 11.4 and 9.6 mV above it, and at the slow process at 25 °C and 3.63 V they reach 3.6440 V, 14.0 mV above it, and at the slow process cold at 3.63 V they reach 3.6449 V, 14.9 mV above it, and at the slow process hot at 3.63 V they reach 3.6427 V, 12.7 mV above it; with typical resistors the slow process's reach 3.6441 V at 25 °C, 3.6449 V cold and 3.6429 V hot, 14.1, 14.9 and 12.9 mV above it; with low resistors the typical process's reach 3.6415 V cold, 3.6408 V at 25 °C and 3.6397 V hot, 11.5, 10.8 and 9.7 mV above it, with high resistors 3.6414, 3.6406 and 3.6396 V, 11.4, 10.6 and 9.6 mV above it; at the other fifty-three corners no take-off output exceeds 3.63 V. At the typical, the slow and the typical-process corners the tail node's junction is forward-biased by 0.07 to 2.17 mV at the highest currents of codes 22 to 30 -- at the slow process with typical resistors, cold at 2.97 V, 2.17 mV over codes 23 and 27 to 30, cold at 3.30 V, 1.99 mV over codes 29 and 30, at 25 °C at 2.97 V, 1.5 mV over codes 28 to 30, and at 25 °C at 3.30 V, 1.34 mV over codes 29 and 30 -- and at the fast process cold at 2.97 V and 3.30 V and the fast process at 25 °C, at 2.97 V and 3.30 V, with high resistors, cold and at 25 °C at 2.97 V and cold at 3.30 V, and with typical resistors at 25 °C at 3.30 V, by up to 0.024 to 0.83 mV at the highest currents of code 30, at the typical process with low resistors, cold at 2.97 V and 3.30 V, at 25 °C at 2.97 V and 3.30 V and hot at 2.97 V, with high resistors at the same five corners, and at the fast process with typical resistors, cold at 2.97 V and 3.30 V and at 25 °C at 2.97 V, by up to 0.18 to 1.46 mV at the highest currents of codes 29 and 30, and over codes 5 to 7 and 10 to 30 at the slow process at 25 °C and cold at 3.63 V, and over codes 5 to 7 and 9 to 30 at the slow process hot at 3.63 V, at the fastest corner by up to 0.4 mV, and at the typical process at 3.63 V by up to 0.54 mV at 25 °C and 1.1 mV cold over the points named above.
- **Code 31 never oscillates.** With every finger off the loop loads have no path to the supply; its differential output stays within a nanovolt of itself at all 46 currents of every corner.

## The typical corner repeats `upstream-typical-point`

Load codes 0 and 1 at tt, typical resistors, 25 °C and 3.3 V: this bench against record [`20261205-120106-a62e0e9`](../upstream-typical-point/records/20261205-120106-a62e0e9.md) of issue #5, which measures 50 periods in 20 ns to 60 ns at a 4.166666666 ps step; this bench measures 5 periods in 20 ns to 90 ns at a 3.125 ps step.

| Load code | Tail current set | `upstream-typical-point` (GHz) | This bench (GHz) | Change |
|---|---|---|---|---|
| 0 | 64u | 1.6552 | 1.6553 | +66 ppm |
| 0 | 80.63495u | 1.6139 | 1.6140 | +60 ppm |
| 0 | 101.5937u | 1.5841 | 1.5842 | +50 ppm |
| 0 | 128u | 1.5662 | 1.5663 | +46 ppm |
| 0 | 161.2699u | 1.5582 | 1.5582 | +39 ppm |
| 0 | 203.1873u | 1.5648 | 1.5649 | +37 ppm |
| 0 | 256u | 1.6278 | 1.6279 | +60 ppm |
| 0 | 322.5398u | 1.7717 | 1.7719 | +89 ppm |
| 0 | 406.3747u | 1.9631 | 1.9634 | +121 ppm |
| 0 | 512u | 2.1806 | 2.1810 | +150 ppm |
| 0 | 645.0796u | 2.3132 | 2.3136 | +150 ppm |
| 0 | 812.7493u | 2.3128 | 2.3132 | +139 ppm |
| 0 | 1024u | 2.3109 | 2.3112 | +129 ppm |
| 1 | 64u | 1.6066 | 1.6067 | +62 ppm |
| 1 | 80.63495u | 1.5664 | 1.5665 | +56 ppm |
| 1 | 101.5937u | 1.5375 | 1.5375 | +50 ppm |
| 1 | 128u | 1.5193 | 1.5194 | +42 ppm |
| 1 | 161.2699u | 1.5100 | 1.5100 | +34 ppm |
| 1 | 203.1873u | 1.5173 | 1.5174 | +35 ppm |
| 1 | 256u | 1.5891 | 1.5892 | +58 ppm |
| 1 | 322.5398u | 1.7383 | 1.7385 | +88 ppm |
| 1 | 406.3747u | 1.9305 | 1.9308 | +115 ppm |
| 1 | 512u | 2.1461 | 2.1464 | +145 ppm |
| 1 | 645.0796u | 2.2520 | 2.2523 | +140 ppm |
| 1 | 812.7493u | 2.2493 | 2.2495 | +128 ppm |
| 1 | 1024u | 2.2473 | 2.2476 | +117 ppm |

This bench reads 34 to 150 ppm higher at the 26 shared points. For code 0's six of them the top-frequency bench, with 10 periods at this same step, read 66 to 151 ppm higher ([`max-frequency-pfet-fingers`](../max-frequency-pfet-fingers/README.md)): five averaged periods read the same frequency as fifty, and the difference is the time step's, which raises a frequency when it is halved.

## The grid and the window, and the scouting that chose them

The grid and the window were chosen from a scouting run at the typical corner on 2026-12-07 that recorded nothing (`--no-write`: the fleet admitted one of its four jobs, 176 of 704 points, at three points per octave) and from single-point local probes below 16 µA. It showed that codes 23 to 30 oscillate at 16 µA, that code 30 still oscillates at 6.35 µA with an amplitude of 33 mV, that its frequency falls to 0.163 GHz at 16 µA, and that the envelope is settled by 10 ns for the slowest and the fastest points. From that the grid runs from 8 µA, where only code 30 still oscillates at the typical corner, in six steps per octave to 1024 µA, then in the upstream's three to 2048 µA; and the window counts five periods in 70 ns, a floor of 71.4 MHz, which the slowest frequency in the records, 0.0845 GHz, clears by 13 MHz. No point of the records holds an amplitude without a frequency, so nothing fell below the floor. The records confirm the scouting where they overlap it.

## What is in the bench

- **The circuit** is [`max-frequency-pfet-fingers`](../max-frequency-pfet-fingers/README.md)'s, card for card: the two diode-connected bias mirrors fed by current sources, the 5 µA start-up kick at 1 ns across stage 2's outputs, the four 1 GΩ resistors and the ring. The bias parameter is `tail_current`; a test pins each card to that bench.
- **Every load code, 0 to 31**, applied as the five bits the export computes (`load_code_bits()` in `design/export_netlist.py`): a bit of 0 holds its PMOS fingers on, 1 holds them off.
- **The sweep** is 46 tail currents: six points per octave from 8 µA to 1024 µA -- twice the resolution of the upstream's `.STEP OCT vco_tail_current 4u 1024u 3`, whose every point from 8 µA up is one of the six -- and then that step's own three points per octave on to 2048 µA.
- **The measurement**: 5 averaged rising zero-crossing periods of `v(clk_0) − v(clk_2)` from the first crossing after 20 ns; amplitude is half the peak-to-peak over the same 20 ns to 90 ns window; each stage's delivered loop-tail current is averaged over it. A point is sustained with at least 6 crossings in the window and an amplitude of at least 1 mV; otherwise it is recorded without a frequency.
- **The time step** is 3.125 ps, 80 steps per cycle at 4 GHz. The fastest point recorded is 3.6599 GHz at ff transistors, low resistors, −40 °C, 3.63 V, which gives 87 steps per cycle.
- **One record per corner**, by `harness.cli point`: 1472 points, run as two fleet jobs for the six records here, a slicing that no longer fits the fleet (above), and as one job of eight workers, `--num-threads 1` and the compact evidence form for every record taken from 2026-12-26 on. The six keep each point's raw log; the later ones keep one `corners/<record-id>/points.txt` (the evidence form, above).
- **The stress block** is `upstream-typical-point`'s: 46 devices, each against its PDK rating over the whole transient, start-up and kick included (DR-008).
