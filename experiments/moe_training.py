"""Joint router/expert training on synthetic regression; CPU/float64 only."""
import json
import platform
from pathlib import Path

import numpy as np


SEED = 20261029
STEPS = 1000
CHECKPOINTS = (0, 10, 50, 100, 300, 600, 1000)


def softmax(logits):
    exp = np.exp(logits - logits.max(axis=-1, keepdims=True))
    return exp / exp.sum(axis=-1, keepdims=True)


def initialize(rng):
    return {
        "router_w": rng.normal(0, .05, (2, 3)),
        "router_b": np.array([.3, 0., -.3]),
        "w1": rng.normal(0, .4, (3, 2, 8)),
        "b1": np.zeros((3, 8)),
        "w2": rng.normal(0, .4, (3, 8)),
        "b2": np.zeros(3),
    }


def objective(params, x, target, coefficient):
    probability = softmax(x @ params["router_w"] + params["router_b"])
    route = probability.argmax(axis=-1)
    count = np.bincount(route, minlength=3)
    frequency = count / len(x)
    prediction = np.zeros(len(x))
    saved = []
    for e in range(3):
        rows = np.flatnonzero(route == e)
        hidden = np.tanh(x[rows] @ params["w1"][e] + params["b1"][e])
        output = hidden @ params["w2"][e] + params["b2"][e]
        prediction[rows] = probability[rows, e] * output
        saved.append((rows, hidden, output))
    error = prediction - target
    task = .5 * np.mean(error**2)
    auxiliary = coefficient * 3 * (frequency @ probability.mean(axis=0))
    grads = {name: np.zeros_like(value) for name, value in params.items()}
    dp = np.broadcast_to(coefficient * 3 / len(x) * frequency, probability.shape).copy()
    for e, (rows, hidden, output) in enumerate(saved):
        dy = error[rows] / len(x)
        dp[rows, e] += dy * output
        df = dy * probability[rows, e]
        grads["w2"][e] = hidden.T @ df
        grads["b2"][e] = df.sum()
        dh = df[:, None] * params["w2"][e] * (1 - hidden**2)
        grads["w1"][e] = x[rows].T @ dh
        grads["b1"][e] = dh.sum(axis=0)
    # Differentiate the softmax gate; hard assignments/frequencies stay fixed
    # within this local derivative, as in the chapter's auxiliary objective.
    du = probability * (dp - (dp * probability).sum(axis=-1, keepdims=True))
    grads["router_w"] = x.T @ du
    grads["router_b"] = du.sum(axis=0)
    return float(task + auxiliary), grads, {
        "task_loss": float(task), "auxiliary_loss": float(auxiliary),
        "load": count.tolist(),
    }


def check_gradients(initial, x, y):
    params = {name: value.copy() for name, value in initial.items()}
    _, analytical, _ = objective(params, x, y, .05)
    maximum = 0.
    epsilon = 1e-5
    # All 108 coordinates, including inactive experts and every router logit.
    for name, value in params.items():
        for index in np.ndindex(value.shape):
            original = value[index]
            value[index] = original + epsilon
            plus = objective(params, x, y, .05)[0]
            value[index] = original - epsilon
            minus = objective(params, x, y, .05)[0]
            value[index] = original
            numerical = (plus - minus) / (2 * epsilon)
            maximum = max(maximum, abs(numerical - analytical[name][index]))
    assert maximum < 1e-7, maximum
    return maximum


def train(initial, x, y, validation_x, validation_y, coefficient):
    params = {name: value.copy() for name, value in initial.items()}
    first = {name: np.zeros_like(value) for name, value in params.items()}
    second = {name: np.zeros_like(value) for name, value in params.items()}
    history = []
    for step in range(STEPS + 1):
        _, gradient, metrics = objective(params, x, y, coefficient)
        if step in CHECKPOINTS:
            validation = objective(params, validation_x, validation_y, 0.)[2]
            history.append({"step": step, **metrics,
                            "validation_task_loss": validation["task_loss"]})
        if step == STEPS:
            break
        for name in params:
            first[name] = .9 * first[name] + .1 * gradient[name]
            second[name] = .999 * second[name] + .001 * gradient[name]**2
            mhat = first[name] / (1 - .9**(step + 1))
            vhat = second[name] / (1 - .999**(step + 1))
            params[name] -= .01 * mhat / (np.sqrt(vhat) + 1e-8)
    assert all(np.isfinite(value).all() for value in params.values())
    assert history[-1]["task_loss"] < history[0]["task_loss"]
    return {"coefficient": coefficient, "history": history}


def run():
    rng = np.random.default_rng(SEED)
    x = rng.uniform(-1, 1, (512, 2))
    validation_x = rng.uniform(-1, 1, (256, 2))
    target = lambda points: np.sin(3 * points[:, 0]) + points[:, 1]**2
    y, validation_y = target(x), target(validation_x)
    initial = initialize(rng)
    error = check_gradients(initial, x, y)
    runs = [train(initial, x, y, validation_x, validation_y, coefficient)
            for coefficient in (0., .05)]
    result = {
        "seed": SEED, "python_version": platform.python_version(),
        "numpy_version": np.__version__, "dtype": "float64",
        "train_samples": len(x), "validation_samples": len(validation_x),
        "input_distribution": "Uniform([-1,1]^2)",
        "target": "sin(3*x[0]) + x[1]**2",
        "expert_count": 3, "experts_per_input": 1, "hidden_width": 8,
        "parameters": sum(value.size for value in initial.values()),
        "router_initial_bias": initial["router_b"].tolist(),
        "optimizer": {"name": "Adam", "learning_rate": .01,
                      "beta1": .9, "beta2": .999, "epsilon": 1e-8,
                      "steps": STEPS, "batch_size": len(x)},
        "gradient_max_error": error, "runs": runs,
    }
    destination = Path(__file__).with_name("moe_training_results.json")
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    run()
