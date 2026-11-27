"""CPU mechanisms for looped Transformers and masked diffusion; no scaling claims.

Run: python experiments/frontier_mechanisms.py
The Transformer is deliberately small: one attention head, residuals and tanh FFN.
Exact enumeration uses an oracle conditional, not a trained language model.
"""
import itertools
import json
import math
import platform
from pathlib import Path
import numpy as np


def softmax(x):
    e = np.exp(x - np.max(x, axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


class LoopedTransformer:
    def __init__(self, seed=20261110, width=8, vocab=5):
        rng = np.random.default_rng(seed)
        self.p = {k: rng.normal(0, 0.22, (width, width))
                  for k in ('q', 'k', 'v', 'o', 'a', 'b')}
        self.emb = rng.normal(0, 0.4, (vocab, width))
        self.head = rng.normal(0, 0.3, (width, vocab))
        self.scale = 0.3

    def block(self, x, p, past=None):
        q, k, v = (x @ p[k] for k in ('q', 'k', 'v'))
        offset = 0 if past is None else past[0].shape[1]
        if past is not None:
            k, v = (np.concatenate((old, new), axis=1)
                    for old, new in zip(past, (k, v)))
        mask = np.arange(k.shape[1])[None, :] <= offset + np.arange(x.shape[1])[:, None]
        att = softmax(np.where(mask, q @ k.transpose(0, 2, 1) / math.sqrt(x.shape[-1]), -np.inf))
        mix = att @ v
        u = x + self.scale * mix @ p['o']
        z = np.tanh(u @ p['a'])
        y = u + self.scale * z @ p['b']
        return y, (x, q, k, v, att, mix, u, z), (k, v)

    def forward(self, ids, rounds=3, params=None, caches=None):
        x, tapes, new_caches = self.emb[ids], [], []
        for r in range(rounds):
            p = self.p if params is None else params[r]
            x, tape, cache = self.block(x, p, None if caches is None else caches[r])
            tapes.append(tape)
            new_caches.append(cache)
        return x @ self.head, tapes, new_caches

    def loss_gradient(self, ids, targets, rounds=3, params=None):
        logits, tapes, _ = self.forward(ids, rounds, params)
        prob = softmax(logits)
        rows = np.indices(targets.shape)
        loss = -np.log(prob[(*rows, targets)]).mean()
        prob[(*rows, targets)] -= 1
        dy = (prob / targets.size) @ self.head.T
        grads = []
        for r in reversed(range(rounds)):
            p = self.p if params is None else params[r]
            x, q, k, v, att, mix, u, z = tapes[r]
            def wg(left, right):
                return left.reshape(-1, left.shape[-1]).T @ right.reshape(-1, right.shape[-1])
            g = {}
            g['b'] = self.scale * wg(z, dy)
            dz = (self.scale * dy @ p['b'].T) * (1 - z*z)
            g['a'] = wg(u, dz)
            du = dy + dz @ p['a'].T
            g['o'] = self.scale * wg(mix, du)
            dm = self.scale * du @ p['o'].T
            dv = att.transpose(0, 2, 1) @ dm
            da = dm @ v.transpose(0, 2, 1)
            ds = att * (da - (da * att).sum(axis=-1, keepdims=True))
            dq = ds @ k / math.sqrt(x.shape[-1])
            dk = ds.transpose(0, 2, 1) @ q / math.sqrt(x.shape[-1])
            for key, d in zip(('q', 'k', 'v'), (dq, dk, dv)):
                g[key] = wg(x, d)
            dy = du + dq @ p['q'].T + dk @ p['k'].T + dv @ p['v'].T
            grads.append(g)
        grads.reverse()
        shared = {k: sum(g[k] for g in grads) for k in self.p}
        return float(loss), shared, grads


def loop_checks():
    model = LoopedTransformer()
    ids = np.array([[0, 1, 3, 2], [4, 2, 1, 0]])
    targets = np.array([[1, 3, 2, 4], [2, 1, 0, 3]])
    loss, grad, per_round = model.loss_gradient(ids, targets)
    untied = [{k: p.copy() for k, p in model.p.items()} for _ in range(3)]
    untied_loss, _, untied_grads = model.loss_gradient(ids, targets, params=untied)
    shared_error = max(float(np.max(np.abs(grad[k] - sum(g[k] for g in untied_grads)))) for k in grad)
    errors = []
    rng = np.random.default_rng(7)
    for k, p in model.p.items():
        for index in rng.choice(p.size, 6, replace=False):
            old = p.flat[index]
            p.flat[index] = old + 1e-5
            upper = model.loss_gradient(ids, targets)[0]
            p.flat[index] = old - 1e-5
            lower = model.loss_gradient(ids, targets)[0]
            p.flat[index] = old
            errors.append(abs((upper - lower) / 2e-5 - grad[k].flat[index]))
    full = model.forward(ids)[0]
    caches, out = None, []
    for t in range(ids.shape[1]):
        logits, _, caches = model.forward(ids[:, t:t+1], caches=caches)
        out.append(logits)
    exact_error = float(np.max(np.abs(full - np.concatenate(out, axis=1))))
    # Wrong control: all virtual depths read the first depth's old prefix.
    caches, out = None, []
    for t in range(ids.shape[1]):
        wrong = None if caches is None else [caches[0]] * 3
        logits, _, caches = model.forward(ids[:, t:t+1], caches=wrong)
        out.append(logits)
    wrong_error = float(np.max(np.abs(full - np.concatenate(out, axis=1))))
    last_only_error = max(float(np.max(np.abs(grad[k] - per_round[-1][k]))) for k in grad)
    assert abs(loss - untied_loss) < 1e-12 and shared_error < 1e-12
    assert max(errors) < 1e-7 and exact_error < 1e-12
    assert wrong_error > 1e-5 and last_only_error > 1e-5
    return dict(rounds=3, width=8, vocab=5, core_parameters=sum(p.size for p in model.p.values()),
                fixed_embedding_head_parameters=model.emb.size + model.head.size,
                gradient_coordinates=len(errors), gradient_max_error=max(errors),
                shared_vs_unrolled_gradient_error=shared_error,
                missing_early_round_gradients_error=last_only_error,
                per_round_cache_error=exact_error, wrong_shared_cache_error=wrong_error)


DATA = {(0, 0): 0.5, (1, 1): 0.5}
MASK = -1


def conditional(state, pos):
    mass = np.zeros(2)
    for clean, p in DATA.items():
        if all(v == MASK or clean[i] == v for i, v in enumerate(state)):
            mass[clean[pos]] += p
    assert mass.sum() > 0
    return mass / mass.sum()


def reverse_enumeration(steps):
    distribution = {(MASK, MASK): 1.0}
    for k in range(steps, 0, -1):
        # Linear mask schedule: t=k/K, s=(k-1)/K; reveal probability 1-s/t=1/k.
        next_distribution = {}
        for state, mass in distribution.items():
            choices = []
            for i, value in enumerate(state):
                if value != MASK:
                    choices.append([(value, 1.0)])
                else:
                    p = conditional(state, i)
                    choices.append([(MASK, 1-1/k), (0, p[0]/k), (1, p[1]/k)])
            for branch in itertools.product(*choices):
                target = tuple(v for v, _ in branch)
                weight = mass * math.prod(p for _, p in branch)
                if weight:
                    next_distribution[target] = next_distribution.get(target, 0.0) + weight
        distribution = next_distribution
    assert abs(sum(distribution.values()) - 1) < 1e-12
    tv = 0.5 * sum(abs(distribution.get(x, 0) - DATA.get(x, 0))
                   for x in set(distribution) | set(DATA))
    return dict(steps=steps, tv=tv, invalid_mass=sum(p for x, p in distribution.items() if x not in DATA),
                probabilities={''.join(map(str, x)): p for x, p in sorted(distribution.items())})


def objective_check():
    # Integrate over t exactly with Gauss-Legendre. After summing mask events,
    # the singular 1/t cancels and the integrand here is a polynomial.
    nodes, weights = np.polynomial.legendre.leggauss(8)
    weighted = unweighted = 0.0
    for node, weight in zip(nodes, weights):
        t = (node + 1) / 2
        for clean, p in DATA.items():
            for flags in itertools.product((False, True), repeat=2):
                state = tuple(MASK if m else v for v, m in zip(clean, flags))
                mask_prob = math.prod(t if m else 1-t for m in flags)
                ce = sum(-math.log(conditional(state, i)[clean[i]]) for i, m in enumerate(flags) if m)
                unweighted += weight/2 * p * mask_prob * ce
                weighted += weight/2 * p * mask_prob * ce/t
    # Only the doubly masked event contributes: 2*t^2*ln(2).
    assert abs(weighted - math.log(2)) < 1e-12
    assert abs(unweighted - 2*math.log(2)/3) < 1e-12
    return dict(weighted_integrated_loss=weighted, unweighted_integrated_loss=unweighted,
                data_entropy=math.log(2), per_sequence=True)


def run():
    samplers = [reverse_enumeration(k) for k in (1, 2, 4, 8, 16, 32)]
    for row in samplers:
        assert abs(row['tv'] - 1/(2*row['steps'])) < 1e-12
    sequential = {(a, b): 0.5 * conditional((a, MASK), 1)[b] for a, b in itertools.product((0, 1), repeat=2)}
    sequential_tv = 0.5 * sum(abs(sequential[x] - DATA.get(x, 0)) for x in sequential)
    assert sequential_tv < 1e-12
    # Identical logits under changed bidirectional context are not generally cached exactly.
    rng = np.random.default_rng(17)
    h = rng.normal(size=(3, 4))
    w = [rng.normal(size=(4, 4)) for _ in range(3)]
    def contextual_k(x):
        q, k, v = [x @ a for a in w]
        y = x + softmax(q @ k.T / 2) @ v
        return y @ w[1]
    changed = h.copy()
    changed[2] += 0.7
    invalidation = float(np.max(np.abs(contextual_k(h)[0] - contextual_k(changed)[0])))
    assert invalidation > 1e-5
    result = dict(date='2026-11-10', python=platform.python_version(), numpy=np.__version__,
                  dtype='float64', device='CPU', seed=20261110, loop=loop_checks(),
                  diffusion=dict(data={'00': 0.5, '11': 0.5}, objective=objective_check(),
                                 oracle_reverse=samplers, sequential_tv=sequential_tv,
                                 unchanged_token_deeper_key_change=invalidation),
                  scope='Mechanism checks only. No trained LLM, GPU timing, or scaling evidence.')
    target = Path(__file__).with_name('frontier_results.json')
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    run()
