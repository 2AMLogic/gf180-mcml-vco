# coarse-code-continuity

Whether the coarse load codes give continuous tuning, and whether the tuning slope keeps one sign over the range a loop would use, at the corners of the matrix recorded so far (issue #7), at schematic level: the exported netlist with the switched PMOS load fingers ([`design/netlist/vco_core_pfet_fingers.spice`](../../design/netlist/vco_core_pfet_fingers.spice), the upstream schematic as drawn) at every load code from 0 to 31, each over 46 tail currents. 17 of the 135 corners are recorded, one record each: tt, typical resistors, 25 °C, 3.30 V; ss, high resistors, 125 °C, 2.97 V; ff, low resistors, −40 °C, 3.63 V; ss, high resistors, −40 °C, 2.97 V; ff, low resistors, 125 °C, 3.63 V; tt, typical resistors, 125 °C, 2.97 V; tt, typical resistors, −40 °C, 2.97 V; tt, typical resistors, −40 °C, 3.30 V; tt, typical resistors, 25 °C, 3.63 V; tt, typical resistors, −40 °C, 3.63 V; tt, typical resistors, 25 °C, 2.97 V; tt, typical resistors, 125 °C, 3.30 V; tt, typical resistors, 125 °C, 3.63 V, which completes the row of tt transistors and typical resistors; ss, high resistors, 25 °C, 3.30 V; ss, high resistors, 25 °C, 2.97 V; ss, high resistors, 25 °C, 3.63 V; ss, high resistors, -40 °C, 3.30 V. The fastest of them is recorded a second time at the manifest's step and once at half of it, for the time-step check. The other 118 are not yet run, and nothing on this page says anything about them. Everything here is schematic level, with no layout parasitics, and not a spec result: the [spec](../../spec/target-spec.md) rows 4 and 5 name the extracted netlist, which is issue #8. [`diagnostics/tuning_continuity.py`](diagnostics/tuning_continuity.py) reads each record into every code's lock ranges (DR-006), the tail currents between which the slope changes sign, whether the codes' frequency spans meet, and the lowest frequency reached without a gap from the corner's top (DR-005).

**In two lines.** Under the bench’s provisional counting rule, at seventeen corners -- the typical corner, the slowest corner, the fastest corner, the slow process cold, the fast process hot, the typical process hot, the typical process cold at 2.97 V, the typical process cold at 3.30 V, the typical process cold at 3.63 V, the typical process at 25 °C and 3.63 V, the typical process at 25 °C and 2.97 V, the typical process hot at 3.30 V, the typical process hot at 3.63 V, the slow process at 25 °C and 3.30 V, the slow process at 25 °C and 2.97 V, the slow process at 25 °C and 3.63 V and the slow process cold at 3.30 V -- every code from 0 to 30 has a lock range at thirteen of them, with a minimum and a maximum in tail current, and code 31 never oscillates; at the typical process at 3.63 V, at 25 °C, cold and hot, code 30 has no rated lock range, 354 points at 25 °C and 311 cold of codes 7, 12 to 15 and 17 to 30 and 388 points hot of codes 12 to 30 are outside the ratings, the take-off outputs reaching 3.6407, 3.6414 and 3.6396 V, 10.7, 11.4 and 9.6 mV above the supply, so the rated span from the top ends at 0.8530, 0.9496 and 0.6889 GHz, in three gaps each, and counting those points the corners are continuous down to 0.1758, 0.2022 and 0.1490 GHz. The slow process at 25 °C and 3.63 V is of the same kind: code 30 has no rated lock range, 474 points of codes 5 to 7 and 10 to 30 are outside the ratings, the take-off outputs reaching 3.6440 V, 14.0 mV above the supply, so the rated span from the top ends at 0.7776 GHz, in four gaps, and counting those points the corner is continuous down to 0.2625 GHz. At the typical corner the combined span runs from 2.3152 GHz down to 0.1559 GHz without a gap, although the rated spans of codes 23 and 24 miss each other by 87.6 MHz; at the typical process cold at 3.30 V from 2.5227 GHz down to 0.1803 GHz; at the typical process hot at 3.30 V from 2.0683 GHz down to 0.1309 GHz, with no oscillating point outside the ratings. At each of the other ten, codes 30 and 29 do not meet: by 5.0 to 28.4 MHz at the eight slow and typical-process corners, where the lowest frequency reached without a gap from the top is 0.1677 to 0.3026 GHz, and by more at the two fast corners, where 235 and 297 points of codes 14 to 30 are outside the ratings -- the take-off outputs ring up to 8 mV above the 3.63 V supply -- and the lowest such frequencies are 1.0134 GHz at −40 °C and 1.0241 GHz at 125 °C; counting those points, the fast corners are continuous down to 0.2635 and 0.1946 GHz. The nominal 2.578125 GHz is inside the interval only at the two fast corners and at the typical process cold at 3.63 V.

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

Every record's status is `fail`, and that is a result, not a broken run: each corner has points where a device is outside its PDK rating (DR-008), and a point outside a rating fails the record. They are of two kinds. Code 31, every finger off, never oscillates at any corner: with no path from the loop loads to the supply its loop nodes float, and the solver leaves stage 2's outputs 3 to 19 mV below ground, which forward-biases two of its junctions by that much against a rating of 0 V (the harness allows 1 µV). Its 46 points fail at every corner; they are not operating points. The others are oscillating points, listed per corner below and left out of every lock range; each corner's reading says what counting them would change.

### Coverage of the matrix

One cell per PVT combination of the 135 (5 transistor sections × 3 resistor sections × 3 temperatures × 3 supplies), printed by `readme_corners.py --coverage` over the bench's finished records at the manifest's own maximum time step. A cell links the earliest complete record of its corner; `--` is a corner not yet recorded.

| Transistor | Resistor | −40 °C, 2.97 V | −40 °C, 3.30 V | −40 °C, 3.63 V | 25 °C, 2.97 V | 25 °C, 3.30 V | 25 °C, 3.63 V | 125 °C, 2.97 V | 125 °C, 3.30 V | 125 °C, 3.63 V |
|---|---|---|---|---|---|---|---|---|---|---|
| tt | typical | [`20261226-160625-8f35a9e`](records/20261226-160625-8f35a9e.md) | [`20261226-163043-8f35a9e`](records/20261226-163043-8f35a9e.md) | [`20261226-184751-9cf335f`](records/20261226-184751-9cf335f.md) | [`20261226-192158-9cf335f`](records/20261226-192158-9cf335f.md) | [`20261207-010914-d87033f`](records/20261207-010914-d87033f.md) | [`20261226-171826-8f35a9e`](records/20261226-171826-8f35a9e.md) | [`20261207-012200-4ace1cb`](records/20261207-012200-4ace1cb.md) | [`20261226-195720-7d3b7f4`](records/20261226-195720-7d3b7f4.md) | [`20261226-202522-7d3b7f4`](records/20261226-202522-7d3b7f4.md) |
| tt | min | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| tt | max | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| ff | typical | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| ff | min | -- | -- | [`20261207-010915-d87033f`](records/20261207-010915-d87033f.md) | -- | -- | -- | -- | -- | [`20261207-012201-4ace1cb`](records/20261207-012201-4ace1cb.md) |
| ff | max | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| ss | typical | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| ss | min | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| ss | max | [`20261207-012202-4ace1cb`](records/20261207-012202-4ace1cb.md) | [`20261226-231927-01682fd`](records/20261226-231927-01682fd.md) | -- | [`20261226-220451-01682fd`](records/20261226-220451-01682fd.md) | [`20261226-214427-01682fd`](records/20261226-214427-01682fd.md) | [`20261226-222420-01682fd`](records/20261226-222420-01682fd.md) | [`20261207-010916-d87033f`](records/20261207-010916-d87033f.md) | -- | -- |
| fs | typical | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| fs | min | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| fs | max | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| sf | typical | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| sf | min | -- | -- | -- | -- | -- | -- | -- | -- | -- |
| sf | max | -- | -- | -- | -- | -- | -- | -- | -- | -- |

**17 of 135 corners recorded**, each by the earliest completed record of its PVT combination at the manifest's maximum time step.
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

In a printed section, the paragraph's "minima lie" and "maxima lie" clauses place each code as the section's code table does (its deepest minimum, its highest maximum), so a maximum one grid point above the code's onset counts. The maxima ranges written by hand below, in the corner sections and in [What the codes do](#what-the-codes-do), leave such a maximum out. That affects eight of the seventeen corners: code 28 at ss, −40 °C (12.7 µA), code 28 at ff, −40 °C (20.16 µA), code 29 at ff, 125 °C (14.3 µA), whose section gives no maxima range, code 28 at tt, 25 °C, 3.63 V (18 µA), code 27 at tt, −40 °C, 3.63 V (20.16 µA), code 28 at tt, 125 °C, 3.63 V (18 µA), code 28 at ss, 25 °C, 2.97 V (12.7 µA) and codes 23, 26, 27 and 29 at ss, 25 °C, 3.63 V (14.25, 22.63, 17.96 and 10.08 µA). Compare a printed maxima range with a hand-written one with that difference in mind.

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

The top frequency is the highest frequency on any code's lock range; at ten corners where the two benches' peaks sit at the same tail current it equals the top-frequency bench's exactly, and at the other seven the difference is the grid: this bench's six points per octave find a peak the top-frequency bench's three per octave never sampled. The last three columns are about the oscillating points outside the PDK ratings.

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

## What the codes do

- **The codes are not in frequency order.** Codes 8, 16 and 24 are faster than codes 7, 15 and 23 at every corner recorded: at the typical corner code 7's span tops out at 1.7798 GHz and code 8's at 2.0940 GHz, code 15's at 1.3575 and code 16's at 1.7895, code 23's at 0.8085 and code 24's at 1.3555. A code turns the fingers of its set bits off, and turning off the eight fingers of bit 3 or the sixteen of bit 4 costs less resistance than turning off the lighter fingers of the bits below it, because in ngspice the multi-finger PMOS devices conduct about half of what the same fingers conduct as single-finger devices ([`upstream-typical-point`](../upstream-typical-point/README.md)). At the typical corner, the highest rated frequency of code 23 is 0.8085055 GHz at 181.0193 µA. The lowest for code 24 is 0.8960972 GHz at 114.035 µA. This leaves 87.5917 MHz between them. Code 22 covers the entire gap on its lock ranges, so the corner remains continuous. Among codes 0 to 30 at this corner, 23 and 24 are the only consecutive pair without a shared frequency.
- **Every code has a minimum and a maximum in tail current.** From its onset a code's frequency falls to a minimum, rises to a maximum, and falls slowly above it. The minimum lies between 11.3 µA (code 30, at the slowest corner) and 203 µA (codes 0 and 1, at the fast process hot); the maximum between 28.5 µA (code 30, at the slowest corner) and 1625 µA (code 0, at the typical process hot), and at the fast process hot codes 0 to 4 have no maximum inside the grid: their frequency is still rising at 2048 µA, as are codes 0 to 2 at the typical process hot at 3.30 V and codes 0 and 1 at 3.63 V (the one maximum the tables give code 0 at 3.30 V, at 80.6 µA, [is not supported](#hot-first-pass-replay)). At the typical process at 3.63 V, where the low-current points are outside the ratings (below), codes 21 to 23, 26, 27 and 29 have no maximum inside the grid at 25 °C, codes 22, 23, 28 and 29 none cold and codes 20 to 23, 25 and 29 none hot (besides codes 0 and 1); codes 7, 12 to 15 and 17 to 29 have no minimum at 25 °C or cold, and codes 12 to 15 and 17 to 29 none hot, where code 7 has one at 143.7 µA; at the slow process at 25 °C and 3.63 V, where the low-current points are also outside the ratings, codes 15, 20 to 22, 25 and 28 have no maximum inside the grid and codes 5 to 7 and 10 to 29 no minimum. The lock range a loop would use is the rising stretch between the two; the falling stretch below the minimum lies under the code's maximum in frequency at every corner recorded, so it adds nothing to the span.
- **The first rule pass moves with the corner more than the minimum does.** A first pass of the provisional rule is not by itself a sustained oscillation: code 0's at the typical process hot at 3.30 V [rings down](#hot-first-pass-replay). The lowest current at which code 0 passes the rule is 36 µA at the slow process cold, at 2.97 V and 3.30 V, 45 µA at the typical process cold and the slow process at 25 °C, 57 µA at the typical process at 25 °C and at the slowest and the fastest corners, 72 µA at the typical process hot at 2.97 V and 3.30 V, 80.6 µA at the typical process hot at 3.63 V, and 114 µA at the fast process hot; its minimum moves only between 128 µA and 203 µA over the same corners. Code 30 passes at 8 µA, the grid's lowest current, at every corner; code 29 first passes below 14.25 µA at every corner, code 28 at the slow process corners at 2.97 V and 3.30 V and the typical process hot, and code 23 at the six slow process corners, and no other code passes below 14.25 µA at any corner recorded. The first passing point's differential amplitude, taken over the whole window, is between 1 and 138 mV.
- **Codes 30 and 29 part at thirteen of the seventeen corners.** Their spans overlap at the typical corner, at the typical process cold at 3.30 V and at the typical process hot at 3.30 V, and miss each other by 5.0 MHz (typical process hot), 16.3 MHz (slowest corner), 15.1 MHz (typical process at 25 °C and 2.97 V), 18.8 MHz (typical process cold at 2.97 V), 28.4 MHz (slow process cold), 13.5 MHz (slow process at 25 °C and 3.30 V), 24.4 MHz (slow process at 25 °C and 2.97 V) and 15.6 MHz (slow process cold at 3.30 V); at the typical process at 3.63 V, at 25 °C, cold and hot, code 30 has no rated lock range at all: 45 of its 46 sustained points are outside the ratings, and the one inside, at 8 µA, stands alone; at the slow process at 25 °C and 3.63 V all 46 of its sustained points are outside the ratings. At the two fast corners their rising ranges are among the points outside the ratings (next bullet), and what is left of them misses by 200 MHz and more. At the two fast corners, interruptions within a code also leave gaps. The continuous rated interval from the top ends at 1.0134 GHz at −40 °C and 1.0241 GHz at 125 °C. Counting every oscillating point extends those intervals to 0.2635 and 0.1946 GHz, respectively.
- **The take-off outputs exceed the supply on the fast process, on the typical process at 3.63 V and at the slow process at 25 °C and 3.63 V.** At both fast corners the drains of the take-off pair, the `clk` outputs, reach 3.637 to 3.638 V on the codes whose loop swing is largest, 7 to 8 mV above the 3.63 V supply, which is also the rating (DR-008), and at the typical process at 3.63 V they reach 3.6407 V at 25 °C, 3.6414 V cold and 3.6396 V hot, 10.7, 11.4 and 9.6 mV above it, and at the slow process at 25 °C and 3.63 V they reach 3.6440 V, 14.0 mV above it; at the eleven other corners no take-off output exceeds 3.63 V. At the typical, the slow and the typical-process corners the tail node's junction is forward-biased by 0.07 to 2.1 mV at the highest currents of codes 22 to 30, and over codes 5 to 7 and 10 to 30 at the slow process at 25 °C and 3.63 V, at the fastest corner by up to 0.4 mV, and at the typical process at 3.63 V by up to 0.54 mV at 25 °C and 1.1 mV cold over the points named above.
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
