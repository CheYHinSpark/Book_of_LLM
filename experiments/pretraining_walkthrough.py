"""Packed Chinese character LM: loss, accumulation, cosine AdamW, and resume."""
import copy
import json
import math
import platform
from pathlib import Path

import numpy as np

from mini_decoder import MiniDecoder, softmax


PAD, BOS, EOS = 0, 1, 2
SEED, LENGTH, STEPS, WARMUP = 20261030, 8, 400, 10
MICRO_BATCH, ACCUMULATE = 2, 2
TRAIN = ["我爱猫", "我爱狗", "你爱猫", "你爱狗", "小猫喝水", "小狗喝水",
         "小猫睡觉", "小狗睡觉", "我看小猫", "你看小狗", "小猫看我", "小狗看你"]
VALIDATION = ["我看小狗", "你看小猫", "小猫看你", "小狗看我"]


def pack(documents, vocabulary):
    ids = {token: i for i, token in enumerate(vocabulary)}
    stream = []
    for document in documents:
        stream.extend([BOS, *(ids[ch] for ch in document), EOS])
    rows, labels, masks = [], [], []
    for start in range(0, len(stream) - 1, LENGTH):
        window = stream[start:start + LENGTH + 1]
        valid = len(window) - 1
        padded = window + [PAD] * (LENGTH + 1 - len(window))
        rows.append(padded[:-1])
        labels.append(padded[1:])
        masks.append([1.] * valid + [0.] * (LENGTH - valid))
    return np.array(rows), np.array(labels), np.array(masks), stream


def clone_model(params, vocabulary_size):
    model = MiniDecoder(vocab=vocabulary_size, seed=SEED)
    model.p = {key: value.copy() for key, value in params.items()}
    return model


# BEGIN BOOK ACCUMULATION
def accumulated_gradient(model, inputs, targets, mask, micro_batch):
    total = mask.sum()
    gradients = {name: np.zeros_like(value) for name, value in model.p.items()}
    mean_loss = 0.
    for start in range(0, len(inputs), micro_batch):
        sl = slice(start, start + micro_batch)
        weight = mask[sl].sum() / total
        loss, local = model.loss(inputs[sl], targets[sl], mask[sl], backward=True)
        mean_loss += weight * loss
        for name in gradients:
            gradients[name] += weight * local[name]
    return mean_loss, gradients
# END BOOK ACCUMULATION


def learning_rate(step):
    if step <= WARMUP:
        return .01 * step / WARMUP
    progress = (step - WARMUP) / (STEPS - WARMUP)
    return .001 + .5 * (.01 - .001) * (1 + math.cos(math.pi * progress))


class Batches:
    def __init__(self, count):
        self.rng = np.random.default_rng(SEED + 1)
        self.order = self.rng.permutation(count)
        self.cursor = 0

    def next(self, count):
        selected = []
        while len(selected) < count:
            if self.cursor == len(self.order):
                self.order = self.rng.permutation(len(self.order))
                self.cursor = 0
            selected.append(self.order[self.cursor])
            self.cursor += 1
        return np.array(selected)


def update(model, first, second, gradient, step):
    norm = math.sqrt(sum(float(np.sum(g * g)) for g in gradient.values()))
    factor = min(1., 1. / (norm + 1e-12))
    rate = learning_rate(step)
    for name, parameter in model.p.items():
        g = gradient[name] * factor
        first[name] = .9 * first[name] + .1 * g
        second[name] = .99 * second[name] + .01 * g * g
        direction = (first[name] / (1 - .9**step)) / (
            np.sqrt(second[name] / (1 - .99**step)) + 1e-8)
        decay = .01 * parameter if parameter.ndim == 2 else 0.
        parameter -= rate * (direction + decay)
    return rate, norm


def save_checkpoint(path, model, first, second, batches, step, tokens):
    arrays = {f"p_{k}": v for k, v in model.p.items()}
    arrays.update({f"m_{k}": v for k, v in first.items()})
    arrays.update({f"v_{k}": v for k, v in second.items()})
    arrays.update(order=batches.order, cursor=np.array(batches.cursor),
                  step=np.array(step), tokens=np.array(tokens),
                  rng=np.array(json.dumps(batches.rng.bit_generator.state)))
    np.savez(path, **arrays)


def restore_checkpoint(path, vocabulary_size):
    model = MiniDecoder(vocab=vocabulary_size, seed=SEED)
    with np.load(path, allow_pickle=False) as saved:
        model.p = {k: saved[f"p_{k}"].copy() for k in model.p}
        first = {k: saved[f"m_{k}"].copy() for k in model.p}
        second = {k: saved[f"v_{k}"].copy() for k in model.p}
        batches = Batches(len(saved["order"]))
        batches.order, batches.cursor = saved["order"].copy(), int(saved["cursor"])
        batches.rng.bit_generator.state = json.loads(str(saved["rng"]))
        step, tokens = int(saved["step"]), int(saved["tokens"])
    return model, first, second, batches, step, tokens


def run():
    vocabulary = ["<PAD>", "<BOS>", "<EOS>", *sorted(set("".join(TRAIN)))]
    assert set("".join(VALIDATION)) <= set(vocabulary)
    train_x, train_y, train_mask, stream = pack(TRAIN, vocabulary)
    val_x, val_y, val_mask, _ = pack(VALIDATION, vocabulary)
    model = MiniDecoder(vocab=len(vocabulary), seed=SEED)
    initial = {k: v.copy() for k, v in model.p.items()}
    decode = lambda ids: [vocabulary[int(i)] for i in ids]

    # Unequal valid-token counts deliberately expose incorrect averaging.
    selected = np.array([0, 1, len(train_x) - 1, 2])
    x, y, mask = train_x[selected], train_y[selected], train_mask[selected]
    loss_before, full = model.loss(x, y, mask, backward=True)
    accumulated_loss, accumulated = accumulated_gradient(model, x, y, mask, MICRO_BATCH)
    accumulation_error = max(float(np.max(np.abs(full[k] - accumulated[k]))) for k in full)
    assert accumulation_error < 1e-12
    assert abs(loss_before - accumulated_loss) < 1e-12
    local = [model.loss(x[s:s + 2], y[s:s + 2], mask[s:s + 2], backward=True)[1]
             for s in (0, 2)]
    wrong_error = max(float(np.max(np.abs(full[k] - .5 * (local[0][k] + local[1][k]))))
                      for k in full)
    assert wrong_error > 1e-6

    # All parameter groups have an active numerical derivative on this batch.
    rng = np.random.default_rng(SEED + 2)
    gradient_error = 0.
    for name, parameter in model.p.items():
        for _ in range(3):
            index = tuple(int(rng.integers(n)) for n in parameter.shape)
            old = parameter[index]
            parameter[index] = old + 1e-5
            plus = model.loss(x, y, mask)
            parameter[index] = old - 1e-5
            minus = model.loss(x, y, mask)
            parameter[index] = old
            gradient_error = max(gradient_error, abs((plus - minus) / 2e-5 - full[name][index]))
    assert gradient_error < 1e-7
    sgd = clone_model(initial, len(vocabulary))
    for name in sgd.p:
        sgd.p[name] -= .01 * full[name]
    loss_after_sgd = sgd.loss(x, y, mask)
    assert loss_after_sgd < loss_before

    logits = model.forward(x)[0]
    probabilities = softmax(logits)
    target_probability = np.take_along_axis(probabilities, y[..., None], axis=-1)[..., 0]
    per_token = -np.log(target_probability)
    changed = y.copy()
    changed[mask == 0] = BOS
    padding_error = abs(model.loss(x, changed, mask) - loss_before)
    assert padding_error == 0.

    first = {k: np.zeros_like(v) for k, v in model.p.items()}
    second = {k: np.zeros_like(v) for k, v in model.p.items()}
    batches = Batches(len(train_x))
    seen_tokens = 0
    trace = [{"step": 0, "train_loss": model.loss(train_x, train_y, train_mask),
              "validation_loss": model.loss(val_x, val_y, val_mask),
              "learning_rate": 0., "seen_tokens": 0, "gradient_norm": None}]
    root = Path(__file__).resolve().parent
    checkpoint = root / "pretraining_checkpoint.npz"
    checkpoint_state, uninterrupted = None, None
    for step in range(1, STEPS + 1):
        chosen = batches.next(MICRO_BATCH * ACCUMULATE)
        _, grad = accumulated_gradient(model, train_x[chosen], train_y[chosen],
                                       train_mask[chosen], MICRO_BATCH)
        rate, norm = update(model, first, second, grad, step)
        seen_tokens += int(train_mask[chosen].sum())
        if step in (1, 10, 50, 100, 200, 400):
            trace.append({"step": step, "train_loss": model.loss(train_x, train_y, train_mask),
                          "validation_loss": model.loss(val_x, val_y, val_mask),
                          "learning_rate": rate, "seen_tokens": seen_tokens,
                          "gradient_norm": norm})
        if step == 100:
            save_checkpoint(checkpoint, model, first, second, batches, step, seen_tokens)
            checkpoint_state = copy.deepcopy((model.p, first, second, batches.order,
                                               batches.cursor, batches.rng.bit_generator.state))
        if step == 112:
            uninterrupted = {k: v.copy() for k, v in model.p.items()}
    assert trace[-1]["train_loss"] < trace[0]["train_loss"]

    restored, m, v, iterator, saved_step, tokens = restore_checkpoint(checkpoint, len(vocabulary))
    assert saved_step == 100 and checkpoint_state is not None
    for step in range(saved_step + 1, 113):
        chosen = iterator.next(MICRO_BATCH * ACCUMULATE)
        _, grad = accumulated_gradient(restored, train_x[chosen], train_y[chosen],
                                       train_mask[chosen], MICRO_BATCH)
        update(restored, m, v, grad, step)
        tokens += int(train_mask[chosen].sum())
    resume_error = max(float(np.max(np.abs(restored.p[k] - uninterrupted[k]))) for k in model.p)
    assert resume_error == 0.

    target_after_head_step = float(softmax(np.log([.6, .3, .1]) - .1 * 5 * np.array([.6, -.7, .1]))[1])
    result = {
        "seed": SEED, "python_version": platform.python_version(), "numpy_version": np.__version__,
        "dtype": "float64", "vocabulary": vocabulary, "train_documents": TRAIN,
        "validation_documents": VALIDATION, "sequence_length": LENGTH,
        "stream_tokens": len(stream), "training_windows": len(train_x),
        "valid_training_targets": int(train_mask.sum()), "train_input_ids": train_x.tolist(),
        "train_target_ids": train_y.tolist(), "train_loss_mask": train_mask.tolist(),
        "first_window_input": decode(train_x[0]), "first_window_target": decode(train_y[0]),
        "last_window_input": decode(train_x[-1]), "last_window_target": decode(train_y[-1]),
        "last_window_mask": train_mask[-1].tolist(),
        "width": 16, "heads": 2, "hidden": 32, "layers": 1,
        "parameters": sum(p.size for p in model.p.values()),
        "first_batch": {"row_indices": selected.tolist(), "valid_tokens": int(mask.sum()),
                        "micro_valid_tokens": [int(mask[:2].sum()), int(mask[2:].sum())],
                        "first_row_target_probabilities": target_probability[0].tolist(),
                        "first_row_token_losses": per_token[0].tolist(),
                        "loss_before": loss_before, "sgd_rate": .01,
                        "loss_after_sgd": float(loss_after_sgd)},
        "gradient_checks": 33, "gradient_max_error": gradient_error,
        "accumulation_max_error": accumulation_error, "unweighted_accumulation_error": wrong_error,
        "padding_mask_loss_error": padding_error, "resume_parameter_max_error": resume_error,
        "head_example_target_probability_after": target_after_head_step,
        "optimizer": {"name": "AdamW", "beta1": .9, "beta2": .99, "epsilon": 1e-8,
                      "weight_decay": .01, "clip_norm": 1., "micro_batch": MICRO_BATCH,
                      "accumulate_steps": ACCUMULATE, "steps": STEPS, "warmup_steps": WARMUP,
                      "peak_rate": .01, "minimum_rate": .001},
        "trace": trace,
    }
    (root / "pretraining_results.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "parameters", "vocabulary", "stream_tokens", "training_windows", "valid_training_targets",
        "first_window_input", "first_window_target", "last_window_mask", "first_batch",
        "gradient_max_error", "accumulation_max_error", "unweighted_accumulation_error",
        "resume_parameter_max_error", "head_example_target_probability_after", "trace")}, ensure_ascii=False))


if __name__ == "__main__":
    run()
