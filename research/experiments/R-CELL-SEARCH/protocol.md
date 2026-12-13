# R-CELL-SEARCH · G07.02 · bounded service policy search

13 December 2026 UTC, before new solves. Exclusive HARMONY writer /root, local lease from scope reservation until independent disposition or resource stop. Scope review /root/review_scope. Independent technical and mathematical checks /root/review_baseline and /root/review_numeric. Clean main 1530bdf7c20d3e01791454d83b4a79c2e27477c9, tree ea382fde044e9ee7770604d9781609245d398193, graph 0.2-proposed. G07.01 and G05.03 are accepted for engineering only. Changes limited to packet outputs, evidence, scope, review, iterations and ledger/handoff integration. No partner actions or release.

## Question and envelope

Which constant terminal power and service cutoff trade recoverable energy against sustained power on **one** fixed model cell? Can interpolation select a high-power policy on unseen powers without losing the specified energy density or exceeding a sampled temperature objective? This is inverse design of the service policy. Cell chemistry, geometry, initial state and environment are held fixed. No invented material, cell build, pack, electronics, auxiliary supply or molecular substitution.

Use the [G07.01 input ledger](../../../applications/amperes/reference/README.md) with the same Chen2020 fits, initial and bath temperature 298.15 K, h = 10 W/(m² K), 5 Ah ceiling, no aging. The terminal reference is 2.16 W to 3 V. This is a question borrowed from AMPERES, outside its P30B device envelope. [Battery Design's M50 summary](https://www.batterydesign.net/lg-21700-m50/) and the [Lemonergy M50 index](https://lemonergy.com/data/batteries/lg-energy-solution/inr21700m50/) give the same maximum external diameter and height, 21.10 and 70.15 mm. Their nominal masses differ. Carry 68 ± 1 and 68.5 ± 1 g separately and the 67 to 69.5 g hull, applied to all policies. Treat these secondary sources as scenario inputs. The later listing specifies no washer. Do not resolve the difference by averaging or assuming a distribution. Score per maximum cylindrical envelope π d² h / 4 in litres, separately from the thermal model's internal volume. No specific specimen or accessories assigned.

G07.01 rejected uniform solids for joint transfer. Reuse radial PyBaMM SPM and add [SPMe](https://docs.pybamm.org/en/v25.10.2/source/examples/notebooks/models/SPMe.html) with the same particles and resolved electrolyte plus electrical corrections. See [Marquis et al.](https://arxiv.org/abs/1905.12553), [Chen et al.](https://doi.org/10.1149/1945-7111/ab9050) and [versioned source](https://github.com/pybamm-team/PyBaMM/tree/313dd7f5793ae24429b1c5f814bd795637600305). These are related models. Their spread is a scenario sensitivity, with no confidence level or presumption of independent errors. No uniform Rust result enters ranking. G05.03 suggests precomputing eligibility once. Its selector assumes a one-second two-cell exchange with prices unrelated to this problem. Reuse that separation of eligibility and ranking, without converting its calibration quotes into battery costs.

Read-only AMPERES 3c70de41f113b75216e6a784890a46d7c20329a7 supplies noncompensatory constraints and demonstrates that recalibration can fail to improve held-out duration (I-0056). Its I-0053 approximation is tied to other load and cutoff settings. PRISM 0e1f9429df6359a77e59238c7598cd3512f067af motivates the data split and shared-error treatment. No foreign code or data copied. Bounded exhaustive enumeration makes a specialist optimizer unnecessary.

## Frozen assignment

1. Development powers 2.16, 4, 6, 8, 10 W. Withhold **all** results at 3, 5, 7, 9 W. At each power use cutoffs 3, 3.2 and 3.4 V. This gives 15 development policies and 12 test policies. Earlier G07.01 established two of the development points. No adaptive tuning or dropping a difficult policy. Record forecasts and hashes before generating held-out measurements of the simulators. Use the same model families, meshes, input envelope, thresholds and information for reference and competitors.
2. Run each policy in both SPM and SPMe with Fickian particles, lumped thermal balance, power control, integrated discharge energy, 40 and 80 radial cells per particle and the same count in each through-thickness region. IDAKLU absolute and relative tolerances 1e−10. Report t=0, intervening 300 s readings and first event through 40000 s. At each reading demand finite values, increasing times, monotone Ah and Wh to 1e−8, bounds 0–5 Ah and cutoff to 4.2 V with 1e−6 allowance, VI within 1e−5 W of demand, ∫VI dt within 1e−5 Wh of P t/3600. Require final cutoff within 1e−6 V, or 5 Ah within 1e−6 Ah before cutoff. Mesh check per model requires same event, final energy within 0.1% of fine and peak sampled temperature within 0.02 K. Stop and report inconclusive on unresolved numerical failures. Check both common G07.01 fine SPM endpoints within 0.0001 Wh and 0.1 s.
3. For each policy take endpoints over **all four** scenarios. Bound recovered Wh below and above, sampled maximum temperature above, plus maximum nominal Ah used. Quantize outward in micro-Wh, millikelvin and micro-Ah. Extra digits support deterministic bookkeeping only. Divide the lower energy by cylinder litres and worst mass in kg. Computational screen requires at least 700 Wh/L and 245 Wh/kg and sampled mean T at most 303.150 K. These are exploratory objective thresholds. The temperature objective gives no bound between readings and no safety inference. Also report upper Wh/kg using lightest mass and upper energy. Report each model's separate selection as a sensitivity check.
4. Among computational passes, report the Pareto set maximizing lower Wh and power while minimizing maximum used Ah (nominal unused charge is a separate trade-off, never credited as Wh). At constant volume and shared mass, both lower specific energies order exactly like lower Wh. Domination requires weak inequalities in all three and one strict. Also select highest power, then highest lower Wh, then lowest used Ah, then smallest cutoff. Empty eligible set yields no selection. Separately report the fixed baseline. Require unchanged material identity, measured matched terminal and thermal records, at least 80% of initial delivered Wh after 500 matched cycles, documented material cost no higher than baseline on equal date/region/grade, qualified supply, independent safety qualification for that duty and evidenced manufacturing repeatability. Missing evidence on **any** prevents device qualification. No compensation, price inference, probability, empirical result or deployment guidance.
5. Freeze two predictions per held-out policy before scoring. Interpolate each quantized bound between adjacent development powers at the same cutoff using linear weights in mW, rounding outwards. Compare with nearest development power at that cutoff, breaking ties downward. Both see precisely the same development table. Compare maximum and mean absolute lower energy errors, eligibility errors, Pareto membership and selected power regret against direct held-out enumeration. Keep the 2.16 W policy as a separate reference, never a hidden test label. Prediction succeeds only if interpolation has smaller mean absolute lower Wh error than nearest, **zero false eligible policies**, and selects a direct pass at the highest directly eligible held-out power. Preserve any negative result. Do not substitute the post-test winner for the preregistered choice.
6. Verify all arithmetic with separate Python enumeration and exact rational interpolation, independent eligibility and dominance checks, and positive and negative controls for partial/duplicate data, incorrect policy, unverified model and altered predictions. Require all discrete outcomes to agree. Compare densities within 1e−8 absolute native units. Include cost and source lineage. Reproducible computational ranking may be accepted for engineering even if the prediction or physical gate fails.

## Deliverables and stop

Versioned Rust study, envelope, external source pins, scripts, separated traces and forecasts, held-out replay, evidence and independent review. Two Cargo jobs, CPU only, one numerical thread per backend. 120 s process-tree limit per check and 2400 cumulative writer check seconds. Stop if sampled process-tree RSS exceeds 4 GiB, protocol leakage, irreconcilable numerical failure or independent disposition. Only explicitly provisioned scratch dependencies. Never fetch from a manifest.

## Input hashes

LF SHA-256. Partner paths refer to their own Git revisions. The external environment reuses the 29 distribution versions and 11 source hashes of G07.01 plus the four SPMe modules.

```text
6ac09bcd38dcb5901e238edd3c5f453e32e9bb3254d937c1964c0b3c1da41bfc  docs/VISION.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
625449aeed8fc4a6dec2950f6a972b55a10ac243c71eafa95dcc2f6e5c23fffe  docs/DEVELOPMENT_PATH.md
cc632724e53e57ec9282e057bcc832dfd5569df2f9bab1e543efa80202646be3  docs/MASTER_GRAPH_PLAN.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
c9841cf27f57c2f6a797c02ba5d21a721611b398e53eef504a2b33cd0e9b9ba5  docs/APPLICATION.md
c4ed29c0ce0a358249daa9f3e8935d4dd8a8ef02e97033d477c1a4f5d227e7a1  research/reviews/G07.01.md
f24eb38726d4185e790f71630a6dea1ab2dfdab610aec4d0492b60b1b0ba9605  research/reviews/G05.03.md
0805fcc80ce63762ed2079c5cc9e26c94e850ce309e5c73a22b875a8747f6e45  crates/harmony-composer/selection/src/lib.rs
a80bef204f7b0001aa54ebca24d00f0e13faba843f5437b2276539227208d950  research/experiments/R-H2-H3/protocol.md
00a4ab040d83933fba745c0e0b8f9a6e9b5b63a8743381476e7db385a514a868  research/experiments/R-H2-H3/README.md
c940f0b2006edc4d7ad28ecf83ba9db1925a93b326314950b59f39bb4e30bab4  applications/amperes/reference/Cargo.lock
18d419ea695267bff0ab632684e97940a66702456161d7e81c646e2b51cb3beb  applications/amperes/reference/Cargo.toml
6d212fc6e9e133c65feac7e777336d7e7ff65b5e58d0c0d3537aff668c318472  applications/amperes/reference/NOTICE.md
e8e61eb94e0bdf4f171d6068d76ffc209b63fb1090e4f2b8e79215bcd3620cd6  applications/amperes/reference/README.md
a49b26632d95b9e4cc5a59dbfd527c7a00685906b9d14f022cafc162ab7d903a  applications/amperes/reference/parameters.json
f4f4d272aa6eda678b4680812905499d313e2a1a509d67c21dcba7e85640f8cd  applications/amperes/reference/src/lib.rs
6afcf082e50606e0cfbe96a7c162569b486ebed8fa84a452dff7d143a5c5fd31  applications/amperes/reference/src/main.rs
31ec50f9f5b3c36c8c9bc339befd9a902c2585464d63c16bc4d75b295fe75b5c  applications/amperes/reference/src/parameters.rs
4e20f94579b20de16a0df0948f70b8b87497ca05ee93e38e987a0a8f679833b7  research/evidence/G07.01/audit.json
e1983d969b4588e5158b9252891bc46b5000e7177ed6b226da207ffd0846d0ae  research/evidence/G07.01/pybamm.json
2132875ffe282cc06fa0fee9cc78d90c200315c044577c433aab2faf27efd6f9  research/experiments/R-CELL/README.md
943d8c1ecee6c23802c6603dc2a0be11ed69373dac1c182d75efb7635d55ad5c  research/experiments/R-CELL/audit.py
21b3ddd1be0d16621d10fbe177ce1bb682abd7865fb6f8b06ce277aa3a70e537  research/experiments/R-CELL/browser.py
fcb620a74f2aefbd6c0be8019eef6c1301df840380ecdca04b992da5fea7f4ae  research/experiments/R-CELL/confirm.py
0db89924d93cba1c2f05462155b49603445712f6fa4ef9d775d6d8ba08154a67  research/experiments/R-CELL/environment.txt
5cd4259be8533f419dfd23c4c0a31f76fac990fd094a9d78dcf1f1cd75bafdda  research/experiments/R-CELL/external.py
8b8bdc161e670494e347d6b78653e2e3f6d19cfc4113317edfdadb28de2acdf9  research/experiments/R-CELL/protocol.md
2ecfc54076dca6f5e1c873d21400eacfc31c2e45fedf9328f2615d17a71c8256  research/experiments/R-CELL/pybamm-files.json
6a08317235d90497f397ddde82337257d4bd1d5d43d8abd29cb1548e6d30fd9b  research/experiments/R-CELL/work-check.md
94fd49adf103bb892dfd714b4c103770e8453f67e1555399a08a522000aac16c  applications/amperes/design/envelope.json
e1c84dcaf0b08095e9853fdafcf9a0516459b4849ffae791ba68b2895ec81acf  research/experiments/R-CELL-SEARCH/spme-files.json
63e793ba49969aeff9403ce02092dc752e6f3b97138dfc645e7931c7bef9f0dd  AMPERES/AGENTS.md
d038844e3e5c7921c9644d741d71c599047b4392ceea36e4ea38c6339046d589  AMPERES/docs/BENCHMARK.md
c0bb84242ec85b3edb3336817832ababbd85a9bd8465449850c4117516189b94  AMPERES/docs/MATERIALS_ECONOMICS.md
500fc09cc7ee516c29e1e58850935d8de7fca286f0f5c13533268f4ed42f3ca6  AMPERES/docs/CANDIDATE_EVIDENCE.md
7e4e48bcf7328840afaa8a6c11f95560302935772d5ada4fb2946c5ab27155db  AMPERES/docs/SAFETY.md
80a9ca79f3d46041de1024e6399f7026286fce74e2a1b0d6a750a1f2849563ad  AMPERES/experiments/R03/I-0056/RESULT.md
afece246a117897a616912f19e18a899b197de5b5feab60f02f8bdfa342997d0  AMPERES/experiments/R03/I-0053/voltage_model.py
164c802cec2bd9d696e0cba70e8ba171ea008a0398ae27ecb7a63007e02ae12b  PRISM/AGENTS.md
52f2da1ee1415684739634d9515b0d05482744600b0da09e19176b7b3583c2d4  PRISM/docs/MATHEMATICS.md
28b67a1c5b0ac62123159fd9629e5811f901f4666bbb82478dc442084358ce3f  PRISM/docs/RESEARCH_PROTOCOL.md
```
