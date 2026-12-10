"""Reproduce statistical balance results from ContinuousMediumEngine.

Place beside engine.py; run: python audit_resonance.py
This is a static Monte Carlo audit, not a trajectory or navigation benchmark.
"""
import argparse
import json
import numpy as np
from engine import ContinuousMediumEngine


def summarize(states, lower, upper, threshold):
    magnitude = np.linalg.norm(states, axis=1)
    imbalance = np.linalg.norm(states[:, ::2] + states[:, 1::2], axis=1)
    in_envelope = (magnitude >= lower) & (magnitude <= upper)
    balanced = imbalance <= threshold
    return {
        'trials': len(states),
        'magnitude_count': int(in_envelope.sum()),
        'balance_count': int(balanced.sum()),
        'joint_count': int((in_envelope & balanced).sum()),
        'magnitude_percent': float(100 * in_envelope.mean()),
        'balance_percent': float(100 * balanced.mean()),
        'joint_percent': float(100 * (in_envelope & balanced).mean()),
        'mean_imbalance': float(imbalance.mean()),
        'rms_imbalance': float(np.sqrt(np.mean(imbalance ** 2))),
    }


def run(trials, seed, lower, upper, threshold):
    # Reset the legacy NumPy RNG for each condition, matching engine.py.
    np.random.seed(seed)
    uniform = np.random.uniform(-1, 1, (trials, 6))
    rows = [{'condition': 'independent_uniform', 'C': None, 'sigma': None,
             **summarize(uniform, lower, upper, threshold)}]
    for c, sigma in [(0.0, 0.10), (0.85, 0.10), (0.85, 0.05), (1.0, 0.10)]:
        np.random.seed(seed)
        engine = ContinuousMediumEngine(coupling_strength=c, substrate_noise=sigma)
        states = np.array([engine.generate_coupled_state() for _ in range(trials)])
        # Check that our diagnostic definitions agree with the supplied engine.
        expected = np.array([engine.evaluate_resonance(s) for s in states])
        np.testing.assert_allclose(expected[:, 0], np.linalg.norm(states, axis=1))
        np.testing.assert_allclose(expected[:, 1], np.linalg.norm(states[:, ::2] + states[:, 1::2], axis=1))
        rows.append({'condition': 'engine', 'C': c, 'sigma': sigma,
                     'theoretical_rms': float(np.sqrt((1-c)**2 + 3*sigma**2)),
                     **summarize(states, lower, upper, threshold)})
    return {'seed': seed, 'numpy_version': np.__version__,
            'magnitude_envelope': [lower, upper], 'imbalance_threshold': threshold,
            'interpretation': 'Independent state samples; no temporal or physical trajectory propagation.',
            'results': rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trials', type=int, default=10000)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--lower', type=float, default=1.2)
    parser.add_argument('--upper', type=float, default=1.8)
    parser.add_argument('--threshold', type=float, default=0.25)
    parser.add_argument('--json', action='store_true', help='Print full machine-readable results')
    args = parser.parse_args()
    if args.trials < 1 or not 0 <= args.seed < 2**32 or not np.isfinite([args.lower, args.upper, args.threshold]).all() or not 0 <= args.lower <= args.upper or args.threshold < 0:
        parser.error('Require positive trial count, valid uint32 seed and finite nonnegative ordered bounds.')
    report = run(args.trials, args.seed, args.lower, args.upper, args.threshold)
    if args.json:
        print(json.dumps(report, indent=2))
        return
    print(f"Seed: {args.seed}; NumPy: {report['numpy_version']}; trials per condition: {args.trials}")
    print(f"Magnitude: [{args.lower}, {args.upper}]; imbalance <= {args.threshold}")
    print(f"{'Condition':<22} {'C':>6} {'sigma':>6} {'Magnitude %':>12} {'Balance %':>10} {'Joint %':>9} {'RMS':>9}")
    for r in report['results']:
        c = '-' if r['C'] is None else f"{r['C']:.2f}"
        s = '-' if r['sigma'] is None else f"{r['sigma']:.2f}"
        print(f"{r['condition']:<22} {c:>6} {s:>6} {r['magnitude_percent']:12.2f} {r['balance_percent']:10.2f} {r['joint_percent']:9.2f} {r['rms_imbalance']:9.5f}")
    print(report['interpretation'])


if __name__ == '__main__':
    main()
