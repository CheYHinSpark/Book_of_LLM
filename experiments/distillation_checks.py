"""Finite distributions and exact small checks; no language-model training."""
from pathlib import Path
from math import comb
import json
import platform
import numpy as np


def softmax(z):
    z = np.asarray(z, dtype=float)
    e = np.exp(z - z.max())
    return e / e.sum()


def kl(q, p):
    return float(np.sum(q * np.log(q / p)))


def difference(fn, x):
    out = np.zeros_like(x)
    for j in range(len(x)):
        delta = np.zeros_like(x); delta[j] = 1e-5
        out[j] = (fn(x + delta) - fn(x - delta)) / 2e-5
    return out


def gradient_checks():
    teacher = np.array([0.7, 0.2, 0.1])
    z = np.array([0.2, -0.4, 0.7])
    analytic = softmax(z) - teacher
    numeric = difference(lambda v: -np.dot(teacher, np.log(softmax(v))), z)
    error = float(np.max(np.abs(analytic - numeric)))
    assert error < 1e-8
    temperature = 2.0
    q = softmax(np.log(teacher) / temperature)
    numeric_t = difference(
        lambda v: -temperature**2 * np.dot(q, np.log(softmax(v / temperature))), z)
    error_t = float(np.max(np.abs(numeric_t - temperature * (softmax(z / temperature) - q))))
    assert error_t < 1e-8
    # Fixed-state categorical KD, to check the optimizer follows its target.
    fitted = z.copy()
    for _ in range(1000):
        fitted -= 0.1 * (softmax(fitted) - teacher)
    assert np.max(np.abs(softmax(fitted) - teacher)) < 1e-5
    return {"gradient_error": error, "temperature_gradient_error": error_t,
            "fitted_distribution": softmax(fitted).tolist()}


def prefix_check():
    q = [np.array([.7, .3]), np.array([.9, .1]), np.array([.2, .8])]
    z = np.log(np.array([.6/.4, .4/.6, .8/.2]))
    def distributions(v):
        return [softmax([a, 0.0]) for a in v]
    p = distributions(z)
    weights = np.array([1., p[0][0], p[0][1]])
    def frozen(v):
        return sum(w * kl(t, s) for w, t, s in zip(weights, q, distributions(v)))
    def full(v):
        a = distributions(v)
        return kl(q[0], a[0]) + a[0][0]*kl(q[1], a[1]) + a[0][1]*kl(q[2], a[2])
    semi = weights * np.array([s[0]-t[0] for s,t in zip(p,q)])
    true = semi.copy()
    true[0] += p[0][0]*p[0][1]*(kl(q[1],p[1])-kl(q[2],p[2]))
    frozen_error = float(np.max(np.abs(difference(frozen,z)-semi)))
    full_error = float(np.max(np.abs(difference(full,z)-true)))
    assert frozen_error < 1e-8 and full_error < 1e-8
    assert abs(true[0]-semi[0]) > .01
    return {"semi_gradient": semi.tolist(), "full_gradient": true.tolist(),
            "frozen_gradient_error": frozen_error, "full_gradient_error": full_error}


def recursion():
    n = 20
    def step(probabilities):
        return np.array([[comb(n,k)*p**k*(1-p)**(n-k) for k in range(n+1)]
                         for p in probabilities])
    replacement = step(np.arange(n+1)/n)
    anchored = step((1+np.arange(n+1))/(2*n))
    # Both processes start at rare-event probability 1/20.
    initial = step([1/n])[0]
    r = initial.copy(); a = initial.copy()
    for _ in range(19):
        r = r @ replacement
        a = a @ anchored
    mean = float(r @ (np.arange(n+1)/n))
    assert abs(mean-.05) < 1e-12 and abs(r.sum()-1)<1e-12
    assert abs(a.sum()-1)<1e-12
    return {"samples_per_generation": n, "initial_rare_probability": .05,
            "first_generation_loss_probability": float(initial[0]),
            "generation20_loss_probability": float(r[0]),
            "generation20_mean": mean,
            "anchored_minimum_probability": .025,
            "anchored_generation20_mean": float(a @ ((1+np.arange(n+1))/(2*n)))}


def main():
    q = np.array([.499,.002,.499])
    candidates = [np.array([.25,.5,.25]), np.array([.99,.005,.005])]
    directions = [{"forward":kl(q,p),"reverse":kl(p,q)} for p in candidates]
    assert directions[0]["forward"] < directions[1]["forward"]
    assert directions[0]["reverse"] > directions[1]["reverse"]
    result = {"python": platform.python_version(), "numpy":np.__version__,
              "scope":"exact finite mechanisms; no language model",
              "gradient":gradient_checks(), "prefix":prefix_check(),
              "restricted_candidates":directions, "recursion":recursion(),
              "filter":{"prior_correct":.6,"true_accept":.9,"false_accept":.1,
                        "acceptance":.6*.9+.4*.1,
                        "precision":(.6*.9)/(.6*.9+.4*.1)}}
    Path(__file__).with_name("distillation_results.json").write_text(
        json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
