"""Controlled causal models and exact geometry; no language model or SAE training."""
from pathlib import Path
from itertools import product
import json
import platform
import numpy as np


def probe_and_patch():
    rng = np.random.default_rng(20261126)
    train_s = rng.choice([-1., 1.], 256)
    test_s = rng.choice([-1., 1.], 256)
    # The observed distribution has two identical copies of s. Only z[0]
    # is read by the known downstream computation margin(z) = 2*z[0].
    train = np.column_stack([train_s, train_s, rng.normal(size=256)])
    test = np.column_stack([test_s, test_s, rng.normal(size=256)])
    weight = np.linalg.lstsq(train[:, 1:2], train_s, rcond=None)[0]
    accuracy = np.mean(np.sign(test[:, 1:2] @ weight) == test_s)
    random_train = rng.permutation(np.tile([-1., 1.], 128))
    random_test = rng.permutation(np.tile([-1., 1.], 128))
    control_weight = np.linalg.lstsq(train[:, 1:2], random_train, rcond=None)[0]
    control_accuracy = np.mean(np.where(test[:, 1:2] @ control_weight >= 0, 1., -1.) == random_test)
    clean, corrupt = np.array([1., 1., 0.]), np.array([-1., -1., 0.])
    margin = lambda z: float(2 * z[0])
    rows = []
    for name, indices in [("none", []), ("copy", [1]), ("used", [0]), ("both", [0, 1])]:
        patched = corrupt.copy()
        patched[indices] = clean[indices]
        m = margin(patched)
        rows.append({"patch": name, "margin": m,
                     "recovery": (m - margin(corrupt)) / (margin(clean) - margin(corrupt))})
    assert accuracy == 1 and rows[1]["recovery"] == 0 and rows[2]["recovery"] == 1
    return {"train_size": len(train), "test_size": len(test),
            "unused_copy_probe_accuracy": float(accuracy),
            "random_label_control_accuracy": float(control_accuracy),
            "probe_weight": weight.tolist(), "clean_margin": margin(clean),
            "corrupt_margin": margin(corrupt), "patches": rows}


def redundancy():
    # Known OR mechanism: deleting either branch alone preserves this output.
    output = lambda a, b: int(bool(a) or bool(b))
    values = [output(1, 1), output(0, 1), output(1, 0), output(0, 0)]
    assert values == [1, 1, 1, 0]
    return {"clean_one_deleted_other_deleted_both_deleted": values}


def superposition():
    dictionary = np.array([[1., -.5, -.5], [0., np.sqrt(3)/2, -np.sqrt(3)/2]])
    codes = np.array(list(product([0., 1.], repeat=3)))
    activations = codes @ dictionary.T
    # Exact finite support enumeration, not learned dictionary recovery.
    unique = np.unique(np.round(activations, 12), axis=0)
    collision = float(np.linalg.norm(dictionary @ np.ones(3)))
    one_hot = dictionary.T @ dictionary
    assert len(unique) == 7 and collision < 1e-12
    assert np.allclose(np.diag(one_hot), 1)
    assert np.allclose(one_hot - np.eye(3), -.5 * (np.ones((3, 3)) - np.eye(3)))
    return {"dictionary": dictionary.tolist(), "binary_patterns": len(codes),
            "distinct_activations": len(unique), "all_on_vs_all_off_error": collision,
            "gram_matrix": one_hot.tolist()}


def dictionary_rescaling():
    dictionary = np.eye(2)
    code = np.array([2., 1.])
    scale = .1
    error = float(np.max(np.abs(dictionary @ code - (dictionary/scale) @ (code*scale))))
    assert error < 1e-12
    return {"scale": scale, "original_l1": float(abs(code).sum()),
            "rescaled_l1": float(abs(code*scale).sum()), "reconstruction_error": error}


def normalization():
    # RMS normalization with unit gain and no epsilon, on nonzero vectors only.
    norm = lambda x: x / np.sqrt(np.mean(x*x))
    a, b, readout = np.array([2., 0.]), np.array([0., 2.]), np.array([1., 0.])
    total = a + b
    actual = float(readout @ norm(total))
    separately = float(readout @ (norm(a) + norm(b)))
    shared_scale = float(np.sqrt(np.mean(total*total)))
    conditional = float(readout @ a/shared_scale + readout @ b/shared_scale)
    after_delete = float(readout @ norm(a))
    frozen_prediction = float(readout @ a/shared_scale)
    assert abs(actual - conditional) < 1e-12
    assert abs(actual - separately) > .4 and abs(after_delete - frozen_prediction) > .4
    return {"actual_margin": actual, "separately_normalized_sum": separately,
            "shared_denominator_sum": conditional,
            "after_delete_recomputed": after_delete, "after_delete_frozen": frozen_prediction}


def main():
    result = {"scope": "Known structural computations and exact finite dictionary, not a trained LM or SAE",
              "seed": 20261126, "python": platform.python_version(), "numpy": np.__version__,
              "probe": probe_and_patch(), "redundancy": redundancy(),
              "superposition": superposition(), "rescaling": dictionary_rescaling(),
              "normalization": normalization()}
    path = Path(__file__).with_name("interpretability_results.json")
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
