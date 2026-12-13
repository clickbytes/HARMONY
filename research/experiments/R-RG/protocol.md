# G10.04 · A bounded heavy-quark matching test

HARMONY local lease /root 2026-12-13 from 02:54 UTC through review or stop. Scope /root/review_scope, numerics /root/review_numeric and implementation /root/review_baseline. Main 5029829b37564aa952fc94d470bf470a803f3c14, tree cca9a91e14ca2e62f1c5c2c892ab2fd54775f49f, graph 0.2-proposed. Work within adapters/high_energy and research/experiments/R-RG plus authority, evidence, review, iteration, progress, event and cockpit refresh. G10.03 provides the isolation precedent. No change to its providers, default constants, physics profiles or partner checkouts.

## Question and references

Can a scoped replay separate integration and root errors, a matching approximation and a change of perturbative coefficients? What resolution can distinguish them? Use QCD only, natural units c = 1, all masses and scales in GeV, dimensionless strong coupling, positive pole mass M as input, output MS-bar running mass m = m_t(m_t). No experimental reconstruction, electroweak correction, finite lighter masses, vacuum stability inference, extra fields or running beyond these thresholds.

* Inspect [SEED iteration 164](https://github.com/clickbytes/SEED/blob/d52415943c928275dd2272ad2275470bfbcd32da/experiments/2026-12-07-iter164/short_distance.py) and its archived G1 test. Import the reviewed CC0 constants and three conversion functions only. The [dessert provenance](https://github.com/clickbytes/dessert/blob/81789b50aebfd56a7cdd445c9676792376217fdf/PROVENANCE.md) identifies SEED as their source. No separate dessert license assumed. [AVED](https://github.com/clickbytes/AVED/blob/d17643a4955079bcaeb43b0497193840912726e8/analysis/fastrun.py) uses a related running and matching engine for a different threshold question. No code copied from either. No related hypothesis used.
* Reference [four-loop beta function](https://arxiv.org/pdf/hep-ph/9701390), [Marquard et al. 2015, Eqs. 13–14](https://arxiv.org/pdf/1502.01030) and [2016, Eqs. 24–25](https://arxiv.org/pdf/1606.06754). Historical G1 inputs and reported results were seen before design. The 2015 listed 173.34 and the sum 173.513 of the displayed terms are separate numbers. No attempt to change the paper or adjust inputs to a better fit.
* Use [CRunDec](https://arxiv.org/pdf/1703.03751) via [rundec 0.7](https://pypi.org/project/rundec/0.7/). Only the explicit local reference runner may use the approved binary. PyPI Windows ABI3 wheel retrieved to external scratch in 0.279 s, source archive inspected in memory in two reads (0.160 and 0.130 s). MIT wrapper. No network use from the adapter, installation, vendored binary or upstream execution. The C++ source confirms the upward MS matching sign, five light flavors and zero logarithm at μ = m. Keep a portable numeric snapshot with a digest and local reproduction command.

## Fixed benchmark

1. M_Z = 91.1876, α_s^(5)(M_Z) ∈ {0.1171, 0.1181, 0.1185, 0.1191}. Pole inputs {170, 173.34, 173.513, 176}. Take every combination. The grid is a sensitivity test around historical inputs, with no probability interpretation. Five-flavor MS-bar running at four loops with a = α_s/π, t = log(μ²/M_Z²). Solve for m in [150, 180]. Reject other grid requests, invalid schemes, non-finite numbers, missing positions, reordered or mismatched reference inputs and unsupported scales. The fixed-grid tool processes no arbitrary input commands.
2. SEED's alpha6 function approximates continuity. Call its result α5 at μ = m. Compare its 200 RK4 steps and 40 fixed-point inverse iterations with Rust CPU integration of the same beta function and a bracketed inverse at orders three and four for the pole series. Require ≤2e−11 absolute on α5, ≤1e−8 GeV on m and pole closure. Require fixed-coupling G1 on 173.513 at α6 = 0.1088 within the native 0.003 GeV of 163.643, and the native running check at 163.643 within 0.0003 of 0.1088. Retain the distinct 173.34 substitution at the same fixed coupling and assess against the same gate.
3. At common μ = m include the upward MS coupling correction through cubic relative order (DecAsUpMS with five light flavors and order argument 4). Run three full four-term inverse routes with continuity and 8.49, matched and 8.49, matched and 8.615. Keep the three-term continuity comparison. Compare Rust α5, matched α6 and inverse masses against independent CRunDec AlphasExact and DecAsUpMS plus a separate scalar root calculation for the same rounded coefficients on every boundary. Allow 5e−9 absolute on the couplings and 1e−5 GeV on matched root differences. Check one modern full-coefficient CRunDec mMS2mOS inverse per boundary separately. Assess agreement with the 8.615 printed series to 0.002 GeV, preserve misses rather than retuning. Require 2016 fixed-coupling reproduction at the displayed m and α6 = 0.1085 within 0.010 GeV of the sum of the displayed pole terms, allowing for rounded inputs. Record mass shifts above 0.001 GeV separately from numerical error.
4. Quantify changes across input α_s, series truncation, omitted matching terms and published coefficient uncertainties (8.49 ± 0.25, 8.615 ± 0.017). No combined uncertainty from this subset. Refuse optical precision claims from pole parameters. Require deterministic replay, negative input controls, no silent use of the historical profile and no upstream mutation. CPU, two Cargo jobs, 120 s per command, sampled process-tree peak below 2 GiB. Keep failed attempts. Stop at numerical failure, independent disposition or resource limit.

## LF SHA-256 and exact binary pins

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
378bc67ed8b02bf5e85fd6c6ab810599dd4b889a925b7b0b8de3a09ddbaceadb  research/task-state.json
3a82b73bbc220cc6dc7070ab7c6cd2ee899fc8eb7cd9f859e58eb875c8d04349  research/authority.json
a104080cf4d5db2f5c48abb8119e4e075f27fe03d5b7d35705a1d91bf7aacb72  research/reviews/G10.03.md
177432bdd9c020075465bf6617a1cdfdabe932a934f46ffb0d6a37bab3671bd3  sdk/generator/src/lib.rs
f684651cacdced70012632c68daa50fd37d2a2feece381382f9af024cdab7484  registry/generator-candidates.json
73b0b92090fbd767d6b7c10e107d228e8038a05dd8725f760b8d93f9dab02374  registry/models.lock.json
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  adapters/seed_g/upstream/LICENSE
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  SEED/LICENSE
9403f31a125e7365d88305b5d6ec3051f59b10d24d8c7f562c86b04375ebe9ec  SEED/REUSE.toml
657db71080aa51a102e97bbcdb00392697f4599cc9c0e1a7c5d5d37f42349528  SEED/experiments/2026-12-07-iter164/short_distance.py
e16446c988f1966309823109ff9c4e73abddc0cdd68048b86837939e857295b6  SEED/experiments/2026-12-07-iter164/output-short-distance.txt
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  AVED/LICENSE
ea073c4619bc8b45e309723b7e8f677a97138530e8a9ea7a707aee04c8e309b8  AVED/analysis/fastrun.py
49a918d7cdb7ef9acf1f8253a32cdc226e109ae426d583d32e8349463827f565  AVED/AGENTS.md
2249452a73f8574f2119f9664bc9bf34af4e95210aec44ebf4aa3279a200c30d  dessert/PROVENANCE.md
5394761739ef3713abce5c70afb2e4397699e8a881b073f551eaf3bca4603e3f  dessert/src/dessert/qcd.py
61ba9d03ec0013e2431fe2cb88604d7ed8535ad0de8cc86e384b95d7d00bb84c  dessert/src/dessert/matching.py
a409692ea29bc47b377d5d3f11a744827c6910d1b2bb2e4bb5771eb23e6105a5  dessert/CLAUDE.md
138b233ec340f3982783cf5231eb5fd79f7bc5d34f365107f8b7c6c6d64995df  rundec-0.7-cp310-abi3-win_amd64.whl
3919b1911d65c8caa404ca5e8e5f11631629ef7e0f615a7047aa019c0f5efb57  _rundec.pyd
95c1b15b925891d2834f59325b617c6b23fc7e70f5dcf0f85fc8881e60f5961c  rundec.py
90e850e19ecd0fbfa372973ebc13d2c1db0df8d44ce36d62e611ad0ddda3f7d8  rundec-0.7.tar.gz
```
