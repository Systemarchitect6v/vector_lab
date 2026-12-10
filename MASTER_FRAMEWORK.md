# 6-Vector Framework — Master Specification

**Author:** Kevin Bynum  
**Revision:** 0.2 — consolidated mathematical and computational baseline  
**Date:** 2026-12-09  
**Status:** Working research specification; not a validated navigation system

## 1. Purpose and scope

The 6-Vector Framework investigates what the environment is doing around a body and how the body moves as a consequence of those interactions.

The engineering objective is to represent environmental conditions, intentional motion and their interaction in a common computational architecture, and to test whether this representation improves navigation, state estimation or tracking. The navigation research does not require acceptance of a proposed vacuum substrate, a new propulsion mechanism or a modification of established physical laws.

This document is the proposed common reference for `systems-ontology-proof-of-concept`, `Continuous-Medium-Navigation`, `Resonance-Matrix` and `vector_lab`. It distinguishes original design intent, implemented mathematics, verified results and open research questions. It does not retroactively establish that earlier claims have been proven.

## 2. Foundational architectural principles

### 2.1 Environment first

A body exists within an environment that may itself be moving and changing. The environment is represented as part of the computational relationship, rather than assumed to be an inactive background.

A vessel in an ocean current provides the initial engineering example. The effects of current, wind, waves, resistance and other conditions can be characterized through suitable aggregate observations without explicitly calculating every molecular interaction. The measured or modeled resultant must still be defined with respect to a particular body, coordinate frame, time and physical quantity. Set and drift provide a navigational example of aggregate environmental influence; they are not a direct measurement of every contributing force.

### 2.2 Six directional interactions

The six environmental directions are Forward, Aft, Port, Starboard, Zenith and Nadir. They form three opposing pairs in three-dimensional space. Each direction is intended to represent a composite environmental interaction rather than a single isolated physical property.

The author’s design intent is collective interdependence: a change in one directional interaction may affect the other five, with the complete structure evaluated together. The strength, sign and timing of these relationships must be established through a coupling model; equal, linear or instantaneous physical responses are not assumed without evidence.

### 2.3 Resulting motion is distinct from directional interaction

The six environmental directions describe conditions around the body. The body's resulting motion can be expressed using three translational and three rotational components. These are related representations, not interchangeable sets of coordinates.

For example, if directional environmental loads are represented by forces applied at known locations, established mechanics gives:

$$
\mathbf F_{\mathrm{net}}=\sum_i\mathbf F_i,\qquad
\boldsymbol\tau_{\mathrm{net}}=\sum_i\mathbf r_i\times\mathbf F_i.
$$

Here, $\mathbf r_i$ is measured from the body's center of mass. The forces and torques must then enter an appropriate dynamical model. This relationship is implemented in the provisional physical reference model described in Section 6.1; a calibrated environmental mapping remains open. Six scalar directional readings alone do not generally determine net torque or full six-degree-of-freedom motion.

### 2.4 Dynamic balance

Zero is intended to represent resolution of the collective environmental–intentional relationship, not an absence of motion. A body may translate, rotate or experience set and drift while its modeled relationships are balanced. Zero does not necessarily mean that the body achieves its commanded course.

The original concept of dynamic balance is distinct from the numerical satisfaction of a scalar constraint. The latter is not sufficient to establish that actual motion has been correctly estimated.

## 3. Canonical notation

The following notation is adopted provisionally for documentation and implementation alignment. The new symbols $\mathbf d$ and $\mathbf k$ distinguish the two representations previously denoted by $\Psi(6v)$; this is a documentation convention, not a change to the author's ontology.

| Symbol | Definition | Status |
|---|---|---|
| $\Psi(6v)$ | Name for the overall six-vector framework; specify the particular representation whenever used mathematically | Terminology convention |
| $\mathbf d$ | Six directional environmental interaction components, ordered Forward, Aft, Port, Starboard, Zenith, Nadir | Concept defined; six-region load reference implemented; calibrated measurement mapping open |
| $\mathbf k$ | Body rate state $[v_x,v_y,v_z,\omega_x,\omega_y,\omega_z]^T$ | Established kinematic representation |
| $\mathbf V$ | Environmental state mapped into the common computational representation | Provisional load-aligned mapping implemented; measured mapping open |
| $\mathbf U$ | Intentional or commanded state mapped into the same representation | Provisional load-aligned mapping implemented; measured mapping open |
| $D$ | Normalization operator | Reference implementation defined |
| $\boldsymbol\delta$ | Normalized environmental–intentional differential | Defined |
| $\boldsymbol\theta$ | Resolving-coordinate vector; originally conceived as the live geometric relationship | Candidate load-weighted coefficients implemented; predictive update law open |
| $R$ | Signed scalar constraint residual | Defined |
| $\mathbf e$ | Component-wise weighted residual | Defined |
| $E$ | Norm of the component-wise weighted residual | Defined |
| $G$ | Norm of the normalized differential | Defined |
| $C$ | Opposing-pair coupling coefficient in the preliminary engine | Implemented model parameter, not a measured physical constant |
| $\sigma$ | Standard deviation of the Gaussian fluctuations in the preliminary engine | Implemented; variance is $\sigma^2$ |
| $M$ | Magnitude of the preliminary six-component sample | Implemented |
| $I$ | Resultant opposing-pair imbalance magnitude | Implemented |

The common comparison space for $\mathbf V$ and $\mathbf U$ must be explicitly selected in each implementation. Raw quantities of unlike units cannot be directly subtracted. A direction-space representation and a body-rate representation must not silently be mixed. The preliminary experimental platform uses matched translational and angular rate channels; this is one testable implementation choice, not proof that all environmental interactions are reducible to these channels.

## 4. Environmental–intentional resolver

### 4.1 Original constraint and normalized form

The original design relationship is:

$$\sum_{i=1}^6(V_i-U_i)\theta_i=0.$$

For the normalized engineering formulation, use:

$$\boldsymbol\delta=D(\mathbf V-\mathbf U),\qquad D=\operatorname{diag}(1/s_1,\ldots,1/s_6),$$

where each $s_i>0$ is a declared scale in the units of its corresponding channel. The states must first refer to compatible quantities, coordinate frames and sample times. The scales are part of the experiment and must be reported.

The canonical normalized residual is:

$$R=\boldsymbol\delta^T\boldsymbol\theta=\sum_{i=1}^6\frac{V_i-U_i}{s_i}\theta_i,\qquad R\rightarrow0.$$

The original unnormalized expression and the normalized expression are not interchangeable unless the normalization is absorbed into the weights. In the reference algorithm, $\boldsymbol\theta$ is a dimensionless coefficient vector; interpreting its entries as geometric angles or phase variables requires a separate derivation.

### 4.2 Companion diagnostics

$$\mathbf e=\boldsymbol\delta\odot\boldsymbol\theta,\qquad E=\|\mathbf e\|_2,\qquad G=\|\boldsymbol\delta\|_2.$$

Use $|R|$ for symmetric residual thresholds. A small $R$ can result from cancellation or from trivial resolver weights. Neither a small $R$ nor a small $E$ alone establishes physical equilibrium or navigation accuracy. Report $G$ and independent physical estimation error as well.

### 4.3 Reference computational closure

The preliminary experimental platform specifies the following algorithmic projection:

$$\boldsymbol\theta^*=\boldsymbol\theta_0-\boldsymbol\delta\,\frac{\boldsymbol\delta^T\boldsymbol\theta_0}{\boldsymbol\delta^T\boldsymbol\delta+\varepsilon},\qquad\varepsilon>0.$$

This is a deterministic reference closure given initial coefficients, not an independently derived physical interaction law. For fixed nonzero $\boldsymbol\delta$ and $\varepsilon=0$, the single scalar constraint defines a five-dimensional solution space; the reference projection selects the closest point to $\boldsymbol\theta_0$ in the Euclidean metric. With positive regularization the resulting residual is generally nonzero. The projection does not update the body's physical state and does not establish all-six environmental coupling.

### 4.4 Outstanding integration requirements

The complete architecture still requires physically justified definitions and validation of the following (candidate implementations are described in Section 6.1):

- How measured environmental conditions populate $\mathbf d$ and are mapped into $\mathbf V$, including geometry and physical units.
- How the commanded motion populates $\mathbf U$ in the same comparison space.
- How changes in one directional component propagate through the remaining components, including coupling strength, timing and boundary conditions.
- How $\boldsymbol\theta$ is determined or updated by that collective relationship and how the result predicts actual motion.
- How the body state propagates between samples and how independent observations constrain estimation error.

These are mathematical development requirements, not unresolved questions about the original intent.

## 5. Current computational implementation

The existing `vector_lab/engine.py` generates three independent primary samples, each uniformly distributed over $[-1,1]$. Its opposing components satisfy:

$$d_{2j+1}=-C d_{2j}+\eta_j,\qquad j=0,1,2,\qquad\eta_j\sim\mathcal N(0,\sigma^2).$$

For the engine's zero-based indexing, the opposing pairs are $(0,1)$, $(2,3)$ and $(4,5)$. The generator calculates the following quantities:

$$M=\sqrt{\sum_{i=0}^5 d_i^2},$$

$$I=\sqrt{(d_0+d_1)^2+(d_2+d_3)^2+(d_4+d_5)^2}.$$

For independent primary samples and independent zero-mean Gaussian fluctuations, the analytical RMS prediction is:

$$\sqrt{\mathbb E[I^2]}=\sqrt{(1-C)^2+3\sigma^2}.$$

At $C=1$ the RMS noise floor is $\sqrt3\sigma$. This relationship applies to the current statistical generator, not to a general environmental field or navigation system.

The original `engine.py` implements opposing-pair coupling only. It does not yet implement the full interdependent six-direction architecture, the environmental–intentional resolver, temporal feedback or physical trajectory propagation. Its output sequence consists of independent samples. The magnitude $M$ is not physical energy and $I$ is not established to be a physical phase angle or position error.

The separate outer-product portal computes $T=ww^T$ for an input vector $w$, with $\operatorname{tr}(T)=w^Tw$. This is an algebraic identity; it is not a Cauchy stress model or a verification of Noether's theorem. Coordinate transformation tests and physically derived conservation tests are separate tasks.

## 6. Verified computational baseline

The authoritative numerical record for the present implementation is [`VERIFIED_RESULTS.md`](VERIFIED_RESULTS.md), supported by `audit_resonance.py` and [GitHub Actions audit #1](https://github.com/Systemarchitect6v/vector_lab/actions/runs/48469501792).

The reported GitHub run used 10,000 samples per condition, seed 42, NumPy 2.5.5, magnitude envelope $1.2\le M\le1.8$ and imbalance threshold $I\le0.25$.

| Condition | $C$ | $\sigma$ | Magnitude % | Balance % | Joint % | RMS |
|---|---:|---:|---:|---:|---:|---:|
| Independent uniform | — | — | 71.40 | 0.70 | 0.42 | 1.41199 |
| Engine | 0.00 | 0.10 | 21.73 | 0.74 | 0.00 | 1.01297 |
| Engine | 0.85 | 0.10 | 53.95 | 68.18 | 34.77 | 0.22973 |
| Engine | 0.85 | 0.05 | 53.98 | 92.78 | 48.76 | 0.17329 |
| Engine | 1.00 | 0.10 | 54.30 | 89.95 | 48.77 | 0.17374 |

The four engine RMS results agree with the corresponding analytical predictions to within approximately 0.31%, using the displayed audit values. The independent uniform baseline and the engine at $C=0$ have different sampling distributions and must be distinguished.

The earlier reported 78.40% joint convergence figure is historical and has not been reproduced using the supplied engine and audit criteria. It must not be presented as a currently verified result. A successful workflow confirms execution; it does not validate navigation performance.

## 6.1 Consolidated computational architecture and verification

The following reference experiments have been added without replacing the original statistical engine. Their reported outputs were reproduced by the repository's GitHub Actions workflow on 2026-12-09. They form two related branches: a synthetic algebraic constraint experiment and a known-flow physical simulation. The algebraic redistribution is not used to overwrite the physical loads or propagate the trajectory.

| Module | Responsibility | Reported GitHub verification |
|---|---|---|
| `engine.py` / `audit_resonance.py` | Historical opposing-pair generator and Monte Carlo audit | 10,000 samples per condition; Section 6 |
| `collective_balance.py` | Weighted redistribution of normalized contributions | 72 deterministic cases |
| `resolver_reference.py` | Normalization, residual diagnostics, reference projection and hypothetical redistribution | 72 redistribution cases plus normalization, projection and input checks |
| `environmental_load_reference.py` | Aggregate loads at six regions of a rigid body | 7 deterministic checks |
| `interaction_resolver_reference.py` | Load-aligned environmental–intentional comparison | 108 checks, including 100 seeded identity checks |
| `trajectory_reference.py` | Time-dependent position, velocity, attitude and angular velocity with diagnostic evaluation | 7 time-domain verification groups |

These counts describe separate, partly overlapping verification procedures; do not add them into a claim of independent physical experiments. The original `test_resonance.py` remains a statistical mean-imbalance check. The existing `app.py` illustrates prescribed error curves, not a controlled three-estimator benchmark.

### 6.1.1 Algebraic collective redistribution

For a perturbation $a$ to contribution $e_j$, define positive provisional receiving weights $w_i$ and their normalized values $p_i=w_i/\sum_{k\ne j} w_k$ for $i\ne j$. The imposed redistribution is:

$$e'_j=e_j+a,\qquad e'_i=e_i-a p_i\quad(i\ne j).$$

Consequently $\sum_i e'_i=\sum_i e_i$. An initial nonzero residual is preserved too. Equal weights are a demonstration choice, not a physical coupling law. At fixed $\mathbf U$, scales and nonzero coefficients, the resolver can construct a hypothetical $V'_i=U_i+s_i e'_i/\theta_i$; it does not replace observed measurements.

The verified example changed the contributions from $[0.60,-0.60,0.30,-0.30,0.20,-0.20]$ to $[0.80,-0.64,0.26,-0.34,0.16,-0.24]$.

| Diagnostic | Before | After |
|---|---:|---:|
| $R$ | 0 | 0 |
| $E$ | 0.989949 | 1.147170 |
| $G$ | 1.034408 | 1.168418 |

The unchanged signed residual and increased component magnitudes show why algebraic sum preservation cannot alone establish accuracy or convergence.

### 6.1.2 Aggregate physical interaction model

The reference model places six interaction regions at body-fixed offsets of one metre along the positive and negative Cartesian axes. Let $\mathbf r_i$ denote the corresponding world-frame offset from the centre of mass, $\mathbf u_i$ the specified local medium velocity, $\mathbf v$ the actual body velocity, $\boldsymbol\omega$ the actual angular velocity and $b_i>0$ a linear drag coefficient in N s/m. Then

$$\mathbf v_{b,i}=\mathbf v+\boldsymbol\omega\times\mathbf r_i,\qquad
\mathbf F_i=b_i(\mathbf u_i-\mathbf v_{b,i}).$$

Net force and torque are

$$\mathbf F=\sum_i\mathbf F_i,\qquad \boldsymbol\tau=\sum_i\mathbf r_i\times\mathbf F_i.$$

The six regions each retain a three-dimensional force vector. They are not six scalar force measurements or six independent spatial dimensions. A symmetric body, positive isotropic linear drag at each region and a prescribed flow are explicit model assumptions; waves, pressure, buoyancy, fluid back-reaction and other ship-specific effects are not separately modeled.

Reported checks: a stationary body in a 1 m/s uniform current experiences 12 N net force and zero torque; opposite transverse flows produce zero net force and 4 N m torque. A local forward perturbation produces a 0.02 m/s change in shared body velocity after a 0.1 s step (10 kg body). The forward force changes from 2.000 to 1.960 N, and each of the other five x-force components changes from 0 to -0.040 N. This demonstrates interdependence mediated by body motion within the assumed model, not instantaneous all-to-all physical coupling of the surrounding field.

### 6.1.3 Physical-to-resolver bridge

Use commanded body rates $\mathbf v_c,\boldsymbol\omega_c$ and local intended velocity $\mathbf c_i=\mathbf v_c+\boldsymbol\omega_c\times\mathbf r_i$. For nonzero loads let $\hat{\mathbf f}_i=\mathbf F_i/\|\mathbf F_i\|$. The provisional mapping is

$$V_i=\hat{\mathbf f}_i\cdot\mathbf u_i,\quad U_i=\hat{\mathbf f}_i\cdot\mathbf c_i,\quad
s_i=s_v,\quad\theta_i=\|\mathbf F_i\|/s_F,$$

where $s_v>0$ is a speed scale and $s_F>0$ a force scale. An unloaded region uses a fixed illustrative projection direction and zero weight. All full force vectors and moment arms are retained separately.

The resulting dimensionless residual satisfies the power-like identity

$$s_v s_F R=\sum_i\mathbf F_i\cdot(\mathbf u_i-\mathbf c_i)
=\mathcal D+\mathbf F\cdot(\mathbf v-\mathbf v_c)+\boldsymbol\tau\cdot(\boldsymbol\omega-\boldsymbol\omega_c),$$

$$\mathcal D=\sum_i b_i\|\mathbf u_i-\mathbf v_{b,i}\|^2\ge0.$$

The dimensional terms are powers in watts. This identity holds for the selected model and coefficients; it is not a derived universal conservation law. The reported 100 seeded checks confirm numerical consistency. With unit reference scales the stationary body in uniform current yields $R=12$ for zero commanded velocity but $R=0$ when commanded velocity equals the flow, even though force remains 12 N. Therefore this candidate residual cannot uniquely determine physical motion. It is a diagnostic, not an estimator or control law.

### 6.1.4 Persistent motion over time

`trajectory_reference.py` uses the bridge and load model each step. It assumes mass $m>0$, spherical rotational inertia $J>0$, body-to-world attitude $Q$, and no applied propulsion or control. Given $\mathbf p,\mathbf v,Q,\boldsymbol\omega$, it evaluates the prescribed flow at $\mathbf p+Q\mathbf r_i^{body}$. The dynamics are

$$\dot{\mathbf p}=\mathbf v,\quad m\dot{\mathbf v}=\mathbf F,\quad J\dot{\boldsymbol\omega}=\boldsymbol\tau,\quad\dot Q=[\boldsymbol\omega]_\times Q.$$

The code updates position and rates with explicit first-order steps and attitude via a rotation exponential. It recalculates all regional loads at the next step. The resolver is evaluated on the same samples; its residual does not drive the state update. Commanded rates are comparison inputs only, not actuators. The code includes a conservative step restriction for linear drag damping, not a general stability guarantee.

Reported analytic comparison:

| Quantity | Simulation | Analytical reference |
|---|---:|---:|
| Uniform-current position at 5 s (m) | 4.16865867 | 4.16873229 |
| Final velocity (m/s) | 0.99760959 | 0.99752125 |
| Rotational damping angular velocity (rad/s) | 0.03972096 | 0.04076220 |
| Rotational displacement (rad) | 0.60017440 | 0.59952362 |

| Time step (s) | Absolute uniform-current position error (m) |
|---:|---:|
| 0.04 | 0.00028556 |
| 0.02 | 0.00014575 |
| 0.01 | 0.00007362 |

The approximately halving error with halved steps is consistent with first-order integration in this test. In the zero-residual counterexample the initial force is 12 N and position after 1 s is 0.41584668 m. The command changes the diagnostic but not the passive trajectory. Analytic references are solutions to the same assumed dynamics, not independent measured ground truth.

### 6.1.5 Current integration boundary

The reference implementation now contains a persistent, known-flow physical simulation of six environmental regions and a simultaneously evaluated normalized resolver. It does not yet show that the resolver contributes information to an estimated trajectory beyond established force and torque equations. In particular, the weighted algebraic redistribution, candidate projection and physical load feedback are distinct operations. The next research task is to specify an observable, physically justified resolver-to-estimate update and test it against a conventional coupled estimator using identical inputs and independently evaluated errors. No additional physical law is inferred from the current checks.

## 7. Measurement and navigation integration

Phase 1 provides trajectory priors, ephemerides and initial estimates using established orbital mechanics. Phase 2 investigates simultaneous frequency, carrier-phase, arrival-time and inertial observations. For a defined state $\mathbf x$, source information $\mathbf s$ and measurement noise $\boldsymbol\epsilon$, the observation model is:

$$\mathbf y=h(\mathbf x,\mathbf s)+\boldsymbol\epsilon.$$

A six-sensor array may provide multiple interferometric baselines. Differential arrival time and carrier phase across a small onboard array primarily constrain direction or projected baseline geometry; absolute navigation requires appropriate source geometry, timing/range information, or other observable constraints. Sensor observations and their predictions are distinct from environmental and intentional physical states; measurement residuals should use separate symbols (for example, $\mathbf y-h(\mathbf x,\mathbf s)$).

Phase 3 must compare actual estimators using a common truth trajectory, environmental model, timestamps, sensor measurements and bias assumptions, while withholding truth from the estimators. Position, velocity and orientation errors must be measured in the same units for each system. The existing Streamlit illustration prescribes separate error profiles and does not implement an INS, EKF and six-vector navigator solving the same estimation problem.

Bounded instantaneous imbalance does not establish bounded accumulated position error. Drift reduction, stability, computational latency and observability remain experimental questions. Conventional coupled estimators are valid comparison baselines.

## 8. Physical research boundaries

The continuous-medium interpretation is the motivating ontology. Its extension to a proposed vacuum substrate, QED field coherence, vacuum impedance or alternative gravitational interpretations remains separate from the validated computational results.

A six-component vector is not automatically a physical stress tensor. Translational and rotational dynamics require compatible dimensional models, including appropriate force and torque equations. Vacuum impedance in ohms is not a kinematic diffusion coefficient. Physical conservation requires a defined physical model and applicable conservation law; algebraic norm preservation alone does not demonstrate it.

The Florida Current is a useful example of an environment with spatially varying motion and properties, not proof of the six-vector model or a new physical law.

## 9. Proposed repository responsibilities

| Repository | Proposed responsibility |
|---|---|
| `systems-ontology-proof-of-concept` | Ontological methodology and historical conceptual development |
| `Continuous-Medium-Navigation` | Physical modeling, navigation research and mathematical derivations |
| `Resonance-Matrix` | Measurement architecture, resolver reference platform and integration design |
| `vector_lab` | Executable experiments, tests, audit workflow and verified results |

Keep this working specification in `vector_lab` alongside the verified numerical record for now. Once approved, other repositories should link to the common specification rather than duplicate competing definitions or numerical claims. No repository moves or deletions are required at this stage.

## 10. Development sequence and decision register

| ID | Task | Status |
|---|---|---|
| Q01 | Distinguish directional environmental interaction from resulting translation and rotation | Conceptually resolved |
| Q02 | Define composite environmental influence and collective interdependence | Conceptually resolved |
| Q03 | Define zero as dynamic relationship resolution, not absence of motion | Conceptually resolved; physical closure open |
| Q04 | Align notation and normalization across implementations | Proposed in this revision |
| Q05 | Establish a physical or explicitly phenomenological coupling rule for all six directions | Algebraic redistribution and body-mediated linear-drag reference implemented; calibrated physical law open |
| Q06 | Connect directional interactions to the resolver and propagated body state | Common-cycle diagnostic and passive time propagation verified; resolver-to-estimate closure open |
| Q07 | Reconcile historical 78.40% result | Open |
| Q08 | Establish reproducible dynamic and estimator comparisons | Synthetic forward simulation checked against analytical solutions; estimator comparison open |
| Q09 | Validate performance with independent ground truth | Open |

The immediate documentation task is to align repository READMEs and the white paper with this specification and the verified results. The next mathematical task is Q06–Q08: define and test a resolver-to-estimate update without using hidden truth or forcing a zero residual as evidence of navigation accuracy. Do not infer physical validity merely from forcing the residual to zero. Any new implementation must be identified as a proposed model until validated, and the existing engine and audit baseline should be preserved.

## 11. Provenance and change control

Revision 0.2 preserves the foundational decisions in revision 0.1 and incorporates the reported GitHub verification outputs and inspection of the five new reference modules. It does not claim direct inspection of the live repository or independent physical validation. This specification consolidates the author's prior six-vector discussions (including the August 2026 environmental–intentional formulation), the author's December 2026 clarification of composite directional interactions, the supplied repository documents and code, and the reported GitHub audit output. The notation conventions and repository responsibilities are proposed editorial decisions. The complete late-2025 development archive has not been recovered; no claim is made that this specification exhausts all historical formulations.

Record each subsequent decision here before changing dependent code or public claims. Preserve historical versions through Git commits, document any changes to model assumptions and thresholds, and attach reproducible verification to new quantitative claims.
