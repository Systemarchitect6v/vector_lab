"""Provisional all-six collective balance model for vector_lab.

This is a mathematical experiment, not a physical coupling law or a navigation
engine. The inputs are six dimensionless weighted contributions e_i from the
master specification (e = delta * theta). They are not raw environmental
measurements. An imposed change in one contribution is retained, while the
other five compensate according to explicit positive relative weights.

This preserves the initial scalar sum by construction. It does not prove
physical equilibrium, recover an unknown trajectory, or determine V, U, theta,
or a temporal response. Equal weights are a neutral demonstration choice only.
The original engine.py and its audit remain unchanged.
"""

import numpy as np

DIRECTIONS = ("Forward", "Aft", "Port", "Starboard", "Zenith", "Nadir")


def redistribute(contributions, index, change, weights=None):
    """Return a new six-component state preserving the original scalar sum.

    `weights` contains six positive relative receiving weights; the weight of
    the perturbed channel is ignored. `change` is in normalized contribution
    units. No input array is mutated.
    """
    e = np.asarray(contributions, dtype=float)
    if e.shape != (6,) or not np.all(np.isfinite(e)):
        raise ValueError("Provide six finite normalized contributions.")
    if not isinstance(index, (int, np.integer)) or not 0 <= index < 6:
        raise ValueError("Index must be an integer between 0 and 5.")
    if not np.isscalar(change) or not np.isfinite(change):
        raise ValueError("Change must be a finite scalar.")
    w = np.ones(6) if weights is None else np.asarray(weights, dtype=float).copy()
    if w.shape != (6,) or not np.all(np.isfinite(w)) or np.any(w <= 0):
        raise ValueError("Provide six finite positive relative weights.")
    w[index] = 0.0
    w /= np.max(w)  # scale first to prevent overflow in the sum
    w /= np.sum(w)
    new = e - change * w
    new[index] = e[index] + change
    if not np.all(np.isfinite(new)):
        raise ValueError("Change produces nonfinite output.")
    return new


def verify():
    initial = np.array([0.60, -0.60, 0.30, -0.30, 0.20, -0.20])
    original = initial.copy()
    cases = 0
    for base in (initial, initial + 0.1):
        for weights in (None, [1, 2, 3, 4, 5, 6]):
            for index in range(6):
                for change in (-0.2, 0.0, 0.2):
                    new = redistribute(base, index, change, weights)
                    np.testing.assert_allclose(new.sum(), base.sum(), atol=1e-12, rtol=0)
                    np.testing.assert_allclose(new[index] - base[index], change, atol=1e-12, rtol=0)
                    others = np.arange(6) != index
                    if change != 0:
                        assert np.all(np.sign(new[others] - base[others]) == -np.sign(change))
                    else:
                        np.testing.assert_array_equal(new, base)
                    cases += 1
    np.testing.assert_array_equal(initial, original)
    example = redistribute(initial, 0, 0.2)
    np.testing.assert_allclose(example, [0.8, -0.64, 0.26, -0.34, 0.16, -0.24], atol=1e-12, rtol=0)
    print("PROVISIONAL COLLECTIVE BALANCE EXPERIMENT")
    print("Equal receiving weights; normalized contributions only.")
    print(f"{'Direction':<12} {'Before':>10} {'After':>10} {'Change':>10}")
    for name, old, new in zip(DIRECTIONS, initial, example):
        print(f"{name:<12} {old:10.2f} {new:10.2f} {new-old:10.2f}")
    print(f"Initial sum: {initial.sum():.12f}")
    print(f"Final sum:   {example.sum():.12f}")
    print(f"PASS: {cases} deterministic redistribution cases.")
    print("Scope: algebraic sum preservation by construction; no physical or temporal validation.")


if __name__ == '__main__':
    verify()
