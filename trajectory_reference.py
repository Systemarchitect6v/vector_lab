"""Six-region time-domain reference experiment for vector_lab.

Uses the existing interaction resolver and assumed linear-drag model. The
resolver is evaluated at every time step but never used to force equilibrium.
This is a forward simulation with known synthetic flow, not a navigation
estimator. Spherical inertia, rigid geometry and explicit time integration
are provisional reference assumptions. No vacuum model is used.
"""
import numpy as np
from environmental_load_reference import POINTS, _array
from interaction_resolver_reference import inspect_interaction


def rotation_step(omega, dt):
    """World-frame rotation increment from a constant angular rate."""
    a = omega * dt
    angle = np.linalg.norm(a)
    x, y, z = a
    K = np.array([[0., -z, y], [z, 0., -x], [-y, x, 0.]])
    # sin(angle)/angle and (1-cos(angle))/angle**2, stable near zero.
    return np.eye(3) + np.sinc(angle / np.pi) * K + \
        .5 * np.sinc(angle / (2 * np.pi))**2 * (K @ K)


def simulate(flow, duration=5., dt=.01, mass=10., inertia=5.,
             position=(0., 0., 0.), velocity=(0., 0., 0.),
             omega=(0., 0., 0.), command_v=(0., 0., 0.),
             command_w=(0., 0., 0.), points=POINTS, drag=None):
    """Propagate position, velocity, attitude and angular rate in world frame.

    flow(t, locations) returns six world-frame medium velocities in m/s.
    inertia is a scalar moment of inertia (kg m^2) for a spherical inertia
    tensor. Commands are world-frame reference rates, NOT applied propulsion.
    The simulation is passive: environmental loads alone drive the body.
    """
    if not all(np.isfinite(x) and x > 0 for x in (duration, dt, mass, inertia)):
        raise ValueError('Duration, step, mass and inertia must be positive and finite')
    p = _array(position, (3,), 'position').copy()
    v = _array(velocity, (3,), 'velocity').copy()
    w = _array(omega, (3,), 'omega').copy()
    r_body = _array(points, (6,3), 'points').copy()
    b = _array(np.full(6, 2.) if drag is None else drag, (6,), 'drag')
    if np.any(b <= 0):
        raise ValueError('Drag coefficients must be positive')
    # Sufficient conservative step restriction for linear drag damping;
    # not a general stability guarantee for arbitrary input fields.
    A = np.zeros((18, 6))
    for i, r in enumerate(r_body):
        x, y, z = r
        skew = np.array([[0., -z, y], [z, 0., -x], [-y, x, 0.]])
        A[3*i:3*i+3] = np.sqrt(b[i]) * np.hstack((np.eye(3), -skew))
    invsqrt = np.diag([1/np.sqrt(mass)]*3 + [1/np.sqrt(inertia)]*3)
    max_rate = np.linalg.eigvalsh(invsqrt @ A.T @ A @ invsqrt)[-1]
    if dt * max_rate > .5:
        raise ValueError('Step too large for reference drag damping; reduce dt')
    n = round(duration/dt)
    if n < 1 or not np.isclose(n*dt, duration, rtol=1e-12, atol=1e-12):
        raise ValueError('Duration must be a whole number of time steps')
    Q = np.eye(3)
    history = {name: [] for name in ('time', 'position', 'velocity', 'omega',
                                     'attitude', 'R', 'E', 'G', 'force', 'torque', 'forces')}
    for k in range(n+1):
        t = k * dt
        r = r_body @ Q.T
        field = flow(t, p + r)
        q = inspect_interaction(field, v, w, command_v, command_w, r, b)
        sample = dict(time=t, position=p, velocity=v, omega=w, attitude=Q,
                      **{name: q[name] for name in ('R','E','G','force','torque','forces')})
        for name, value in sample.items():
            history[name].append(np.array(value, copy=True))
        if k < n:
            # Explicit first-order integration. With spherical inertia,
            # omega_dot = torque / inertia in world coordinates.
            p = p + dt * v
            Q = rotation_step(w, dt) @ Q
            v = v + dt * q['force'] / mass
            w = w + dt * q['torque'] / inertia
    return {name: np.asarray(values) for name, values in history.items()}


def verify():
    def uniform(t, locations):
        return np.tile([1.,0.,0.], (6,1))
    def still(t, locations):
        return np.zeros((6,3))
    ntests = 0
    T = 5.
    # Analytic translation: dv/dt = 1.2*(1-v), starting from rest.
    exact_v = 1. - np.exp(-1.2*T)
    exact_x = T - (1. - np.exp(-1.2*T))/1.2
    errors = []
    for dt in (.04, .02, .01):
        a = simulate(uniform, T, dt)
        errors.append(abs(a['position'][-1,0] - exact_x))
        np.testing.assert_allclose(a['position'][:,1:], 0., atol=1e-12)
        np.testing.assert_allclose(a['omega'], 0., atol=1e-12)
        assert np.all(np.diff(a['velocity'][:,0]) >= -1e-12)
    assert errors[0] > 1.8*errors[1] and errors[1] > 1.8*errors[2]
    assert errors[-1] < 2e-4
    assert abs(a['velocity'][-1,0]-exact_v) < 1e-4
    ntests += 1
    print(f'Uniform current at {T:g} s: position={a["position"][-1,0]:.8f} m, analytic={exact_x:.8f} m')
    print(f'Final velocity={a["velocity"][-1,0]:.8f} m/s, analytic={exact_v:.8f} m/s')
    print('Position errors for dt=0.04, 0.02, 0.01 s:', [f'{e:.8f}' for e in errors])
    # Co-moving initial state: translation with zero environmental force.
    a = simulate(uniform, 1., .01, velocity=(1.,0.,0.), command_v=(1.,0.,0.))
    np.testing.assert_allclose(a['position'][-1], [1.,0.,0.], atol=1e-12)
    np.testing.assert_allclose(a['force'], 0., atol=1e-12)
    np.testing.assert_allclose(a['R'], 0., atol=1e-12)
    ntests += 1
    # Rotational damping in stationary fluid: isotropic 8 N m s for default geometry.
    # d omega_z / dt = -1.6 omega_z. Initial spin is 1 rad/s.
    a = simulate(still, 2., .01, omega=(0.,0.,1.))
    exact_w = np.exp(-1.6*2.)
    exact_angle = (1.-exact_w)/1.6
    angle = np.arctan2(a['attitude'][-1,1,0], a['attitude'][-1,0,0])
    assert abs(a['omega'][-1,2]-exact_w) < .002
    assert abs(angle-exact_angle) < .002
    np.testing.assert_allclose(a['position'], 0., atol=1e-12)
    np.testing.assert_allclose(a['attitude'] @ a['attitude'].transpose(0,2,1),
                               np.broadcast_to(np.eye(3),a['attitude'].shape), atol=1e-12)
    np.testing.assert_allclose(np.linalg.det(a['attitude']), 1., atol=1e-12)
    assert np.all(np.diff(np.sum(a['omega']**2,axis=1)) <= 1e-12)
    ntests += 1
    print(f'Rotational damping: omega_z={a["omega"][-1,2]:.8f} rad/s, analytic={exact_w:.8f} rad/s')
    print(f'Attitude angle={angle:.8f} rad, analytic={exact_angle:.8f} rad')
    # Zero R does not determine motion: changing the diagnostic command does
    # not change the physical trajectory in the absence of applied control.
    b = simulate(uniform, 1., .01, command_v=(1.,0.,0.))
    c = simulate(uniform, 1., .01, command_v=(0.,0.,0.))
    np.testing.assert_allclose(b['R'], 0., atol=1e-12)
    assert c['R'][0] > 0. and b['force'][0,0] > 0.
    for name in ('position','velocity','omega','attitude','force','torque'):
        np.testing.assert_array_equal(b[name],c[name])
    ntests += 1
    print(f'Zero-R counterexample: initial force={b["force"][0,0]:.2f} N; final position={b["position"][-1,0]:.8f} m')
    # A spatially varying field: solid-body fluid rotation drives body rotation.
    def rotating_flow(t, locations):
        return np.cross(np.array([0.,0.,.5]), locations)
    a = simulate(rotating_flow, 2., .01)
    exact_w = .5*(1.-np.exp(-1.6*2.))
    assert abs(a['omega'][-1,2]-exact_w) < .001
    np.testing.assert_allclose(a['position'],0.,atol=1e-12)
    ntests += 1
    # Local flow perturbation followed by shared body motion affects six loads.
    def local_flow(t, locations):
        q = np.zeros((6,3)); q[0,0] = 1.; return q
    a = simulate(local_flow, 1., .1)
    assert np.count_nonzero(np.linalg.norm(a['forces'][1]-a['forces'][0],axis=1)>1e-12)==6
    np.testing.assert_allclose(a['velocity'][1], [.02,0.,0.], atol=1e-12)
    ntests += 1
    # Reject an excessively large numerical step.
    try:
        simulate(uniform, 1., 1.)
    except ValueError:
        ntests += 1
    else:
        raise AssertionError('Oversized step accepted')
    print(f'PASS: {ntests} time-domain verification groups.')
    print('Scope: synthetic known-flow forward simulation; resolver is diagnostic only;')
    print('no independent trajectory measurements, drift reduction or estimator comparison.')


if __name__ == '__main__':
    verify()
