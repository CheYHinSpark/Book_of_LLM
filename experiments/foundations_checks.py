"""Small numerical experiments for F03--F11; no GPU performance claims."""
import itertools
import json
import math
from pathlib import Path
import numpy as np
from mini_decoder import MiniDecoder, rotate, softmax


def online_attention(q, k, v, block=3):
    maximum = np.full((len(q), 1), -np.inf)
    total = np.zeros((len(q), 1))
    numerator = np.zeros((len(q), v.shape[-1]))
    for start in range(0, len(k), block):
        scores = q @ k[start:start + block].T / math.sqrt(q.shape[-1])
        new_max = np.maximum(maximum, scores.max(axis=-1, keepdims=True))
        correction = np.exp(maximum - new_max)
        exp = np.exp(scores - new_max)
        numerator = correction * numerator + exp @ v[start:start + block]
        total = correction * total + exp.sum(axis=-1, keepdims=True)
        maximum = new_max
    return numerator / total


def run():
    rng = np.random.default_rng(20261023)
    q, k = rng.normal(size=(1, 1, 1, 8)), rng.normal(size=(1, 1, 1, 8))
    lhs = float(np.sum(rotate(q, 3) * rotate(k, 11)))
    rhs = float(np.sum(q * rotate(k, 8)))
    rope_error = abs(lhs - rhs)
    assert rope_error < 1e-12

    x = rng.normal(size=(6, 4))
    logits = np.array([[4, 1, 0], [4, 2, 0], [3, 1, 2],
                       [2, 1, 0], [2, 0, 1], [0, 3, 1]], dtype=float)
    probability = softmax(logits)
    route = probability.argmax(axis=-1)
    experts = rng.normal(size=(3, 4, 4))
    serial = np.stack([probability[t, e] * (x[t] @ experts[e])
                       for t, e in enumerate(route)])
    dispatch = np.zeros_like(serial)
    for e in range(3):
        selected = np.flatnonzero(route == e)
        dispatch[selected] = (x[selected] @ experts[e]) * probability[selected, e, None]
    moe_error = float(np.max(np.abs(serial - dispatch)))
    assert moe_error < 1e-12
    before = np.bincount(route, minlength=3)
    biased = (logits + [-3, 0, 0.5]).argmax(axis=-1)
    after = np.bincount(biased, minlength=3)

    pairs = list(itertools.product([4, 16, 64, 256], [16, 64, 256, 1024]))
    design = np.array([[1, n ** -0.5, d ** -0.5] for n, d in pairs])
    observed = design @ np.array([1.2, 2.0, 8.0])
    coefficients = np.linalg.lstsq(design, observed, rcond=None)[0]
    np.testing.assert_allclose(coefficients, [1.2, 2, 8], atol=1e-12)

    sq, sk, sv = rng.normal(size=(7, 8)), rng.normal(size=(11, 8)), rng.normal(size=(11, 5))
    exact = softmax(sq @ sk.T / math.sqrt(8)) @ sv
    streaming_error = float(np.max(np.abs(exact - online_attention(sq, sk, sv))))
    assert streaming_error < 1e-12

    beta, plus, minus, eps = 0.2, 0.4, -0.2, 1e-5
    loss = lambda p, m: float(np.logaddexp(0, -beta * (p - m)))
    numerical = (loss(plus + eps, minus) - loss(plus - eps, minus)) / (2 * eps)
    analytical = -beta / (1 + np.exp(beta * (plus - minus)))
    dpo_error = abs(numerical - analytical)
    assert dpo_error < 1e-9
    theta = 0.0
    for _ in range(100):
        theta += 0.2 * 0.5 / (1 + math.exp(0.5 * theta))
    preferred_probability = 1 / (1 + math.exp(-theta))
    assert preferred_probability > 0.9

    root = Path(__file__).resolve().parent
    model = MiniDecoder()
    with np.load(root / "mini_decoder.npz") as saved:
        model.p = {key: saved[key].copy() for key in saved.files}
    ids = np.array([[0, 1, 2, 3, 4, 5, 0, 1]])
    targets = (ids + 1) % 6
    mask = np.array([[0, 0, 0, 0, 1, 1, 1, 1]], dtype=float)
    original_loss = model.loss(ids, targets, mask)
    changed = targets.copy()
    changed[:, :4] = (changed[:, :4] + 2) % 6
    masked_error = abs(original_loss - model.loss(ids, changed, mask))
    assert masked_error == 0

    p, proposal = np.array([0.5, 0.3, 0.2]), np.array([0.2, 0.5, 0.3])
    accepted_mass = np.minimum(p, proposal)
    residual = np.maximum(p - proposal, 0)
    rejection_probability = 1 - accepted_mass.sum()
    recovered = accepted_mass + rejection_probability * residual / residual.sum()
    speculative_error = float(np.max(np.abs(recovered - p)))
    assert speculative_error < 1e-12

    weights = rng.normal(size=(16, 16))
    scale = np.max(np.abs(weights)) / 127
    decoded = np.clip(np.rint(weights / scale), -127, 127).astype(np.int8) * scale
    quantization_error = float(np.max(np.abs(decoded - weights)))
    assert quantization_error <= scale / 2 + 1e-12

    n, correct, samples = 10, 2, 2
    estimated = 1 - math.comb(n - correct, samples) / math.comb(n, samples)
    enumerated = np.mean([bool(set(pair) & {0, 1})
                          for pair in itertools.combinations(range(n), samples)])
    assert abs(estimated - enumerated) < 1e-12
    z, rate, count = 1.96, 0.5, 100
    center = (rate + z*z/(2*count)) / (1 + z*z/count)
    radius = z*math.sqrt(rate*(1-rate)/count + z*z/(4*count*count)) / (1 + z*z/count)

    result = {"seed": 20261023, "numpy_version": np.__version__,
              "rope_max_error": rope_error, "moe_dispatch_max_error": moe_error,
              "moe_load_before": before.tolist(), "moe_load_after": after.tolist(),
              "synthetic_scaling_coefficients": coefficients.tolist(),
              "synthetic_optimal_N": 25, "synthetic_optimal_D": 400,
              "streaming_max_error": streaming_error, "dpo_gradient_error": dpo_error,
              "dpo_preferred_probability": preferred_probability,
              "sft_masked_label_error": masked_error,
              "speculative_distribution_error": speculative_error,
              "quantization_max_error": quantization_error, "quantization_scale": scale,
              "pass_at_2": estimated, "pass_at_2_enumerated": float(enumerated),
              "wilson_interval": [center - radius, center + radius],
              "checks_passed": 10}
    (root / "foundations_results.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    run()
