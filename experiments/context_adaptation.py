"""Exact ICL/TTT teaching mechanisms, not a trained language model."""
from pathlib import Path
from hashlib import sha256
import json
import platform
import numpy as np


def softmax(x):
    x=np.asarray(x,dtype=float); e=np.exp(x-x.max()); return e/e.sum()


def bayesian_rule():
    # A: y=x+2, B: y=2*x+1. Observations range over the candidate outputs.
    def posterior(examples):
        p=np.array([.5,.5])
        for x,y in examples:
            predictions=np.array([x+2,2*x+1])
            if y not in predictions:
                raise ValueError("Observation is outside this finite noise model")
            likelihood=(np.ones(2) if predictions[0]==predictions[1]
                        else np.where(predictions==y,.9,.1))
            p*=likelihood
            p/=p.sum()
        return p
    ambiguous=posterior([(1,3)])
    identified=posterior([(1,3),(2,5)])
    reversed_order=posterior([(2,5),(1,3)])
    wrong=posterior([(1,3),(2,4)])
    assert np.allclose(identified,[.1,.9])
    assert np.allclose(identified,reversed_order)
    return {"ambiguous":ambiguous.tolist(),"identified":identified.tolist(),
            "wrong_label":wrong.tolist(),"order_error":float(abs(identified-reversed_order).max())}


def linear_update():
    x=np.array([[1.,0.],[0.,2.]])
    y=np.array([2.,-2.]); query=np.array([1.,1.]); eta=.5; n=len(y)
    fixed=np.eye(2); before=sha256(fixed.tobytes()).hexdigest()
    w=eta*x.T@y/n
    gd=float(query@w)
    keys=x@fixed.T; projected_query=fixed@query
    read=float(eta/n*np.dot(keys@projected_query,y))
    ridge=np.linalg.solve(x.T@x+np.eye(2),x.T@y)
    assert abs(gd-read)<1e-12
    assert sha256(fixed.tobytes()).hexdigest()==before
    # Same fixed reading rule on new examples produces a different local fit.
    y2=np.array([-1.,4.])
    new_read=float(eta/n*np.dot(keys@projected_query,y2))
    return {"one_step_weights":w.tolist(),"query_one_step":gd,
            "linear_attention_query":read,"equivalence_error":abs(gd-read),
            "ridge_weights":ridge.tolist(),"ridge_query":float(query@ridge),
            "changed_examples_query":new_read,"fixed_projection_unchanged":True}


def entropy_counterexample():
    def sigmoid(z):return 1/(1+np.exp(-z))
    def entropy(z):
        p=sigmoid(z); return -p*np.log(p)-(1-p)*np.log(1-p)
    z=float(np.log(.2/.8)); z0=z
    analytic=.2*.8*np.log(.8/.2)
    numeric=(entropy(z+1e-5)-entropy(z-1e-5))/2e-5
    assert abs(analytic-numeric)<1e-9
    for _ in range(20):
        p=sigmoid(z)
        z-=.5*p*(1-p)*np.log((1-p)/p)
    assert entropy(z)<entropy(z0) and -np.log(sigmoid(z))>-np.log(.2)
    return {"before_probability_correct":.2,"after_probability_correct":float(sigmoid(z)),
            "before_entropy":float(entropy(z0)),"after_entropy":float(entropy(z)),
            "gradient_error":abs(analytic-numeric)}


def causal_fast_weight():
    phi=0.; trace=[]
    for x,observed_y in [(1.,2.),(2.,4.)]:
        prediction=phi*x
        phi-=.1*x*(prediction-observed_y)
        trace.append({"x":x,"observed_y":observed_y,"prediction_before":prediction,
                      "phi_after":phi})
    prediction=phi*3
    assert abs(phi-.92)<1e-12 and abs(prediction-2.76)<1e-12
    return {"observed_updates":trace,"query_x":3,"query_prediction":prediction,
            "reset_phi":0.,"query_target_not_used_in_updates":True}


def retention():
    loss_a=lambda w:.5*(w-1)**2
    loss_b=lambda w:.5*(w+1)**2
    w_a=1.; w_b=-1.; shared=0.
    return {"after_a":{"w":w_a,"a_loss":loss_a(w_a)},
            "after_b":{"w":w_b,"a_loss":loss_a(w_b),"b_loss":loss_b(w_b)},
            "equal_replay_optimum":{"w":shared,"a_loss":loss_a(shared),"b_loss":loss_b(shared)},
            "unit_penalty_optimum":(-1+1)/(1+1)}


def cache_change():
    old_keys=np.array([1.,-1.]); values=np.array([2.,0.])
    cached=float(softmax(old_keys)@values)
    recomputed=float(softmax(2*old_keys)@values)
    assert abs(cached-recomputed)>.1
    return {"stale_output":cached,"recomputed_output":recomputed,
            "difference":abs(cached-recomputed)}


if __name__=="__main__":
    result={"scope":"finite untrained mechanisms, no LLM or large-model adaptation",
            "python":platform.python_version(),"numpy":np.__version__,
            "bayes":bayesian_rule(),"linear":linear_update(),
            "entropy":entropy_counterexample(),"causal":causal_fast_weight(),
            "retention":retention(),"cache":cache_change()}
    Path(__file__).with_name("context_adaptation_results.json").write_text(
        json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
