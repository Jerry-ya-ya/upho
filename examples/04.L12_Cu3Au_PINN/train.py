"""Rayleigh PINN for ordered Cu3Au, first Gamma-X segment."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import phonopy
from scipy.optimize import minimize
import yaml

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "02.L12_Cu3Au_eigenvectors"
WIDTH = 16


def load_data():
    data = yaml.safe_load((SOURCE / "band.yaml").read_text(encoding="utf8"))
    points = data["phonon"][10:36]
    q = np.array([p["q-position"] for p in points])
    np.testing.assert_allclose(q[:, 0], np.arange(10, 36) / 100)
    np.testing.assert_allclose(q[:, 1:], 0)
    bands = [p["band"][2] for p in points]
    f = np.array([b["frequency"] for b in bands])
    v = np.array([b["eigenvector"] for b in bands])
    ref = (v[..., 0] + 1j * v[..., 1]).reshape(len(q), 12)
    model = phonopy.load(unitcell_filename=str(SOURCE / "POSCAR"),
                         supercell_matrix=[2, 2, 2], primitive_matrix=np.eye(3),
                         force_constants_filename=str(SOURCE / "FORCE_CONSTANTS"))
    dm = np.stack([model.get_dynamical_matrix_at_q(k).copy() for k in q])
    factor = model.unit_conversion_factor
    np.testing.assert_allclose(apply_dm(dm, ref), ref * (f[:, None]/factor)**2,
                               atol=1e-10)
    return q[:, 0], dm, ref, f, factor


def apply_dm(dm, v):
    return np.einsum("nij,nj->ni", dm, v)


def inner(a, b):
    return (a.conj() * b).sum(axis=1, keepdims=True)


def forward(params, x):
    w = params[:2*WIDTH].reshape(2, WIDTH)
    out = params[2*WIDTH:].reshape(WIDTH+1, 24)
    h = np.tanh(x @ w)
    features = np.column_stack((h, np.ones(len(x))))
    y = features @ out
    z = y[:, :12] + 1j*y[:, 12:]
    norm = np.linalg.norm(z, axis=1, keepdims=True)
    if np.any(norm < 1e-12):
        raise ValueError("Cannot normalize a zero mode")
    return z/norm, norm, features, out


def rayleigh(dm, e):
    de = apply_dm(dm, e)
    lam = inner(e, de).real
    return lam[:, 0], de - lam*e


def objective(params, x, dm, anchors, targets):
    e, norm, features, out = forward(params, x)
    lam, r = rayleigh(dm, e)
    loss = np.vdot(r, r).real / len(x)
    # r is orthogonal to e, so the derivative through lambda cancels.
    grad = 2*(apply_dm(dm, r) - lam[:, None]*r) / len(x)
    overlap = inner(targets, e[anchors])
    loss += 1 - np.mean(abs(overlap)**2)
    grad[anchors] -= 2*targets*overlap / len(targets)
    # Backpropagate through complex normalization and the real MLP.
    dz = (grad - e*inner(e, grad).real) / norm
    dy = np.column_stack((dz.real, dz.imag))
    dh = (dy @ out[:-1].T) * (1 - features[:, :-1]**2)
    return loss, np.concatenate(((x.T @ dh).ravel(), (features.T @ dy).ravel()))


def main():
    s, dm, ref, f, factor = load_data()
    x = np.column_stack((np.linspace(-1, 1, len(s)), np.ones(len(s))))
    train = np.arange(len(s)) % 2 == 0
    train[-1] = True
    anchor = np.isin(np.arange(len(s)), [0, 12, 25])
    scale = np.max(np.linalg.norm(dm[train], axis=(1, 2)))
    args = x[train], dm[train]/scale, anchor[train], ref[anchor]
    rng = np.random.default_rng(42)
    start = rng.normal(0, 0.2, 2*WIDTH + (WIDTH+1)*24)
    _, grad = objective(start, *args)
    for direction in rng.normal(size=(5, len(start))):
        delta = direction * 1e-6
        diff = objective(start+delta, *args)[0] - objective(start-delta, *args)[0]
        np.testing.assert_allclose(diff/2e-6, grad @ direction, atol=1e-7)
    result = minimize(objective, start, args=args, jac=True, method="L-BFGS-B",
                      options=dict(maxiter=3000, ftol=1e-15, gtol=1e-10))
    e = forward(result.x, x)[0]
    lam, residual = rayleigh(dm, e)
    pred = np.sign(lam)*np.sqrt(abs(lam))*factor
    mac = abs(inner(ref, e)[:, 0])**2
    err = pred - f
    rel = np.linalg.norm(residual, axis=1)/np.linalg.norm(dm, axis=(1, 2))
    report = dict(iterations=int(result.nit), status=str(result.message),
                  loss=float(result.fun), test_rmse_THz=float(np.sqrt(np.mean(err[~train]**2))),
                  test_max_abs_THz=float(max(abs(err[~train]))),
                  test_min_MAC=float(min(mac[~train])), test_max_relative_residual=float(max(rel[~train])))
    print(json.dumps(report, indent=2))
    (HERE/"metrics.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")
    np.savez(HERE/"model.npz", params=result.x, s=s, modes=e)
    np.savetxt(HERE/"comparison.csv", np.column_stack((s, train, anchor, f, pred, err, mac, rel)),
               delimiter=",", fmt="%.12g", comments="",
               header="s,train,anchor,phonopy_THz,pinn_THz,error_THz,MAC,relative_residual")
    plot(s, f, pred, train, anchor)


def plot(s, f, pred, train, anchor):
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 5.6), sharex=True,
                                     height_ratios=[2.4, 1], layout="constrained")
    top.set_title("Ordered Cu₃Au   /   Γ–X   /   Mode 3", loc="left", weight="bold")
    top.plot(s, f, color="#153456", lw=2, label="Phonopy")
    top.scatter(s[~train], pred[~train], facecolors="white", edgecolors="#d55220",
                zorder=3, label="Rayleigh PINN (held out)")
    top.scatter(s[anchor], f[anchor], marker="D", color="#09867c", zorder=4, label="Mode anchors")
    top.set_ylabel("Frequency (THz)")
    top.legend(frameon=False)
    bottom.axhline(0, color="#153456", lw=1)
    bottom.scatter(s[~train], 1e6*(pred-f)[~train], color="#d55220")
    bottom.set_ylabel("PINN − Phonopy\n(MHz)")
    bottom.set_xlabel("Γ–X path coordinate s    /    q = (s, 0, 0)")
    for ax in (top, bottom):
        ax.grid(axis="y", alpha=.22)
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(HERE/"comparison.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
