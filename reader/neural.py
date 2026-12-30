"""Runs the picture part of both readers on the Mac's Neural Engine, which leaves the graphics chip and most of the processor free.
Needs coremltools; without it everything runs as before. The Neural Engine wants pictures of one fixed size, so a page is read in
overlapping pieces: the overlap is wider than what one letter can see around it, so the pieces give the same answer as the whole."""
import hashlib, os, shutil, sys
import numpy as np
import torch
import torch.nn as nn

FOLDER = 'models/neural'
TALL = (144, 192, 256, 336, 384, 448)  # page heights; anything taller goes to the processor


def package(net, run, shape, name, inputs=None):
    """The compiled network for one picture size, made once and kept in models/neural."""
    import coremltools as ct
    h = hashlib.sha1(b''.join(v.numpy().tobytes() for v in net.state_dict().values())).hexdigest()[:10]
    p = f'{FOLDER}/{name}-{h}-{shape[0]}x{shape[1]}.mlmodelc'
    if not os.path.exists(p):
        from coremltools.converters.mil import Builder as mb
        f = (lambda y, on: run(mb, y, on)) if inputs else (lambda x: run(mb, x))
        prog = mb.program(input_specs=[mb.TensorSpec(shape=q) for q in inputs or [(1, 1, *shape)]], opset_version=ct.target.macOS14)(f)
        m = ct.convert(prog, convert_to='mlprogram', minimum_deployment_target=ct.target.macOS14, compute_precision=ct.precision.FLOAT16, compute_units=ct.ComputeUnit.CPU_AND_NE)
        os.makedirs(FOLDER, exist_ok=True); shutil.copytree(m.get_compiled_model_path(), f'{p}.{os.getpid()}'); os.rename(f'{p}.{os.getpid()}', p)
    return ct.models.CompiledMLModel(p, compute_units=ct.ComputeUnit.CPU_AND_NE)


def chain(mb, x, layers):
    n = lambda t: t.detach().numpy().astype(np.float32)
    for l in layers:
        if isinstance(l, nn.Conv2d):
            x = mb.conv(x=x, weight=n(l.weight), bias=n(l.bias) if l.bias is not None else np.zeros(l.out_channels, np.float32), strides=list(l.stride), pad_type='custom', pad=[l.padding[0]] * 2 + [l.padding[1]] * 2)
        elif isinstance(l, nn.BatchNorm2d): x = mb.batch_norm(x=x, mean=n(l.running_mean), variance=n(l.running_var), gamma=n(l.weight), beta=n(l.bias), epsilon=float(l.eps))
        elif isinstance(l, nn.ReLU): x = mb.relu(x=x)
        else: raise TypeError(l)
    return x


def body(mb, e, a):
    up = lambda x: mb.upsample_nearest_neighbor(x=x, scale_factor_height=2, scale_factor_width=2)
    b = chain(mb, a, e.b); c = chain(mb, b, e.c); d = chain(mb, c, e.d)
    y = chain(mb, mb.concat(values=[up(d), c], axis=1), e.uc)
    return chain(mb, mb.concat(values=[up(y), b], axis=1), e.ub)


def pieces(W, wide, side):
    """where each piece starts, and which part of it is kept; the last piece ends exactly at the right edge"""
    s = [0]
    while s[-1] + wide < W: s.append(min(s[-1] + wide - 2 * side, W - wide))
    cut = [0] + [(a + wide + b) // 2 // 32 * 32 for a, b in zip(s, s[1:])] + [W]
    return [(a, l, r) for a, l, r in zip(s, cut, cut[1:])]


def glue(model, x, wide, side, step, names):
    H, W = x.shape; out = {n: [] for n in names}
    for a, l, r in pieces(W, wide, side):
        p = np.zeros((1, 1, H, wide), np.float32); q = x[:, a:a + wide]; p[0, 0, :, :q.shape[1]] = q; o = model.predict({'x': p})
        for n in names: out[n].append(o[n][..., (l - a) // step:(r - a) // step])
    return [np.concatenate(out[n], -1) for n in names]


class Eyes:
    """stands in for model.Reader: page in, (letters, boxes) out"""
    def __init__(self, net): self.net, self.m = net, {}

    def parameters(self): return self.net.parameters()

    def __call__(self, x):
        g = x[0, 0].numpy(); H = next((h for h in TALL if h >= g.shape[0]), None)
        if H is None: return self.net(x)
        if H not in self.m:
            def run(mb, x):
                y = body(mb, self.net, chain(mb, x, self.net.a)); return mb.identity(x=chain(mb, y, [self.net.heat]), name='heat'), mb.identity(x=chain(mb, y, [self.net.box]), name='box')
            self.m[H] = package(self.net, run, (H, 2048), 'eyes')
        h, b = glue(self.m[H], np.pad(g, ((0, H - g.shape[0]), (0, 0))), 2048, 128, 4, ('heat', 'box')); t = g.shape[0] // 4
        return torch.from_numpy(h[:, :, :t].astype(np.float32)), torch.from_numpy(b[:, :, :t].astype(np.float32))


LONG = (512, 768, 1152)  # steps in a line; the empty end is masked, so it changes nothing


def lines_on_engine(net):
    """the whole line reader: first the picture part, piece by piece, then the part that sees the line as a whole"""
    e, fine, fold, m = net.eyes, net.fine, net.fold, {}; n = lambda t: t.detach().numpy().astype(np.float32); own = net.forward

    def picture(mb, x):
        a = chain(mb, mb.avg_pool(x=x, kernel_sizes=[2, 2], strides=[2, 2], pad_type='valid'), e.a); a = mb.add(x=a, y=chain(mb, x, fine))
        return mb.identity(x=chain(mb, body(mb, e, a), fold), name='y')

    def whole(mb, y, on):
        T, d = y.shape[1], net.own.shape[1]; lin = lambda x, w, b: mb.linear(x=x, weight=n(w), bias=n(b))
        norm = lambda x, l: mb.layer_norm(x=x, axes=[-1], gamma=n(l.weight), beta=n(l.bias), epsilon=float(l.eps))
        off = mb.mul(x=mb.sub(x=np.float32(1), y=mb.reshape(x=on, shape=[1, 1, 1, T])), y=np.float32(-1e4)); y = norm(lin(y, net.join[0].weight, net.join[0].bias), net.join[1])
        for c, l in zip(net.near, net.see):
            q = mb.transpose(x=mb.mul(x=y, y=on), perm=[0, 2, 1])
            q = mb.conv(x=q, weight=n(c.weight), bias=n(c.bias), groups=d, pad_type='custom', pad=[c.padding[0]] * 2); y = mb.add(x=y, y=mb.transpose(x=q, perm=[0, 2, 1]))
            z, a = norm(y, l.norm1), l.self_attn; k = a.num_heads; w, b = a.in_proj_weight.chunk(3), a.in_proj_bias.chunk(3)
            q, r, v = (mb.transpose(x=mb.reshape(x=lin(z, w[i], b[i]), shape=[1, T, k, d // k]), perm=[0, 2, 1, 3]) for i in range(3))
            t = mb.softmax(x=mb.add(x=mb.mul(x=mb.matmul(x=q, y=r, transpose_y=True), y=np.float32((d // k) ** -.5)), y=off), axis=-1)
            y = mb.add(x=y, y=lin(mb.reshape(x=mb.transpose(x=mb.matmul(x=t, y=v), perm=[0, 2, 1, 3]), shape=[1, T, d]), a.out_proj.weight, a.out_proj.bias))
            y = mb.add(x=y, y=lin(mb.gelu(x=lin(norm(y, l.norm2), l.linear1.weight, l.linear1.bias), mode='EXACT'), l.linear2.weight, l.linear2.bias))
        return mb.identity(x=lin(norm(y, net.last), torch.cat([net.none, net.made @ net.part + net.own]), net.bias), name='z')

    def forward(x):
        W = x.shape[3]; T = next((t for t in LONG if t >= W // 8), None)
        if T is None or x.shape[2] != 192: return own(x)
        if 'look' not in m: m['look'] = package(net, picture, (192, 3072), 'lines')
        if T not in m: m[T] = package(net, whole, (T, 96 * 6), 'whole', [(1, T, 96 * 6), (1, T, 1)])
        y = glue(m['look'], x[0, 0].numpy(), 3072, 256, 8, ('y',))[0]; y = y.transpose(0, 3, 1, 2).reshape(1, W // 8, -1)
        p, on = np.zeros((1, T, y.shape[2]), np.float32), np.zeros((1, T, 1), np.float32); p[:, :W // 8] = y; on[:, :W // 8] = 1
        return torch.from_numpy(m[T].predict({'y': p, 'on': on})['z'][:, :W // 8].astype(np.float32))
    net.forward = forward; return net


def ready():
    if sys.platform != 'darwin' or os.environ.get('NO_NEURAL'): return False
    try: import coremltools; return True
    except Exception: return False
