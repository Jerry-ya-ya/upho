"""Paired mode interpolation experiment. Run from the project environment."""
import csv
from train import HERE, WIDTH, forward, inner, load_data, objective, rayleigh
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize

OUT = HERE / "ablation"
SEEDS = range(42, 47)
COUNTS = (2, 3, 5, 9, 14)


def spline(s, v, test):
    # Align adjacent anchors without consulting any held-out vector.
    v = v.copy()
    for i in range(1, len(v)):
        v[i] *= np.exp(-1j*np.angle(np.vdot(v[i-1], v[i])))
    z = CubicSpline(s, v, axis=0)(test)
    return z / np.linalg.norm(z, axis=1, keepdims=True)


def save(name, rows):
    with (OUT/name).open("w", newline="", encoding="utf8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True)
    s, dm, ref, f, factor = load_data()
    x = np.column_stack((np.linspace(-1, 1, len(s)), np.ones(len(s))))
    order = [0, 25, 12, 6, 18, 2, 8, 14, 22, 4, 10, 16, 20, 24]
    pool = np.sort(order)
    test = np.setdiff1d(np.arange(len(s)), pool)
    assert len(test) == 12 and len(np.unique(pool)) == 14
    a = dm[pool]/np.linalg.norm(dm[pool], axis=(1, 2)).max()
    runs, points = [], []

    def evaluate(method, seed, modes, fit=None):
        np.testing.assert_allclose(inner(modes, modes), 1, atol=1e-12)
        lam, _ = rayleigh(dm[test], modes)
        freq = np.sign(lam)*np.sqrt(abs(lam))*factor
        err = (freq-f[test])*1e6
        mismatch = 1 - abs(inner(ref[test], modes)[:, 0])**2
        key = dict(count=n, method=method, seed=seed)
        runs.append(dict(**key, anchors=" ".join(f"{s[i]:.2f}" for i in idx),
                         rmse_MHz=np.sqrt(np.mean(err**2)), mean_mismatch=mismatch.mean(),
                         max_abs_MHz=max(abs(err)), iterations=fit.nit if fit else 0,
                         status=fit.message if fit else "interpolation"))
        for j, i in enumerate(test):
            points.append(dict(**key, s=s[i], ref_THz=f[i], prediction_THz=freq[j],
                               error_MHz=err[j], mismatch=mismatch[j]))

    for n in COUNTS:
        idx = np.sort(order[:n])
        mask = np.isin(pool, idx)
        evaluate("Spline", "", spline(s[idx], ref[idx], s[test]))
        for seed in SEEDS:
            start = np.random.default_rng(seed).normal(0, .2, 2*WIDTH+(WIDTH+1)*24)
            # A=0 removes both the physics loss and its gradient exactly.
            for method, matrices in [("MLP", np.zeros_like(a)), ("PINN", a)]:
                fit = minimize(objective, start.copy(), args=(x[pool], matrices, mask, ref[idx]),
                               jac=True, method="L-BFGS-B",
                               options=dict(maxiter=3000, ftol=1e-15, gtol=1e-10))
                evaluate(method, seed, forward(fit.x, x[test])[0], fit)
        print(n, "finished", flush=True)
    save("runs.csv", runs)
    save("predictions.csv", points)


if __name__ == "__main__":
    main()
