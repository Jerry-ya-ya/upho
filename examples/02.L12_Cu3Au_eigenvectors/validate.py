"""Validate all exported complex modes against the source dynamical matrices."""
from pathlib import Path
import json
import numpy as np
import phonopy
import yaml

root = Path(__file__).resolve().parent
data = yaml.safe_load((root / "band.yaml").read_text(encoding="utf-8"))
model = phonopy.load(unitcell_filename=str(root / "POSCAR"),
                     supercell_matrix=[2, 2, 2], primitive_matrix=np.eye(3),
                     force_constants_filename=str(root / "FORCE_CONSTANTS"))
assert data["natom"] == 4 and data["nqpoint"] == 303
assert data["segment_nqpoint"] == [101, 101, 101]
assert len(data["phonon"]) == data["nqpoint"]
max_orthogonality = max_residual = 0.0
frequencies = []
for point in data["phonon"]:
    bands = point["band"]
    assert len(bands) == 12
    values = np.array([b["eigenvector"] for b in bands])
    assert values.shape == (12, 4, 3, 2) and np.isfinite(values).all()
    eigenvectors = (values[..., 0] + 1j * values[..., 1]).reshape(12, 12).T
    f = np.array([b["frequency"] for b in bands])
    assert np.isfinite(f).all()
    frequencies.extend(f.tolist())
    matrix = model.get_dynamical_matrix_at_q(point["q-position"])
    eigenvalues = np.sign(f) * (f / model.unit_conversion_factor) ** 2
    orthogonality = np.max(np.abs(eigenvectors.conj().T @ eigenvectors - np.eye(12)))
    residual = np.linalg.norm(matrix @ eigenvectors - eigenvectors * eigenvalues) / max(np.linalg.norm(matrix), 1e-15)
    max_orthogonality = max(max_orthogonality, float(orthogonality))
    max_residual = max(max_residual, float(residual))
assert max_orthogonality < 1e-10
assert max_residual < 1e-8
report = dict(phonopy_version=phonopy.__version__, qpoints=303, modes_per_qpoint=12,
              total_modes=3636, eigenvector_shape_per_mode=[4, 3, 2],
              max_orthogonality_error=max_orthogonality,
              max_relative_eigenproblem_residual=max_residual,
              minimum_signed_frequency_THz=min(frequencies))
(root / "validation.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report, indent=2))
