"""CPU mechanism checks for F08/F10; these do not measure GPU performance."""
import itertools
import json
import math
import platform
from pathlib import Path

import numpy as np

from mini_decoder import MiniDecoder, softmax


def tiled_matmul(x, weight, tile=3):
    output = np.zeros((len(x), weight.shape[1]))
    for row in range(0, len(x), tile):
        for column in range(0, weight.shape[1], tile):
            for inner in range(0, x.shape[1], tile):
                output[row:row + tile, column:column + tile] += (
                    x[row:row + tile, inner:inner + tile]
                    @ weight[inner:inner + tile, column:column + tile])
    return output


def causal_online_attention(query, key, value, block, offset=0):
    """Merge key blocks, skipping rows with no visible key in a block."""
    maximum = np.full(len(query), -np.inf)
    total = np.zeros(len(query))
    numerator = np.zeros((len(query), value.shape[1]))
    query_positions = offset + np.arange(len(query))
    for begin in range(0, len(key), block):
        end = min(begin + block, len(key))
        active = np.flatnonzero(query_positions >= begin)
        if len(active) == 0:
            continue
        scores = query[active] @ key[begin:end].T / math.sqrt(query.shape[1])
        visible = np.arange(begin, end)[None, :] <= query_positions[active, None]
        scores = np.where(visible, scores, -np.inf)
        new_max = np.maximum(maximum[active], scores.max(axis=1))
        correction = np.exp(maximum[active] - new_max)
        exponential = np.exp(scores - new_max[:, None])
        total[active] = correction * total[active] + exponential.sum(axis=1)
        numerator[active] = (correction[:, None] * numerator[active]
                             + exponential @ value[begin:end])
        maximum[active] = new_max
    assert np.all(total > 0)
    return numerator / total[:, None]


def target(prefix):
    if not prefix:
        return np.array([0.5, 0.3, 0.2])
    first = 0.2 + 0.05 * prefix[-1]
    second = 0.5 - 0.03 * prefix[-1]
    return np.array([first, second, 1 - first - second])


def proposal(prefix):
    if not prefix:
        return np.array([0.2, 0.5, 0.3])
    first = 0.6 - 0.1 * prefix[-1]
    second = 0.1 + 0.05 * prefix[-1]
    return np.array([first, second, 1 - first - second])


def speculative_two_token_distribution():
    """Enumerate draft draws, acceptance, residual draws, and continuation."""
    distribution = np.zeros((3, 3))

    def finish(prefix, mass):
        if len(prefix) == 2:
            distribution[tuple(prefix)] += mass
        else:
            for token, probability in enumerate(target(prefix)):
                finish(prefix + [token], mass * probability)

    def verify(draft, index, accepted, mass):
        if index == 2:
            # The bonus third token has total probability one. Marginalize it.
            finish(accepted, mass)
            return
        p, q = target(accepted), proposal(accepted)
        token = draft[index]
        accept = min(1.0, p[token] / q[token])
        verify(draft, index + 1, accepted + [token], mass * accept)
        rejected = mass * (1 - accept)
        if rejected:
            residual = np.maximum(p - q, 0)
            residual /= residual.sum()
            for correction, probability in enumerate(residual):
                finish(accepted + [correction], rejected * probability)

    for draft in itertools.product(range(3), repeat=2):
        mass = proposal([])[draft[0]] * proposal([draft[0]])[draft[1]]
        verify(draft, 0, [], mass)
    return distribution


def run():
    rng = np.random.default_rng(20261102)
    x, w = rng.normal(size=(7, 5)), rng.normal(size=(5, 8))
    matmul_error = float(np.max(np.abs(tiled_matmul(x, w) - x @ w)))
    assert matmul_error < 1e-12

    # Column-split first projection; row-split second projection.
    second = rng.normal(size=(8, 5))
    complete = np.tanh(x @ w) @ second
    partitioned = (np.tanh(x @ w[:, :4]) @ second[:4]
                   + np.tanh(x @ w[:, 4:]) @ second[4:])
    tensor_parallel_error = float(np.max(np.abs(complete - partitioned)))
    assert tensor_parallel_error < 1e-12

    key, value = rng.normal(size=(9, 8)), rng.normal(size=(9, 5))
    attention_errors = []
    # Full prefill, a chunk after a cached prefix, and one decode position.
    for rows, offset in [(9, 0), (4, 5), (1, 8)]:
        query = rng.normal(size=(rows, 8))
        scores = query @ key.T / math.sqrt(8)
        visible = np.arange(9)[None, :] <= offset + np.arange(rows)[:, None]
        exact = softmax(np.where(visible, scores, -np.inf)) @ value
        for block in [1, 2, 4, 16]:
            online = causal_online_attention(query, key, value, block, offset)
            attention_errors.append(float(np.max(np.abs(exact - online))))
    assert max(attention_errors) < 1e-12
    # An entirely invisible tile must not create inf - inf or poison a row.
    with np.errstate(invalid="raise", divide="raise"):
        causal_online_attention(key.copy(), key, value, block=2, offset=0)

    two_token = speculative_two_token_distribution()
    ordinary = np.stack([target([])[i] * target([i]) for i in range(3)])
    speculative_error = float(np.max(np.abs(two_token - ordinary)))
    assert speculative_error < 1e-12
    assert abs(two_token.sum() - 1) < 1e-12

    # Force a rejection after the first draft token, then check the next logits.
    model = MiniDecoder(seed=20261102)
    prompt, draft, correction = [0, 1], [2, 3, 4], 5
    _, _, prefix_cache = model.forward(np.array([prompt]))
    _, _, tentative_cache = model.forward(np.array([draft]), prefix_cache)
    keep = len(prompt) + 1
    committed = tuple(tensor[:, :, :keep].copy() for tensor in tentative_cache)
    next_logits, _, _ = model.forward(np.array([[correction]]), committed)
    expected = model.forward(np.array([prompt + draft[:1] + [correction]]))[0]
    rollback_error = float(np.max(np.abs(next_logits[:, -1] - expected[:, -1])))
    assert rollback_error < 1e-12
    stale = model.forward(np.array([[correction]]), tentative_cache)[0]
    stale_error = float(np.max(np.abs(stale[:, -1] - expected[:, -1])))
    assert stale_error > 1e-5

    # Illustrate updates disappearing on every write to a low-precision copy.
    low, master = np.float16(1), np.float32(1)
    for _ in range(10):
        low = np.float16(float(low) - 0.0001)
        master = np.float32(master - np.float32(0.0001))
    assert low == np.float16(1)
    assert np.float16(master) != low

    result = {
        "seed": 20261102,
        "python_version": platform.python_version(),
        "numpy_version": np.__version__,
        "dtype": "float64 except explicit floating-point update illustration",
        "tiled_matmul_max_error": matmul_error,
        "tensor_parallel_max_error": tensor_parallel_error,
        "causal_online_cases": len(attention_errors),
        "causal_online_max_error": max(attention_errors),
        "speculative_two_token_max_error": speculative_error,
        "speculative_two_token_distribution": two_token.tolist(),
        "cache_rollback_max_error": rollback_error,
        "stale_cache_control_max_error": stale_error,
        "fp16_after_ten_updates": float(low),
        "fp32_master_after_ten_updates": float(master),
        "fp16_from_master": float(np.float16(master)),
        "scope": "CPU algebra and cache-state checks; no GPU throughput claim",
    }
    output = Path(__file__).with_name("systems_serving_results.json")
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    run()
