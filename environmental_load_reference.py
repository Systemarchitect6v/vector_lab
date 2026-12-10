"""Provisional six-direction physical mapping for vector_lab.

A rigid body with six lumped environmental interaction regions in a known fluid.
This is an illustrative linear drag model, not a calibrated ship, vacuum model,
full navigation estimator, or a derivation of the resolver's zero-sum condition.
All vectors are expressed in a common instantaneous Cartesian frame, with
positions relative to the center of mass. No individual molecules are modeled.
"""
import numpy as np

DIRECTIONS = ('Forward', 'Aft', 'Port', 'Starboard', 'Zenith', 'Nadir')
# Right-handed illustrative frame: x forward, y port, z up.
# Distances from center of mass in metres; illustrative geometry only.
POINTS = np.array([[1., 0., 0.], [-1., 0., 0.], [0., 1., 0.],
                   [0., -1., 0.], [0., 0., 1.], [0., 0., -1.]])


def _array(value, shape, name):
    a = np.asarray(value, dtype=float)
    if a.shape != shape or not np.all(np.isfinite(a)):
        raise ValueError(f'{name} must be finite with shape {shape}')
    return a


def environmental_load(flow, velocity, omega, points, drag):
    """Return six force vectors (N), net force (N), and torque (N m).

    flow: six local medium velocities (m/s); velocity: body center velocity
    (m/s); omega: body angular velocity (rad/s); points: offsets (m);
    drag: six positive linear drag coefficients (N s/m).
    The local force law is assumed, not inferred from the zero-sum equation.
    """
    flow = _array(flow, (6, 3), 'flow')
    v = _array(velocity, (3,), 'velocity')
    w = _array(omega, (3,), 'omega')
    r = _array(points, (6, 3), 'points')
    b = _array(drag, (6,), 'drag')
    if np.any(b <= 0):
        raise ValueError('Drag coefficients must be positive')
    local_body_velocity = v + np.cross(w, r)
    forces = b[:, None] * (flow - local_body_velocity)
    torque = np.cross(r, forces).sum(axis=0)
    return forces, forces.sum(axis=0), torque


def verify():
    r = POINTS.copy()
    b = np.full(6, 2.)  # N s/m, illustrative
    zero = np.zeros(3)
    still = np.zeros((6, 3))
    uniform = np.tile([1., 0., 0.], (6, 1))
    cases = 0

    def check(actual, expected):
        np.testing.assert_allclose(actual, expected, atol=1e-12, rtol=0)

    # 1. Uniform current produces net force but no torque for this symmetric body.
    f, F, T = environmental_load(uniform, zero, zero, r, b)
    check(F, [12, 0, 0]); check(T, zero); cases += 1
    print('Uniform current: net force (N) =', F, '; torque (N m) =', T)

    # 2. A body moving with a uniform medium has no relative drag in this model.
    f, F, T = environmental_load(uniform, [1, 0, 0], zero, r, b)
    check(f, still); check(F, zero); check(T, zero); cases += 1

    # 3. Opposite local transverse flows produce a force couple.
    shear = still.copy()
    shear[0, 1], shear[1, 1] = 1., -1.
    f, F, T = environmental_load(shear, zero, zero, r, b)
    check(F, zero); check(T, [0, 0, 4]); cases += 1
    print('Opposing transverse flow: net force (N) =', F, '; torque (N m) =', T)

    # 4. A change in body translation affects all six local relative velocities.
    f0, _, _ = environmental_load(uniform, zero, zero, r, b)
    f1, _, _ = environmental_load(uniform, [0.1, 0, 0], zero, r, b)
    check(f1 - f0, np.tile([-0.2, 0, 0], (6, 1))); cases += 1

    # 5. A stationary fluid removes body kinetic energy in this drag model.
    v, w = np.array([.2, -.3, .4]), np.array([.1, .2, -.3])
    f, F, T = environmental_load(still, v, w, r, b)
    power = F @ v + T @ w
    expected_power = -np.sum(b * np.sum((v + np.cross(w, r))**2, axis=1))
    check(power, expected_power); assert power < 0; cases += 1

    # 6. Controlled one-region perturbation -> shared body motion -> six loads.
    # Pure translation, because this chosen force is through the center of mass.
    # One explicit time step only; no general attitude/trajectory integration.
    changed = still.copy(); changed[0, 0] = 1.
    f0, F0, T0 = environmental_load(changed, zero, zero, r, b)
    check(F0, [2, 0, 0]); check(T0, zero)
    mass, dt = 10., 0.1  # kg, s; illustrative
    v_next = dt * F0 / mass
    f1, _, _ = environmental_load(changed, v_next, zero, r, b)
    check(v_next, [.02, 0, 0]); check(f1-f0, np.tile([-.04, 0, 0], (6, 1)))
    assert np.count_nonzero(np.linalg.norm(f1-f0, axis=1) > 1e-12) == 6
    cases += 1
    print('One-region perturbation: shared body velocity after one step (m/s) =', v_next)
    print('Direction       Initial Fx (N)   Next Fx (N)')
    for name, a, c in zip(DIRECTIONS, f0[:, 0], f1[:, 0]):
        print(f'{name:<15} {a:>14.3f} {c:>13.3f}')

    # 7. Input validation.
    try:
        environmental_load(still, zero, zero, r, [1, 1, 1, 1, 1, 0])
    except ValueError:
        cases += 1
    else:
        raise AssertionError('Invalid drag coefficient accepted')
    print(f'PASS: {cases} deterministic physical-model checks.')
    print('Scope: assumed linear drag and geometry; no measured field, calibrated coefficients,')
    print('resolver-to-motion closure, or navigation performance validation.')


if __name__ == '__main__':
    print('SIX-DIRECTION ENVIRONMENTAL LOAD REFERENCE')
    verify()
