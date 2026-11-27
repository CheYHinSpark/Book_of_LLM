"""CPU numerical checks for chapter F02; no model training or speed claims.

Run from the repository root: python experiments/f02_attention.py
The generated JSON is read directly by the Typst chapter.
"""

import json
import math
from pathlib import Path

import numpy as np


# BEGIN BOOK ATTENTION
def attention(q, k, v, causal=False):
    """Arrays: (..., Tq, dk), (..., Tk, dk), (..., Tk, dv)."""
    scores = q @ k.swapaxes(-1, -2) / math.sqrt(q.shape[-1])
    if causal:
        if q.shape[-2] != k.shape[-2]:
            raise ValueError("This mask assumes equal-length self-attention.")
        forbidden = np.triu(np.ones(scores.shape[-2:], dtype=bool), k=1)
        scores = np.where(forbidden, -np.inf, scores)
    scores = scores - scores.max(axis=-1, keepdims=True)
    weights = np.exp(scores)
    weights = weights / weights.sum(axis=-1, keepdims=True)
    return weights @ v, weights
# END BOOK ATTENTION


def attention_loop(q, k, v, causal):
    """Independent scalar implementation for a single head."""
    out = []
    for i, query in enumerate(q):
        indices = range(i + 1) if causal else range(len(k))
        logits = [math.fsum(float(a * b) for a, b in zip(query, k[j]))
                  / math.sqrt(len(query)) for j in indices]
        shifted = [math.exp(x - max(logits)) for x in logits]
        weights = [x / math.fsum(shifted) for x in shifted]
        out.append([math.fsum(w * float(v[j, c])
                              for w, j in zip(weights, indices))
                    for c in range(v.shape[-1])])
    return np.array(out)


def run_checks():
    seed = 20261023
    rng = np.random.default_rng(seed)
    q, k, v = [rng.normal(size=(6, 8)) for _ in range(3)]
    full, weights = attention(q, k, v, causal=True)
    reference = attention_loop(q, k, v, causal=True)
    loop_error = float(np.max(np.abs(full - reference)))
    assert loop_error < 1e-12
    np.testing.assert_allclose(weights.sum(axis=-1), 1.0, atol=1e-14)
    assert np.count_nonzero(np.triu(weights, k=1)) == 0

    prefix_error = max(float(np.max(np.abs(
        attention(q[:t], k[:t], v[:t], causal=True)[0][-1] - full[t - 1]
    ))) for t in range(1, len(q) + 1))
    assert prefix_error < 1e-12

    k_changed, v_changed = k.copy(), v.copy()
    k_changed[3:] += rng.normal(size=k_changed[3:].shape) * 10
    v_changed[3:] += rng.normal(size=v_changed[3:].shape) * 10
    changed = attention(q, k_changed, v_changed, causal=True)[0]
    future_error = float(np.max(np.abs(changed[:3] - full[:3])))
    assert future_error < 1e-12
    open_before = attention(q, k, v)[0]
    open_after = attention(q, k_changed, v_changed)[0]
    unmasked_change = float(np.max(np.abs(open_before[:3] - open_after[:3])))
    assert unmasked_change > 1e-3

    permutation = rng.permutation(len(q))
    permuted = attention(q[permutation], k[permutation], v[permutation])[0]
    permutation_error = float(np.max(np.abs(permuted - open_before[permutation])))
    assert permutation_error < 1e-12

    # A genuinely batched, multi-head shape uses the same implementation.
    qb, kb = [rng.normal(size=(2, 3, 5, 4)) for _ in range(2)]
    vb = rng.normal(size=(2, 3, 5, 7))
    batched = attention(qb, kb, vb, causal=True)[0]
    scalar_batch = np.stack([
        np.stack([attention_loop(qb[b, h], kb[b, h], vb[b, h], True)
                  for h in range(3)]) for b in range(2)
    ])
    batch_error = float(np.max(np.abs(batched - scalar_batch)))
    assert batched.shape == (2, 3, 5, 7)
    assert batch_error < 1e-12

    numeric_q = np.array([[math.sqrt(2), 0.0]])
    numeric_k = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
    numeric_v = np.array([[2.0, 0.0], [0.0, 2.0], [2.0, 2.0]])
    numeric_out, numeric_weights = attention(numeric_q, numeric_k, numeric_v)

    variances = []
    for width in [16, 64, 256]:
        q_sample = rng.normal(size=(10000, width))
        k_sample = rng.normal(size=(10000, width))
        dots = np.sum(q_sample * k_sample, axis=-1)
        variances.append({
            "width": width,
            "unscaled_variance": float(np.var(dots)),
            "scaled_variance": float(np.var(dots / math.sqrt(width))),
        })

    return {
        "seed": seed,
        "dtype": "float64",
        "numpy_version": np.__version__,
        "checks": [
            {"name": "矩阵实现与标量实现", "error": loop_error},
            {"name": "整段计算与逐前缀计算", "error": prefix_error},
            {"name": "改变未来后的前缀输出", "error": future_error},
            {"name": "无掩码注意力的置换等变性", "error": permutation_error},
            {"name": "批量多头形状与标量实现", "error": batch_error},
        ],
        "unmasked_future_change": unmasked_change,
        "numeric_weights": numeric_weights[0].tolist(),
        "numeric_output": numeric_out[0].tolist(),
        "variance_samples": 10000,
        "variances": variances,
    }


if __name__ == "__main__":
    results = run_checks()
    target = Path(__file__).with_name("f02_results.json")
    target.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    print(f"All numerical checks passed; results saved to {target.name}.")
    for row in results["checks"]:
        print(f"  max_abs_error = {row['error']:.3e}")
