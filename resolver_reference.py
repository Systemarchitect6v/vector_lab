"""Reference environmental–intentional resolver for vector_lab.

Implements the normalized equations in MASTER_FRAMEWORK.md and connects the
existing collective_balance.py experiment to those equations. Inputs must be
six compatible, time- and frame-aligned comparison channels. No raw-sensor
mapping, physical coupling law, or trajectory propagation is supplied.

The optional redistribution experiment constructs a hypothetical V at fixed U,
scales and nonzero theta. It never changes the measured inputs. Its sum
preservation is imposed algebraically, not evidence of physical equilibrium.
"""
import numpy as np
from collective_balance import redistribute


def _six(value, name):
    a = np.asarray(value, dtype=float)
    if a.shape != (6,) or not np.all(np.isfinite(a)):
        raise ValueError(f"{name} must have six finite components")
    return a


def evaluate(V, U, scales, theta):
    """Evaluate delta, e, R, E and G using declared channel scales."""
    V, U, s, theta = (_six(a, n) for a, n in
                     ((V, 'V'), (U, 'U'), (scales, 'scales'), (theta, 'theta')))
    if np.any(s <= 0):
        raise ValueError('Scales must be positive')
    with np.errstate(over='raise', divide='raise', invalid='raise'):
        delta = (V - U) / s
        e = delta * theta
        R = float(e.sum())
        E = float(np.linalg.norm(e))
        G = float(np.linalg.norm(delta))
    if not np.all(np.isfinite([R, E, G])):
        raise ValueError('Nonfinite diagnostics')
    return dict(delta=delta, e=e, R=R, E=E, G=G)


def project_theta(delta, theta0, epsilon=1e-12):
    """Regularized reference projection, separate from redistribution."""
    d, t = _six(delta, 'delta'), _six(theta0, 'theta0')
    if not np.isfinite(epsilon) or epsilon <= 0:
        raise ValueError('epsilon must be finite and positive')
    with np.errstate(over='raise', divide='raise', invalid='raise'):
        result = t - d * ((d @ t) / (d @ d + epsilon))
    return _six(result, 'projected theta')


def hypothetical_response(V, U, scales, theta, index, change_V, weights=None):
    """Perturb V[index] and construct an algebraically balanced candidate V.

    Holds U, scales and theta fixed. Receiving weights are explicitly
    provisional. Requires nonzero theta in every channel for inversion.
    Preserves the original R, which need not be zero. This is not a sensor
    correction, a prediction, or a claim about actual environmental response.
    """
    before = evaluate(V, U, scales, theta)
    U, s, t = _six(U, 'U'), _six(scales, 'scales'), _six(theta, 'theta')
    if np.any(t == 0):
        raise ValueError('Nonzero theta required for candidate inversion')
    if not isinstance(index, (int, np.integer)) or not 0 <= index < 6:
        raise ValueError('Invalid direction index')
    if not np.isscalar(change_V) or not np.isfinite(change_V):
        raise ValueError('change_V must be a finite scalar')
    with np.errstate(over='raise', divide='raise', invalid='raise'):
        change_e = (change_V / s[index]) * t[index]
        candidate_e = redistribute(before['e'], index, change_e, weights)
        candidate_V = U + s * (candidate_e / t)
    return candidate_V, evaluate(candidate_V, U, s, t)


def verify():
    # Synthetic matched channels; no claim that they represent actual forces.
    U = np.array([2., 3., 4., 5., 6., 7.])
    s = np.array([2., 1., 4., 2., 1., 2.])
    theta = np.array([1., 2., 0.5, 1., 2., 0.5])
    initial_e = np.array([.6, -.6, .3, -.3, .2, -.2])
    V = U + s * initial_e / theta
    original = V.copy()
    before = evaluate(V, U, s, theta)
    np.testing.assert_allclose(before['e'], initial_e, atol=1e-12)
    np.testing.assert_allclose(before['R'], 0, atol=1e-12)
    assert before['E'] > 0 and before['G'] > 0
    cases = 0
    for base in (V, V + 0.1 * s / theta):
        reference = evaluate(base, U, s, theta)
        for weights in (None, [1, 2, 3, 4, 5, 6]):
            for index in range(6):
                for change in (-0.4, 0., 0.4):
                    candidate, after = hypothetical_response(base, U, s, theta, index, change, weights)
                    np.testing.assert_allclose(after['R'], reference['R'], atol=1e-12, rtol=0)
                    np.testing.assert_allclose(candidate[index] - base[index], change, atol=1e-12, rtol=0)
                    if change:
                        assert np.all(np.abs((after['e'] - reference['e'])[np.arange(6) != index]) > 1e-12)
                    cases += 1
    np.testing.assert_array_equal(V, original)
    # Changing units and scales together leaves normalized diagnostics invariant.
    units = np.array([100., 100., 100., 0.01, 0.01, 0.01])
    converted = evaluate(V * units, U * units, s * units, theta)
    np.testing.assert_allclose(converted['e'], before['e'], atol=1e-12)
    # Projection operates on theta only; it does not correct V or delta.
    t0 = np.ones(6)
    d = np.array([1., 2., -1., 0.5, -0.2, 0.4])
    tstar = project_theta(d, t0)
    np.testing.assert_allclose(d @ tstar, (d @ t0)*1e-12/(d @ d + 1e-12), atol=1e-12)
    np.testing.assert_array_equal(project_theta(np.zeros(6), t0), t0)
    for bad_scales in ([1, 1, 1, 1, 1, 0], [1, 1, 1, 1, 1, -1]):
        try:
            evaluate(V, U, bad_scales, theta)
        except ValueError:
            pass
        else:
            raise AssertionError('Invalid scale accepted')
    try:
        hypothetical_response(V, U, s, [1, 1, 1, 1, 1, 0], 0, 0.4)
    except ValueError:
        pass
    else:
        raise AssertionError('Zero theta accepted for inversion')
    candidate, after = hypothetical_response(V, U, s, theta, 0, .4)
    print('ENVIRONMENTAL–INTENTIONAL REFERENCE EXPERIMENT')
    print('Synthetic channels; equal receiving weights; U, scales and theta fixed.')
    print('Before e:', np.round(before['e'], 6))
    print('After  e:', np.round(after['e'], 6))
    print(f"R before/after: {before['R']:.12f} / {after['R']:.12f}")
    print(f"E before/after: {before['E']:.6f} / {after['E']:.6f}")
    print(f"G before/after: {before['G']:.6f} / {after['G']:.6f}")
    print(f'PASS: {cases} redistribution cases plus normalization, projection and input checks.')
    print('Scope: synthetic algebraic candidate only; no measured or propagated physical state.')


if __name__ == '__main__':
    verify()
