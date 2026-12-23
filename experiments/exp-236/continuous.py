"""Two-body fitting with normalized leaf vectors and variable weights."""
import numpy as np


class Model:
    def __init__(self,target,n,shape,weight_scale=1.):
        self.target = target
        self.n = n
        self.shape = tuple(shape)
        r,b,c = self.shape
        self.n_u = r*b*n
        self.i,self.j = np.tril_indices(n)
        self.scale = np.where(self.i==self.j,1.,np.sqrt(2.))
        assert target.shape==(len(self.i),len(self.i))
        np.testing.assert_allclose(target,target.T,atol=1e-12)
        self.target_norm = float((target*target).sum())
        self.weight_scale = weight_scale

    def pack(self,u,w):
        return np.concatenate([u.ravel(),w.ravel()/self.weight_scale])

    def unpack(self,y):
        r,b,c = self.shape
        raw = y[:self.n_u].reshape(r,b,self.n)
        norms = np.linalg.norm(raw,axis=-1,keepdims=True)
        assert norms.min()>1e-15
        return raw/norms,y[self.n_u:].reshape(r,b,c)*self.weight_scale,norms

    def evaluate(self,y):
        u,w,norms = self.unpack(y)
        leaves = u[...,self.i]*u[...,self.j]*self.scale
        x = w.transpose(0,2,1)@leaves
        flat = x.reshape(-1,len(self.i))
        gram = flat@flat.T
        cross = flat@self.target
        error2 = self.target_norm+(gram*gram).sum()-2*(cross*flat).sum()
        gx = (gram@flat-cross).reshape(x.shape)
        gw = leaves@gx.transpose(0,2,1)
        gl = w@gx
        matrix = np.zeros((*u.shape,self.n))
        matrix[...,self.i,self.j] = gl*self.scale
        gu = (matrix@u[...,None]+matrix.swapaxes(-1,-2)@u[...,None])[...,0]
        gu = (gu-u*(gu*u).sum(-1,keepdims=True))/norms
        gradient = np.concatenate([gu.ravel(),gw.ravel()*self.weight_scale])
        return float(error2/4),gradient

    def direct_error(self,y):
        u,w,_ = self.unpack(y)
        leaves = u[...,self.i]*u[...,self.j]*self.scale
        x = (w.transpose(0,2,1)@leaves).reshape(-1,len(self.i))
        return float(np.linalg.norm(x.T@x-self.target))
