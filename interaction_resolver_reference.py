"""Physical-to-resolver bridge experiment, not a navigation estimator.

Uses existing six-region linear drag model and existing normalized resolver.
Candidate comparison channels are local speeds along the current load direction;
weights are load magnitudes / force scale. This is a power-like diagnostic,
not a derived zero-sum physical closure. Actual motion is never overwritten to
force a zero residual. All 3D loads and moment arms are retained separately.
"""
import numpy as np
from environmental_load_reference import environmental_load, POINTS, _array
from resolver_reference import evaluate


def inspect_interaction(flow, velocity, omega, command_v, command_w,
                        points=POINTS, drag=None, speed_scale=1., force_scale=1.):
    if drag is None:
        drag = np.full(6, 2.)
    if not all(np.isfinite(s) and s > 0 for s in (speed_scale, force_scale)):
        raise ValueError('Reference scales must be finite and positive')
    flow = _array(flow, (6, 3), 'flow')
    v = _array(velocity, (3,), 'velocity')
    w = _array(omega, (3,), 'omega')
    vc = _array(command_v, (3,), 'command_v')
    wc = _array(command_w, (3,), 'command_w')
    r = _array(points, (6, 3), 'points')
    f, F, T = environmental_load(flow, v, w, r, drag)
    actual_local = v + np.cross(w, r)
    intended_local = vc + np.cross(wc, r)
    magnitudes = np.linalg.norm(f, axis=1)
    directions = np.zeros_like(f)
    # For unloaded regions, use a fixed illustrative projection direction;
    # their weight is zero and their scalar channel is not load-informative.
    directions[:, 0] = 1.
    np.divide(f, magnitudes[:, None], out=directions, where=magnitudes[:, None] > 0)
    V = np.einsum('ij,ij->i', directions, flow)
    U = np.einsum('ij,ij->i', directions, intended_local)
    theta = magnitudes / force_scale
    diagnostics = evaluate(V, U, np.full(6, speed_scale), theta)
    dissipation = float(np.sum(f * (flow - actual_local)))
    mismatch_work = float(F @ (v - vc) + T @ (w - wc))
    return dict(V=V, U=U, theta=theta, directions=directions,
                forces=f, force=F, torque=T, dissipation=dissipation,
                mismatch_work=mismatch_work, **diagnostics)


def verify():
    zero = np.zeros(3)
    still = np.zeros((6, 3))
    uniform = np.tile([1., 0., 0.], (6, 1))
    cases = 0

    def check(a, b):
        np.testing.assert_allclose(a, b, rtol=0, atol=1e-11)

    # Stationary body and command, in a uniform moving fluid.
    a = inspect_interaction(uniform, zero, zero, zero, zero)
    check(a['force'], [12., 0., 0.]); check(a['R'], 12.)
    check(a['dissipation'], 12.); cases += 1
    # Co-moving body and command: no drag.
    b = inspect_interaction(uniform, [1,0,0], zero, [1,0,0], zero)
    check(b['R'], 0.); check(b['force'], zero); cases += 1
    # Critical counterexample: zero diagnostic with nonzero physical load.
    c = inspect_interaction(uniform, zero, zero, [1,0,0], zero)
    check(c['R'], 0.); check(c['force'], [12., 0., 0.]); cases += 1
    # Shear produces torque without resultant force.
    shear = still.copy(); shear[0,1], shear[1,1] = 1., -1.
    d = inspect_interaction(shear, zero, zero, zero, zero)
    check(d['force'], zero); check(d['torque'], [0,0,4.]); check(d['R'], 4.); cases += 1
    # Independent virtual-work identity for the chosen projection and scales.
    rng = np.random.default_rng(42)
    for _ in range(100):
        q = inspect_interaction(rng.normal(size=(6,3)), *rng.normal(size=(4,3)),
                                speed_scale=2., force_scale=3.)
        check(6. * q['R'], q['dissipation'] + q['mismatch_work'])
        assert q['dissipation'] >= -1e-11
    cases += 100
    # Shared body motion changes all loads; resolver evaluates, not drives it.
    local = still.copy(); local[0,0] = 1.
    initial = inspect_interaction(local, zero, zero, zero, zero)
    next_v = .1 * initial['force'] / 10.  # explicit translation step, kg and s
    after = inspect_interaction(local, next_v, zero, zero, zero)
    check(next_v, [.02,0,0]); check(after['forces']-initial['forces'], np.tile([-.04,0,0], (6,1)))
    cases += 1
    for scale in (0., -1., np.nan):
        try:
            inspect_interaction(uniform, zero, zero, zero, zero, speed_scale=scale)
        except ValueError:
            cases += 1
        else:
            raise AssertionError('Invalid reference scale accepted')
    print('PHYSICAL–RESOLVER BRIDGE EXPERIMENT')
    print('Assumed drag model; candidate load-aligned channels; no forced zero residual.')
    print(f"Stationary body, uniform current: R={a['R']:.6f}; F={a['force']}")
    print(f"Co-moving body: R={b['R']:.6f}; F={b['force']}")
    print(f"Zero-residual counterexample: R={c['R']:.6f}; F={c['force']}")
    print(f"Shear: R={d['R']:.6f}; F={d['force']}; torque={d['torque']}")
    print(f"One-step velocity: {next_v}; all six regional loads changed.")
    print(f'PASS: {cases} bridge checks (including 100 seeded identity checks).')
    print('Scope: physical load and resolver evaluated together; R is a normalized')
    print('power-like diagnostic, not a validated closure or navigation correction.')


if __name__ == '__main__':
    verify()
