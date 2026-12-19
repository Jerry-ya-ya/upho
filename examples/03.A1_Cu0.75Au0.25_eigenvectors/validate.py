"""Validate all exported complex modes against the source dynamical matrices."""
from pathlib import Path
import json
import numpy as np
import phonopy
import yaml

root = Path(__file__).resolve().parent
def read_points():
    # Parse one q point at a time: the full YAML is too large to load safely.
    with (root / "band.yaml").open(encoding="utf-8") as stream:
        block = []
        for line in stream:
            if line.startswith("- q-position:"):
                if block:
                    yield yaml.load("".join(block), Loader=yaml.CSafeLoader)[0]
                block = [line]
            elif block:
                block.append(line)
        if block:
            yield yaml.load("".join(block), Loader=yaml.CSafeLoader)[0]
count = 0
reference = json.loads((root / "path_reference.json").read_text())
expected = np.concatenate([np.linspace(a, b, 51) for a, b in reference["actual_endpoints"]])
model = phonopy.load(unitcell_filename=str(root / "POSCAR"),
                     supercell_matrix=[1, 1, 1], primitive_matrix=np.eye(3),
                     force_constants_filename=str(root / "FORCE_CONSTANTS"))
max_orthogonality = max_residual = 0.0
frequencies = []
for point in read_points():
    assert np.allclose(point["q-position"], expected[count], atol=1e-7)
    count += 1
    bands = point["band"]
    assert len(bands) == 324
    values = np.array([b["eigenvector"] for b in bands])
    assert values.shape == (324, 108, 3, 2) and np.isfinite(values).all()
    eigenvectors = (values[..., 0] + 1j * values[..., 1]).reshape(324, 324).T
    f = np.array([b["frequency"] for b in bands])
    assert np.isfinite(f).all()
    frequencies.extend(f.tolist())
    if count % 51 == 0: print(f"Validated {count}/306 q points", flush=True)
    matrix = model.get_dynamical_matrix_at_q(point["q-position"])
    eigenvalues = np.sign(f) * (f / model.unit_conversion_factor) ** 2
    orthogonality = np.max(np.abs(eigenvectors.conj().T @ eigenvectors - np.eye(324)))
    residual = np.linalg.norm(matrix @ eigenvectors - eigenvectors * eigenvalues) / max(np.linalg.norm(matrix), 1e-15)
    max_orthogonality = max(max_orthogonality, float(orthogonality))
    max_residual = max(max_residual, float(residual))
assert count == 306
assert max_orthogonality < 1e-10
assert max_residual < 1e-8
report = dict(phonopy_version=phonopy.__version__, qpoints=count, modes_per_qpoint=324,
              total_modes=count * 324, eigenvector_shape_per_mode=[108, 3, 2],
              max_orthogonality_error=max_orthogonality,
              max_relative_eigenproblem_residual=max_residual,
              minimum_signed_frequency_THz=min(frequencies))
(root / "validation.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report, indent=2))
