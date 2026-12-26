# Source map and evidence status

Accessed and downloaded official public sources for inspection on 26 December 2026 UTC. The PDF bytes were hashed privately; only links and digest metadata are included. The original authors' works are not redistributed here.

| Source | Exact public version | SHA-256 (downloaded PDF) | Pages / proof interface |
|---|---|---|---|
| OpenAI, Planar Point Sets with Many Unit Distances | [Official PDF, May 20](https://cdn.openai.com/pdf/74c24085-19b0-4534-9c90-465b8e29ad73/unit-distance-proof.pdf) | 62b5de8cacdfbc0f13ae1940aa81659cd233e6945b936612fbeab0ab8ab3d383 | 18 pages, 175156 bytes; Thm 1.1 p.2, Prop 2.2 pp.6–7, Thm 2.3 pp.7–9, Lemmas 2.4–2.6 pp.8–9, Props 3.2–3.8 pp.10–14 |
| Alon, Bloom, Gowers, Litt, Sawin, Shankar, Tsimerman, Wang, Wood, Remarks on the disproof of the unit distance conjecture | [Official PDF](https://cdn.openai.com/pdf/00191fd2-3b93-47a3-aff3-6e8bcf787959/unit-distance-proof.pdf), [arXiv:2605.20695v1](https://arxiv.org/abs/2605.20695v1), [DOI](https://doi.org/10.48550/arXiv.2605.20695) | 7c2f90d0792d05503d326102321743340790209a12ceb9ead923f357df7be45f | 19 pages, 602837 bytes; Thm 1.1 p.1, Lemmas 2.1–2.2 and Prop 2.3 pp.3–6; human-digested proof plus reflections |
| Will Sawin, An explicit lower bound for the unit distance problem | [arXiv:2605.20579v1 PDF](https://arxiv.org/pdf/2605.20579v1), [HTML](https://arxiv.org/html/2605.20579v1), [DOI](https://doi.org/10.48550/arXiv.2605.20579) | e79b15f082f221ebf0b6ffd02ff13a6f016d973f2690de08cb6eb1d8a368d028 | 15 pages, 428915 bytes; Thm 1 p.1, Lemmas 2–5 pp.3–5, Lemmas 6–9 pp.6–8, Prop 10 pp.8–9, Lemmas 11–12 pp.9–12, final equation (11) and specific finite input pp.12–13 |

The official PDF hash reflects that URL's bytes at inspection time, not a verified identity with previously uploaded user files. No raw source PDF is tracked.

## Proof dependency crosswalk

| Interface | Source | Reconstruction |
|---|---|---|
| Fixed prime splitting and ideal-class pigeonhole | OpenAI Prop 2.2 | Paper §2 derives valuations, denominator, norm one and lower cardinality |
| Haar unfolding and projection | OpenAI Lemmas 2.4–2.5 | Paper §2 proves ratio and injection; ordered/unordered accounted |
| Packing and power transfer | OpenAI Lemma 2.6 and Thm 2.3 | Paper §2 shows minimum separation, exponential upper vertex count and unbounded sequence |
| Cubic compositum conductor/discriminant | OpenAI Prop 3.2 | Paper §2 counts conductors, obtains unramified rank ell−1 |
| Relations, rank, Chebotarev, GS | OpenAI Props 3.3–3.6 | Paper §2 explicitly uses classical Frattini, Shafarevich, Chebotarev and GS as cited external theorems |
| Uniform discriminant and class number | OpenAI Props 3.7–3.8 | Paper §2 details relative discriminant and gives elementary Minkowski/Euler-factor ideal count (external Minkowski bound) |
| Relative-norm ideal lattice | Sawin Lemmas 2–5 | Paper §3 proves scaled norm/minimum, expected ratio, size |
| Relative class group and ideal multiplicities | Sawin Lemmas 6–8 | Paper §3 derives quotient exact sequence and ideal-count bound from cited class-field norm cokernel estimate |
| Relative class number and numerical criterion | Sawin Lemma 9, Prop 10 | Paper §3 uses Louboutin cited inequality, Hasse index/roots of unity, derives formula and retains fixed prefactor |
| Quadratic pro-2 tower/e/f constraints | Sawin Lemmas 11–12 | Paper §3 reconstructs multiquadratic genus extension, quotient relation accounting, finite normal layers, relative discriminant and splitting |
| Concrete numerical instance | Sawin equation (11) | Exact verifier independently reproduces published parameters and checks separate different finite parameters |
| Integer progression-free transfer | New companion deduction in this packet | Paper §4 proves norm-based cyclic reduction, additive no-AP and uniform cutoff obstruction |

This is a comprehensive written reconstruction based on standard cited mathematical inputs, not a from-first-principles proof of all background number theory, a new disproof of a previously open conjecture, or an end-to-end formalization in Lean. The small Lean module proves only the positive-norm divisibility cutoff and arithmetic identities.

## Subsequent status (not re-proved here)

- [Tao 84a catalogue](https://teorth.github.io/optimizationproblems/constants/84a.html) checked on 26 December 2026: distinguishes 1.0319083717352678483... unstarred (Canli independent replay, [issue #353](https://github.com/teorth/optimizationproblems/issues/353)) from 1.04804804 marked candidate (Tiruviluamala [pinned certificate](https://github.com/theslyprofessor/opt-certs-2026-12/tree/059163751e408b5b9ebebb0ce750ddda023480d0/C_84a_v2), catalogue-listed, not replayed here).
- Brian Yu's 1.048048 is a different construction with [pinned Lean sources](https://github.com/spiderduckpig/planar-unit-distances-1048048/tree/8c5d817589d5ce0c64b8577347da6f4b0590650c) and a catalogue-listed checked sequence claim. We did not build their project here.
- [Emmerich v5](https://arxiv.org/abs/2606.03419v5) and [Emmerich–Cordella enlarged prime range](https://zenodo.org/records/20551478), plus [MathOverflow 511514](https://mathoverflow.net/questions/511514/what-is-the-unit-distance-exponent), show that the May explicit coefficient was already substantially improved. New structural variants are different proofs, not just arithmetic substitution.
- [Chen and Wang, Hexagon 2611.00452v1](https://hexagonmath.org/2611.00452v1) reports balance 1.041169920 for all sufficiently large n, sequence 1.0431722305539701, and explicit upper saving delta=2^(-2^664)/514560000000. Catalogue-marked; not independently replayed.
- September 23 OpenAI power saving is a different result, [primary manuscript](https://github.com/openai/math/blob/main/preprints/A-power-saving-for-planar-unit-distances-September-23-2026/paper.pdf), giving an unspecified positive saving over 4/3, not the May disproof. The original exact optimal exponent remains unknown.

## Earlier project correction notice

[0thernes/unsolved-mathematics c2bdb31ade4f240b07ed83963b9f9aaa8c3e131e](https://github.com/0thernes/unsolved-mathematics/tree/c2bdb31ade4f240b07ed83963b9f9aaa8c3e131e/problems/unit-distance-problem), previously a survey, retains a stale upper-record statement and old now-refuted proof objective in some November text. The May result and remaining exact exponent were correctly distinguished elsewhere in that survey. This independent repository establishes a separate source-bound companion and supplies the updated status, not edits to the earlier survey.

The May20 result is Erdős problem #90 and Tao 84a. Do not conflate it with Erdős #142, Erdős #3, the September OpenAI progression result, or Family 167 upper-bound project. No priority claim, third-party source redistribution, public registration or DOI.
