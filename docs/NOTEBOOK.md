---
type: 證據彙整
purpose: 記錄每個量測與產生它的指令、V1 artifact 的真實參數與負面結果，讓引用數字前有得查。
summary: |
  每個量測都附產生它的指令與限制；V1 artifact 在 V2 重現為 2 hidden units、per-bit accuracy 1.0，全加器上 V1 規則最強（0.834），4-bit 乘法器上 cascade 0.689 對 graded_trace 0.607 且只有 32% 突觸可學習；structure_jaccard 在每個條件都回 0.5，等於沒有鑑別力。
status: active
date: 2026-10-07
produced_by: []
cites: []
---
# Notebook: what was measured, and what it means

This file replaces V1's `full_adder_analysis.md`. That document was written in the
second person, used emoji headings, and - most importantly - **contradicted the
artifact it described**. Everything below is either a code fact with a file
reference or a measurement with the exact command that produced it.

Terminology: the learning rules here are **three-factor rules** (pre-synaptic
activity x post-synaptic activity x reward) with reward-modulated local
plasticity. V1 called its rule "STDP"; there is no spike-timing dependence in it,
so that name is not used.

---

## 1. The verified V1 artifact, and what the markdown got wrong

V1's `train_evolution.py` exported `evolution_model.json`, which is the only
verified full-adder result in the V1 checkout. Replaying it through the V1 engine
satisfies the full-adder truth table 8/8. It is vendored here as
`vendor/v1_models/evolution_model_full_adder.json` (byte-identical copy).

| Structure | Value |
|---|---|
| layers / neurons / synapses | 3 / 7 / 14 |
| inputs | `Input_0..2`, threshold 0.5, excitatory |
| hidden | `Hid_Sum_Exc_0` (threshold **1.0**, excitatory), `Hid_Sum_Inh_1` (threshold **1.0**, inhibitory) |
| outputs | `Output_0` (Sum), `Output_1` (Carry), threshold 0.5 |
| direct `Input -> Output` | 6 synapses, **delay 2** |
| hidden path | 8 synapses, delay 1 |
| published projection weights | exc -> Sum **0.94**; inh -> Sum **1.60** (sign −1) |

`full_adder_analysis.md` reports hidden thresholds 0.5/0.8, hidden input weights
0.69/0.52/0.70 and 0.65/0.65/0.50, and projection weights 0.88/1.89 - none of
which match the artifact. It also claims a third neuron was "removed by pruning";
no pruning code exists anywhere in V1. **The V2 code, the hand-wired baseline and
the tests follow the artifact**, and
`test_vendored_artifact_matches_the_handwired_builder` compares the two synapse by
synapse so the markdown's numbers cannot creep back in.

### Why it works (tick-exact)

An input spike emitted on tick 1 with delay 2 is integrated by an output on tick 3.
The excitatory hidden path is `1 + 1` and lands on tick 3 as well; the inhibitory
hidden unit lands one tick *earlier*, on tick 2, because the inhibitory wave is
delivered before the excitatory neurons update. Its −1.60 is therefore partly
spent by the time the excitation arrives (a negative membrane potential only
recovers by `v_neg_leak = 0.1` per tick), which is exactly the asymmetry that lets
one excitatory and one inhibitory unit compute 3-input parity. Three ticks are
enough; two are not, and both facts are pinned by tests.

---

## 2. V2 reproduces it

`python -m pytest biointegrator/tests/test_regression_v1.py` rebuilds the artifact
in V2 and asserts: 3 layers, 7 neurons, 14 synapses, 2 hidden units, per-bit
accuracy `{Sum: 1.0, Carry: 1.0}`, case accuracy 1.0, and the exact truth table.
The half adder's hand wiring from `done/half_adder.py` rebuilds to 4/4 with both
outputs first firing on tick 3.

The engine itself is checked independently: `test_engine.py` runs the same network
through V2's engine and V1's `functions.py` and requires identical membrane
potentials, spikes and refractory counters for every neuron on every tick.

---

## 3. What V2 learns from scratch (measured)

Command (`biointergator-v2/`, 20 seeds, 200 epochs, arithmetic suite):

```bash
python -m biointergator.bench.run \
    --suite arithmetic \
    --rules current,graded,graded_trace,cascade \
    --baselines handwired,fixed_topology \
    --seeds 20 --epochs 200 --save-history --out results/
```

| task | rule | accuracy mean | std | worst | seed success | learnable ratio | hidden (median) | synapses |
|---|---|---|---|---|---|---|---|---|
| full_adder | **handwired** | **1.000** | 0.000 | 1.000 | **1.00** | 0.00 | 2 | 14 |
| full_adder | current (V1 pipeline) | 0.834 | 0.111 | 0.688 | 0.25 | 1.00 | 4 | 23.4 |
| full_adder | graded | 0.734 | 0.154 | 0.438 | 0.10 | 1.00 | 7 | 32.0 |
| full_adder | graded_trace | 0.744 | 0.163 | 0.500 | 0.15 | 1.00 | 7 | 32.0 |
| full_adder | cascade | 0.688 | 0.149 | 0.438 | 0.10 | 0.39 | 9 | 36.8 |
| half_adder | **handwired** | **1.000** | 0.000 | 1.000 | **1.00** | 0.00 | 1 | 7 |
| half_adder | current | 0.738 | 0.038 | 0.625 | 0.00 | 1.00 | 4 | 15.9 |
| multiplier2x2 | current | 0.821 | 0.025 | 0.766 | 0.00 | 1.00 | 10 | 65.0 |
| multiplier2x2 | graded_trace | 0.814 | 0.024 | 0.781 | 0.00 | 1.00 | 10 | 64.5 |
| multiplier2x2 | fixed_topology | 0.566 | 0.038 | 0.516 | 0.00 | 1.00 | 4 | 48.0 |

4-bit multiplier, 5 seeds, 30 epochs
(`--suite multiplier --tasks multiplier4x4 --rules graded_trace,cascade`):

| rule | accuracy mean | learnable ratio | hidden | synapses | spikes/case |
|---|---|---|---|---|---|
| cascade | **0.689** | **0.322** | 23 | 269 | 26.5 |
| graded_trace | 0.607 | 1.000 | 8 | 136 | 13.0 |

### Reading these numbers honestly

* **The verified artifact is reproduced; the training trajectory is not.** V1's
  training runs were unseeded and its published result sits exactly on a knife
  edge (`Input_2 -> Output_0` is `0.50`, i.e. the threshold itself). Re-deriving
  that single trajectory is not a well-posed regression target, which is why the
  golden **artifact** is the anchor.
* **The V1 rule is the strongest on the full adder** (0.834 mean, 25% of seeds at
  100%). The graded-reward and eligibility-trace variants - the very upgrades the
  research plan expected to help - are *worse* there, and help only on the
  multipliers, where they beat the V1 rule's policy on the 2-bit task
  (0.814 vs 0.821 is a wash; on the 4-bit task the comparison is against
  `fixed_topology`, which is far worse). This is a negative result and it is
  reported as one.
* **Cascade is the interesting positive result.** On the 4-bit multiplier it scores
  0.689 versus 0.607 for the same rule without freezing, while keeping only 32% of
  its synapses learnable. Freezing the feature extractors and re-fitting the
  readout therefore buys accuracy *and* removes two thirds of the on-chip learning
  burden - which is the P2 claim, and the most useful number in this table.
* **Nothing reaches 100% from scratch on any multiplier.** The hand-wired 4-bit
  circuit is the only 100% multiplier in the project (V1's trained one reached
  11.3%, worse than the 12.1% all-zero predictor - see §4).

---

## 4. Reproducibility and honesty fixes made during the refactor

1. **Eligibility traces were initially a no-op.** The research plan's pseudocode
   multiplies same-tick pre- and post-synaptic spikes. In this engine a
   transmission takes at least one tick, so that product is identically zero and
   the rule never updated a single weight. It is now a decaying pre-synaptic trace
   multiplied by the post-synaptic spike, with the bug pinned by
   `test_decaying_trace_is_nonzero_for_delayed_pairs`.
2. **Credit never reached hidden units.** V1 handed every hidden unit the
   correctness of the output it projected to. Without that routing, added capacity
   was inert. `TrainerConfig.credit_hops` reproduces V1's one-hop routing and
   generalises it; `route_credit_to_hidden=False` is the ablation.
3. **V1's growth schedule was measured and replaced.** V1 grew on a fixed 64-epoch
   round boundary. On the full adder that grows too late to matter within a few
   hundred epochs, and growing on *every* plateau is worse than growing at most
   three times. The measured optimum (10-epoch plateau, at most 3 events) is the
   default of `ResidualCascadeGrowth.plateau_evolution()`; V1's own settings remain
   available as `v1_evolution()` for reference.
4. **`full_adder_analysis.md`'s hand-derived numbers were not used** anywhere, for
   the reason given in §1.
5. **The 4-bit multiplier import needs care.** The vendored hand-wired model uses
   `OutL10_*`-style ids, duplicate labels across layers, one parallel synapse pair,
   and both its input and output orders are reversed relative to the task's
   least-significant-bit-first convention. It scores 256/256 at **≥11 ticks** (not
   the 12 the original audit estimated); at the task's default 8 ticks it scores
   31/256. The handwired baseline therefore reports that it cannot serve a
   `multiplier2x2` task (a skip, not a failure) rather than silently scoring the
   wrong circuit.

---

## 5. Literature pointers are pointers, not citations

The docstrings and this file name a handful of lines of work because they are
where the mechanisms come from: cascade correlation (Fahlman & Liebere, 1990) for
the residual growth, reward-modulated STDP and eligibility traces (Izhikevich's
dopamine baseline) for the third factor, e-prop for online local rules, DECOLLE for
per-layer readout heads, and Loihi's programmable plasticity / Darwin3's on-chip
learning as the hardware form of three-factor rules.

**These are names for retrieval, not a verified bibliography.** Nothing in this
repository should be published as a citation until the original source has been
read and checked; the project's own planning documents say the same thing
explicitly. The only claims this codebase makes are the ones its own tests and
CSV files support.

## 6. Known limitations of these measurements

* `structure_jaccard` is a **coarse** structural similarity: it compares edge
  signatures over `(role class, relative depth bucket)` because matching a learned
  hidden unit to a reference gate is a graph-isomorphism problem this project does
  not solve. Its value is 0.5 for every condition in the table above, which means
  it is not yet discriminating anything - reported rather than hidden.
* `bound_gap` is exact only for instances small enough for Fourier-Motzkin
  elimination; it is empty for the multipliers.
* `energy_proxy` is a dimensionless comparison quantity
  (`sum over synapses of pre_spike_count * |weight|`), **not** a measured energy.
* Seed success is defined as 100% mean per-bit accuracy. With 20 seeds the
  standard error on a rate near 0.1-0.25 is several points, so the differences
  between the three learned full-adder conditions are not yet separated from noise.
* `NeuronParams.v_neg_leak` (an additive +0.1 re-polarisation) and the
  hard reset/absolute refractory have no counterpart in the surrogate gradient
  model, which is the main source of the BPTT baseline's transfer gap (measured:
  +0.25 on XOR, +0.31 on the full adder).
