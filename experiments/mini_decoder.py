"""One trainable decoder block in NumPy: RMSNorm, RoPE, SwiGLU, tied head.

This is an inspectable CPU reference, not a performant training framework.
Run: python experiments/mini_decoder.py
"""
import json
import math
from pathlib import Path
import numpy as np


def softmax(x):
    exp = np.exp(x - x.max(axis=-1, keepdims=True))
    return exp / exp.sum(axis=-1, keepdims=True)


def rms(x, gain):
    inverse = 1 / np.sqrt(np.mean(x * x, axis=-1, keepdims=True) + 1e-6)
    normal = x * inverse
    return normal * gain, (normal, inverse, gain)


def rms_backward(dy, tape):
    normal, inverse, gain = tape
    dn = dy * gain
    dx = inverse * (dn - normal * np.mean(dn * normal, axis=-1, keepdims=True))
    return dx, np.sum(dy * normal, axis=(0, 1))


def rotate(x, offset=0, inverse=False):
    width = x.shape[-1]
    angle = np.arange(offset, offset + x.shape[-2])[:, None] * (
        10000.0 ** (-np.arange(0, width, 2) / width))
    if inverse:
        angle = -angle
    c, s = np.cos(angle), np.sin(angle)
    out = np.empty_like(x)
    out[..., 0::2] = x[..., 0::2] * c - x[..., 1::2] * s
    out[..., 1::2] = x[..., 0::2] * s + x[..., 1::2] * c
    return out


class MiniDecoder:
    def __init__(self, vocab=6, width=16, heads=2, hidden=32, seed=20261023):
        assert width % heads == 0 and (width // heads) % 2 == 0
        self.width, self.heads = width, heads
        rng = np.random.default_rng(seed)
        shapes = {"emb": (vocab, width), **{key: (width, width)
                  for key in ["wq", "wk", "wv", "wo"]},
                  "w1": (width, hidden), "w3": (width, hidden),
                  "w2": (hidden, width)}
        self.p = {key: rng.normal(0, 0.1, size=shape)
                  for key, shape in shapes.items()}
        self.p.update({key: np.ones(width) for key in ["g1", "g2", "gf"]})

    def split(self, x):
        b, t, d = x.shape
        return x.reshape(b, t, self.heads, d // self.heads).transpose(0, 2, 1, 3)

    def join(self, x):
        return x.transpose(0, 2, 1, 3).reshape(x.shape[0], x.shape[2], self.width)

    # BEGIN BOOK FORWARD
    def forward(self, ids, past=None):
        p = self.p
        x = p["emb"][ids]
        n, norm1 = rms(x, p["g1"])
        offset = 0 if past is None else past[0].shape[-2]
        q = rotate(self.split(n @ p["wq"]), offset)
        k = rotate(self.split(n @ p["wk"]), offset)
        v = self.split(n @ p["wv"])
        if past is not None:
            k = np.concatenate([past[0], k], axis=-2)
            v = np.concatenate([past[1], v], axis=-2)
        forbidden = np.arange(k.shape[-2])[None, :] > (
            offset + np.arange(ids.shape[1])[:, None])
        scores = q @ k.swapaxes(-1, -2) / math.sqrt(q.shape[-1])
        a = softmax(np.where(forbidden, -np.inf, scores))
        mixed = self.join(a @ v)
        u = x + mixed @ p["wo"]
        z, norm2 = rms(u, p["g2"])
        gate, branch = z @ p["w1"], z @ p["w3"]
        sigmoid = 1 / (1 + np.exp(-gate))
        product = gate * sigmoid * branch
        y = u + product @ p["w2"]
        final, normf = rms(y, p["gf"])
        logits = final @ p["emb"].T
        tape = (ids, n, norm1, q, k, v, a, mixed, z, norm2,
                gate, branch, sigmoid, product, final, normf)
        return logits, tape, (k, v)
    # END BOOK FORWARD

    def backward(self, dl, tape):
        (ids, n, norm1, q, k, v, a, mixed, z, norm2,
         gate, branch, sigmoid, product, final, normf) = tape
        assert q.shape[-2] == k.shape[-2], "Backward is for uncached training."
        p = self.p
        grad = {key: np.zeros_like(value) for key, value in p.items()}

        def weight_grad(left, right):
            return left.reshape(-1, left.shape[-1]).T @ right.reshape(-1, right.shape[-1])

        grad["emb"] = weight_grad(dl, final)
        dy, grad["gf"] = rms_backward(dl @ p["emb"], normf)
        grad["w2"] = weight_grad(product, dy)
        dp = dy @ p["w2"].T
        dg = dp * branch * sigmoid * (1 + gate * (1 - sigmoid))
        db = dp * gate * sigmoid
        grad["w1"], grad["w3"] = weight_grad(z, dg), weight_grad(z, db)
        du, grad["g2"] = rms_backward(dg @ p["w1"].T + db @ p["w3"].T, norm2)
        du += dy
        grad["wo"] = weight_grad(mixed, du)
        dm = self.split(du @ p["wo"].T)
        da = dm @ v.swapaxes(-1, -2)
        dv = a.swapaxes(-1, -2) @ dm
        ds = a * (da - np.sum(da * a, axis=-1, keepdims=True))
        dq = rotate(ds @ k / math.sqrt(q.shape[-1]), inverse=True)
        dk = rotate(ds.swapaxes(-1, -2) @ q / math.sqrt(q.shape[-1]), inverse=True)
        dq, dk, dv = self.join(dq), self.join(dk), self.join(dv)
        for key, derivative in [("wq", dq), ("wk", dk), ("wv", dv)]:
            grad[key] = weight_grad(n, derivative)
        dn = dq @ p["wq"].T + dk @ p["wk"].T + dv @ p["wv"].T
        dx, grad["g1"] = rms_backward(dn, norm1)
        np.add.at(grad["emb"], ids, dx + du)
        return grad

    def loss(self, ids, targets, mask=None, backward=False):
        logits, tape, _ = self.forward(ids)
        shift = logits - logits.max(axis=-1, keepdims=True)
        logp = shift - np.log(np.exp(shift).sum(axis=-1, keepdims=True))
        selected = np.take_along_axis(logp, targets[..., None], axis=-1)[..., 0]
        if mask is None:
            mask = np.ones_like(targets, dtype=float)
        assert mask.sum() > 0
        value = -np.sum(selected * mask) / mask.sum()
        if not backward:
            return float(value)
        dl = np.exp(logp)
        np.put_along_axis(dl, targets[..., None],
                          np.take_along_axis(dl, targets[..., None], axis=-1) - 1, axis=-1)
        dl *= mask[..., None] / mask.sum()
        return float(value), self.backward(dl, tape)


def run():
    model = MiniDecoder()
    data = np.array([[(j + phase) % 6 for j in range(9)] for phase in range(6)])
    ids, targets = data[:, :-1], data[:, 1:]
    value, analytic = model.loss(ids, targets, backward=True)
    rng = np.random.default_rng(7)
    errors = []
    for key, parameter in model.p.items():
        for _ in range(3):
            index = tuple(int(rng.integers(n)) for n in parameter.shape)
            old = parameter[index]
            parameter[index] = old + 1e-5
            upper = model.loss(ids, targets)
            parameter[index] = old - 1e-5
            lower = model.loss(ids, targets)
            parameter[index] = old
            errors.append(abs((upper - lower) / 2e-5 - analytic[key][index]))
    assert max(errors) < 1e-7
    first = model.loss(ids, targets)
    m = {key: np.zeros_like(p) for key, p in model.p.items()}
    v = {key: np.zeros_like(p) for key, p in model.p.items()}
    trace = []
    for step in range(1, 201):
        loss, grad = model.loss(ids, targets, backward=True)
        norm = math.sqrt(sum(float(np.sum(g * g)) for g in grad.values()))
        scale = min(1.0, 1.0 / (norm + 1e-12))
        rate = 0.01 * min(step / 10, 1.0)
        for key, parameter in model.p.items():
            g = grad[key] * scale
            m[key] = 0.9 * m[key] + 0.1 * g
            v[key] = 0.99 * v[key] + 0.01 * g * g
            update = (m[key] / (1 - 0.9 ** step)) / (
                np.sqrt(v[key] / (1 - 0.99 ** step)) + 1e-8)
            parameter -= rate * (update + (0.01 * parameter if parameter.ndim == 2 else 0))
        if step in [1, 10, 25, 50, 100, 200]:
            trace.append({"step": step, "loss_before_update": loss,
                          "gradient_norm": norm, "learning_rate": rate})
    last = model.loss(ids, targets)
    assert last < first * 0.2
    full = model.forward(ids[:1])[0]
    chunks, past = [], None
    for begin, end in [(0, 3), (3, 4), (4, 8)]:
        logits, _, past = model.forward(ids[:1, begin:end], past)
        chunks.append(logits)
    cache_error = float(np.max(np.abs(np.concatenate(chunks, axis=1) - full)))
    assert cache_error < 1e-10
    generated = [0]
    for _ in range(11):
        logits = model.forward(np.array([generated]))[0]
        generated.append(int(np.argmax(logits[0, -1])))
    result = {"seed": 20261023, "numpy_version": np.__version__,
              "width": 16, "heads": 2, "hidden": 32, "layers": 1, "vocab": 6,
              "parameters": sum(p.size for p in model.p.values()),
              "gradient_checks": len(errors), "gradient_max_error": max(errors),
              "initial_loss": first, "final_loss": last, "trace": trace,
              "cache_max_error": cache_error,
              "generated": "".join("abcdef"[i] for i in generated),
              "training_sequences": data.tolist(),
              "evaluation": "training sequences only; no generalization claim"}
    root = Path(__file__).resolve().parent
    (root / "decoder_results.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    np.savez(root / "mini_decoder.npz", **model.p)
    print(json.dumps({key: result[key] for key in ["parameters", "gradient_checks",
          "gradient_max_error", "initial_loss", "final_loss", "cache_max_error", "generated"]}))


if __name__ == "__main__":
    run()
