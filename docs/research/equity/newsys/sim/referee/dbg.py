import sys, numpy as np
import ref_r_c as m
# monkeypatch build to capture weights in the ten largest
world, NG = sys.argv[1], int(sys.argv[2])
m.NG = NG
cfg = m.WORLDS[world]
rng = np.random.default_rng(3)
acc = []
orig_build = m.build
state = {}
def build(held, S, vol):
    new, w = orig_build(held, S, vol)
    state.setdefault('w', []).append(w.copy())
    state.setdefault('S', []).append(S[[0, 1, 2, 2 + m.B]].copy())
    return new, w
m.build = build
orig_thirds = m.thirds
def thirds(lsz):
    state['lsz'] = lsz.copy()
    return orig_thirds(lsz)
m.thirds = thirds
for p in range(3):
    state.clear()
    out = m.one_path(rng, cfg)
    lsz = state['lsz']; top = np.argsort(-lsz)[:10]
    W = np.array(state['w'])            # T x K x n
    Bk = m.B
    tw = W[:, :, top].sum(2).mean(0)
    held = (W > 0)
    print("path %d: weight in the ten largest: book %.3f, figures %.3f, re-dealt %.3f, fixed %.3f | names held among the ten: book %.1f, re-dealt %.1f, fixed %.1f | mean score of held: book %.2f re-dealt %.2f" % (
        p, tw[0], tw[1], tw[2:2+Bk].mean(), tw[2+Bk:].mean(),
        held[:, 0][:, top].sum(1).mean(), held[:, 2:2+Bk][:, :, top].sum(2).mean(), held[:, 2+Bk:][:, :, top].sum(2).mean(), 0, 0))
    print("   max weight: book %.3f re-dealt %.3f ; number at the 5%% cap: book %.1f, re-dealt %.1f, fixed %.1f" % (
        W[:, 0].max(1).mean(), W[:, 2:2+Bk].max(2).mean(),
        (W[:, 0] > 0.0499).sum(1).mean(), (W[:, 2:2+Bk] > 0.0499).sum(2).mean(), (W[:, 2+Bk:] > 0.0499).sum(2).mean()))
