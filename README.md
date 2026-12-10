# 6-Vector Continuous-Medium Navigation — Experimental Laboratory

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Status: Experimental](https://img.shields.io/badge/Status-Experimental-orange.svg)](#research-status)
[![Resonance Matrix Audit](https://github.com/Systemarchitect6v/vector_lab/actions/workflows/resonance-audit.yml/badge.svg)](https://github.com/Systemarchitect6v/vector_lab/actions/workflows/resonance-audit.yml)

**Author:** Kevin Bynum  
**Framework:** $\Psi(6v)$  
**Documentation baseline:** Master Framework Specification, revision 0.2

## Research objective

The 6-Vector Framework investigates **what the environment is doing around a body and how the body moves as a consequence of those interactions**.

This repository is the executable research laboratory for that framework. It investigates whether representing environmental conditions, intentional motion and their interaction within a common computational architecture can improve navigation, tracking and state estimation.

The approach begins with the surrounding environment. Six directional regions — Forward, Aft, Port, Starboard, Zenith and Nadir — represent aggregate environmental interactions. A vessel in a moving current illustrates the principle: useful aggregate environmental quantities can be estimated without calculating every individual molecular interaction.

The six directions are three opposing spatial pairs, not six independent spatial dimensions or six degrees of freedom. Translation and rotation describe the resulting motion of the body. The intended architecture evaluates the directional interactions collectively; a change in one interaction may alter the others. The physical strength, sign and timing of these relationships remain research questions.

## Governing specification

- [MASTER_FRAMEWORK.md](MASTER_FRAMEWORK.md) — authoritative working specification for terminology, mathematical definitions, assumptions, implementation and development decisions.
- [VERIFIED_RESULTS.md](VERIFIED_RESULTS.md) — original reproducible Monte Carlo baseline.
- [WHITE_PAPER.md](WHITE_PAPER.md) — position paper; consult the current master specification and verified results for the status of earlier quantitative and physical claims. The paper is subject to alignment with revision 0.2.

The wider research program is organized into complementary repositories:

| Repository | Responsibility |
|---|---|
| [Systems Ontology Proof of Concept](https://github.com/KevinBynum/systems-ontology-proof-of-concept) | Ontological methodology and conceptual development |
| [Continuous-Medium-Navigation](https://github.com/Systemarchitect6v/Continuous-Medium-Navigation) | Physical models and mathematical research |
| [Resonance-Matrix](https://github.com/Systemarchitect6v/Resonance-Matrix) | Measurement architecture and resolver platform |
| [vector_lab](https://github.com/Systemarchitect6v/vector_lab) | Executable reference experiments, tests and reproducible results |

## Mathematical architecture

The environmental state $\mathbf V$ and intentional state $\mathbf U$ must be mapped into compatible quantities, frames and sample times before comparison. The normalized differential and collective residual are

$$
\boldsymbol\delta=D(\mathbf V-\mathbf U),\qquad
D=\operatorname{diag}(1/s_1,\ldots,1/s_6),\quad s_i>0,
$$

$$
R=\boldsymbol\delta^T\boldsymbol\theta
=\sum_{i=1}^{6}\frac{V_i-U_i}{s_i}\theta_i.
$$

Here $\boldsymbol\theta$ denotes the resolving-coordinate coefficients. The intended zero-balance condition describes resolution of the collective relationship, not a requirement that the body cease moving or achieve its commanded course. The reference experiments retain additional diagnostics:

$$
\mathbf e=\boldsymbol\delta\odot\boldsymbol\theta,\qquad
E=\|\mathbf e\|_2,\qquad G=\|\boldsymbol\delta\|_2.
$$

A zero scalar residual alone does not establish physical equilibrium, accurate estimation or conservation. The physical reference branch instead calculates aggregate forces and torques at six regions of a rigid body using an assumed linear drag model, propagates motion over time, and evaluates the resolver alongside those calculations. The resolver does not currently determine or correct that trajectory.

## Repository architecture

| File | Function |
|---|---|
| `engine.py` | Original statistical generator: three opposing directional pairs |
| `test_resonance.py` | Original statistical mean-imbalance test |
| `audit_resonance.py` | Seeded Monte Carlo audit and analytical RMS comparison |
| `collective_balance.py` | Provisional weighted redistribution across six normalized contributions |
| `resolver_reference.py` | Normalized differential, residuals and reference projection |
| `environmental_load_reference.py` | Six-region aggregate force and torque model |
| `interaction_resolver_reference.py` | Common-cycle physical and resolver diagnostic evaluation |
| `trajectory_reference.py` | Time-dependent known-flow rigid-body simulation |
| `app.py` | Historical Streamlit illustration of prescribed error profiles; not an actual INS/EKF comparison |
| `.github/workflows/resonance-audit.yml` | Automated execution of the reference experiments |

The statistical generator, algebraic redistribution and physical simulation are separate reference experiments. They do not yet constitute a unified navigation estimator. See the master specification for the exact relationships and provisional assumptions.

## Research status

### Reproducible computational findings

The [original GitHub audit](https://github.com/Systemarchitect6v/vector_lab/actions/runs/48469501792) reports 10,000 independent samples per condition with seed 42. The historical opposing-pair engine follows $d_{2j+1}=-C d_{2j}+\eta_j$ with independent uniform primary samples and Gaussian fluctuations of standard deviation $\sigma$. Its theoretical RMS imbalance is

$$I_{\mathrm{RMS}}=\sqrt{(1-C)^2+3\sigma^2}.$$

At $C=0.85$ and $\sigma=0.10$, the audit reports 68.18% of samples within the imbalance threshold of 0.25 and 34.77% satisfying both that threshold and the magnitude envelope of 1.2–1.8. These are statistical sample results, not temporal convergence or trajectory accuracy. The full conditions and results are in [VERIFIED_RESULTS.md](VERIFIED_RESULTS.md).

Subsequent GitHub runs reported:

| Reference experiment | Verification outcome |
|---|---|
| Collective redistribution | 72 deterministic cases passed |
| Environmental–intentional resolver | 72 redistribution cases plus normalization, projection and input checks passed |
| Environmental load model | 7 deterministic checks passed |
| Physical–resolver bridge | 108 checks passed, including 100 seeded identity checks |
| Continuous trajectory simulation | 7 time-domain verification groups passed |

In the known-flow simulation, uniform-current position after 5 seconds was 4.16865867 m versus an analytical reference of 4.16873229 m. This verifies numerical agreement under the assumed model, not agreement with measured vessel motion. The tests also demonstrate that a zero residual can coexist with a nonzero force. The verification procedures overlap and are not independent physical experiments.

### Validation boundaries

- The earlier reported 78.40% joint convergence figure has not been reproduced under the currently documented engine and thresholds. It is a historical result, not a verified performance claim.
- The provisional linear drag, symmetric geometry, normalization scales, redistribution weights and load-aligned resolving coefficients are modeling choices, not universal physical laws.
- The resolver-to-state-estimate update remains to be derived and tested. The physical simulation currently propagates motion using established force and torque equations, not the zero-sum constraint.
- Reduction of unaided navigation drift, superiority to an INS or EKF, and computational performance advantages for an equivalent navigation task have not been established.
- The broader continuous vacuum substrate, QED coherence and vacuum impedance interpretations remain physical hypotheses. They are not required to test the engineering architecture and are not validated by these experiments.

## Reproduce the experiments

### On GitHub (no local installation required)

Open the repository's **Actions** tab, select **Resonance Matrix Audit**, choose **Run workflow**, and open the resulting job log. Each reference module has its own named execution step. Manual execution requires appropriate repository permissions; the logs of accessible runs can be inspected separately.

### Locally

From the repository root, with a suitable Python environment:

```bash
python -m pip install numpy
python audit_resonance.py
python collective_balance.py
python resolver_reference.py
python environmental_load_reference.py
python interaction_resolver_reference.py
python trajectory_reference.py
```

The original statistical unit test can also be run with `python test_resonance.py`. For reproducibility, the original audit reports its seed, NumPy version and thresholds. Consult the workflow for its current runtime configuration.

The optional historical Streamlit demonstration uses NumPy, Streamlit and Plotly:

```bash
python -m pip install streamlit plotly numpy
python -m streamlit run app.py
```

Its curves are illustrative and do not represent a controlled navigation benchmark.

## Next research milestone

Define a physically justified, observable resolver-to-estimate update. Compare it against a conventional coupled estimator using identical environmental conditions, sensor data, initial conditions and evaluation metrics, with independent ground truth withheld from the estimators. Evaluate accuracy, stability, drift and computational cost under equivalent conditions.

Preserve the established experimental baseline and record new mathematical decisions in [MASTER_FRAMEWORK.md](MASTER_FRAMEWORK.md) before updating dependent implementations or public claims.

The standard for this research is inspectability, reproducibility and independent verification.
