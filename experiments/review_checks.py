"""Independent local Jacobian checks for the review case, not paper training."""
from pathlib import Path
import json
import platform
import numpy as np


def finite_jacobian(f, x):
    eps=1e-6;eye=np.eye(len(x))
    return np.column_stack([(f(x+eps*e)-f(x-eps*e))/(2*eps) for e in eye])


def main():
    a=np.array([[1.,0.,0.],[.8,.2,0.],[.8,.1,.1]])
    value_gradients=a.T@np.ones((3,1))
    x=np.array([1.,2.]);d=len(x)
    rms=lambda h:h/np.sqrt(np.mean(h*h))
    def jac(h):
        r=np.sqrt(np.mean(h*h))
        return np.eye(d)/r-np.outer(h,h)/(d*r**3)
    rms_error=float(np.max(abs(jac(x)-finite_jacobian(rms,x))))
    scale_error=float(np.max(abs(jac(10*x)-jac(x)/10)))
    c=1.
    def vscale(v):
        r=v@v;return r/(r+c)*v
    def vjac(v):
        r=v@v;return r/(r+c)*np.eye(d)+2*c/(r+c)**2*np.outer(v,v)
    v=np.array([.1,.2]);r=float(v@v)
    v_error=float(np.max(abs(vjac(v)-finite_jacobian(vscale,v))))
    # BO forward is identity. Its custom backward is the specified V-scale
    # Jacobian, rather than the ordinary derivative of the primal identity.
    bo_forward=v.copy();upstream=np.array([1.,-1.])
    bo_custom=vjac(v).T@upstream
    assert rms_error<1e-8 and scale_error<1e-12 and v_error<1e-8
    assert np.allclose(value_gradients[:,0],[2.6,.3,.1])
    assert np.array_equal(bo_forward,v)
    result={'python':platform.python_version(),'numpy':np.__version__,'dtype':'float64',
            'scope':'Finite known operations; no LM training or replication of V-scale experiments',
            'value_path_gradients':value_gradients[:,0].tolist(),
            'rms_jacobian_error':rms_error,'rms_inverse_scale_error':scale_error,
            'vscale_jacobian_error':v_error,'vscale_r':r,
            'vscale_tangential_eigenvalue':r/(r+c),
            'vscale_radial_eigenvalue':(r*r+3*c*r)/(r+c)**2,
            'backward_only_primal_error':float(np.max(abs(bo_forward-v))),
            'backward_only_custom_gradient':bo_custom.tolist()}
    Path(__file__).with_name('review_results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('Passed value aggregation, RMSNorm Jacobian, inverse scale and V-scale local checks.')


if __name__=='__main__':main()
