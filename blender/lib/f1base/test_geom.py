"""Library checks without Blender: uv run --with numpy --with pillow python blender/lib/f1base/test_geom.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from f1base import geom as G, spec as S, bodywork as B, running as R, cockpit as C


def tube_at(xs, r=100., n=33):
    a = np.linspace(0, np.pi, n); return np.stack([np.column_stack([np.full(n, float(x)), r*np.cos(a), r*np.sin(a)]) for x in xs])


def flipped(P, N, skip=None):
    """Share of the area whose faces point against the vertex normals."""
    a, b, c, d = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]; F = np.cross(c-a, d-b); area = np.linalg.norm(F, axis=-1)
    if skip is not None: area = area*~skip
    m = N[:-1, :-1] + N[1:, :-1] + N[1:, 1:] + N[:-1, 1:]; s = (F*m).sum(-1); s = s*np.sign((s*(area > 0)).sum() or 1); return float(area[s < 0].sum()/max(area.sum(), 1e-9))


def test_uneven_ends():
    for xs in ([1708, 1730, 1752, 1774, 1775], [1000, 1001, 1023, 1045], [0, 0, 22, 44], [0, 22, 44, 44], [0, 1, 2, 24, 46], [0, 22, 44, 66]):
        P = tube_at(xs); N = G.grid_normals(P); radial = P*[0, 1, 1]/100; s = (N*radial).sum(-1); assert abs(s).min() > .99 and (np.sign(s) == np.sign(s[0, 0])).all(), xs


def test_chassis_end():
    for x_end in (1775, 1880, 1753, 1796.5):
        c = {**S.DEFAULT['chassis'], 'x_end': x_end}; X = B.chassis_stations(c); assert X[-1] == x_end and X[-1]-X[-2] >= 8, (x_end, X[-3:])


def test_all_parts():
    for wb in (3400, 3250):
        sp = S.rebase(S.merge(S.DEFAULT, {'wheelbase': wb})); ps = []
        for f in (B.chassis, B.body, B.airbox, B.fin, B.floor, B.boards, B.tail, R.suspension, R.front_wing, R.rear_wing, R.halo, R.mirrors, R.details, C.cockpit, C.steering_wheel, C.driver): ps += f(sp)
        for a in ('front', 'rear'): ps += R.wheel(sp, a) + R.corner(sp, a)
        bad = [(p.name, round(q, 3)) for p in ps if (q := flipped(p.P, p.normals(), p.skip)) > .03]; assert not bad, (wb, bad)
        rear = [p for p in ps if p.name in ('body', 'airbox', 'fin')]; assert max(p.P[..., 0].max() for p in rear) < wb + 5, 'bodywork passes the rear axle'
        t = sp['floor']; assert abs((wb - t['x_cut']) - 335) < 45 and t['x_end'] == wb + 300


def test_lines():
    D = S.DEFAULT['body']['tracks']; m = lambda tr, **k: S.merge(S.DEFAULT, {'body': {'tracks': tr, **k}}); fails = lambda q: (lambda e: e)(_exit(lambda: S.check_lines(q)))
    new = {k: v for k, v in D.items() if k != 'ridge'}; new = {**new, 'crown': D['ridge'], 'ridge': D['ridge']}; q = m(new); assert list(q['body']['tracks']) == list(new) and not fails(q) and not fails(S.DEFAULT)
    assert 'last line' in fails(m({**D, 'flank': D['pod_side']})) and 'whole' in fails(m({'pod_side': D['pod_side']})) and 'does not have' in fails(m({k: v for k, v in D.items() if k != 'valley'}))
    q = m({k: {'value': v, 'tag': 'scaled'} for k, v in D.items()}, on_chassis={'haunch': .75, 'shoulder': .93}); assert q['body']['tracks'] == D and list(q['body']['on_chassis']) == ['haunch', 'shoulder']


def _exit(f):
    try: f()
    except SystemExit as e: return str(e)
    return ''


def test_folds():
    g = lambda q: next((lambda p: G.folds(p.P, p.skip))(p) for p in B.body(q) if p.name == 'body'); assert g(S.DEFAULT) == []
    T = dict(S.DEFAULT['body']['tracks']); T = {**T, 'flank': T['pod_side']}; T['spine'] = T['ridge']; assert len(g(S.merge(S.DEFAULT, {'body': {'tracks': T}}))) > 5
    a = np.linspace(0, 1.75*np.pi, 60); eight = np.column_stack([0*a, 300 + 100*np.sin(2*a), 400 + 100*np.sin(a)]); P = np.stack([eight + [x, 0, 0] for x in range(0, 120, 10)]); assert len(G.folds(P)) == 2
    P[..., 0] += np.linspace(0, 600, 60); assert G.folds(P) == []                 # the same rows stretched along x: the parts pass each other


def test_tail_lip():
    ps = {p.name: p.P for p in B.body(S.DEFAULT)}; L = ps['tail_lip_L']; H = ps['body']; c = [0, L[0, :, 2].mean()]; rad = lambda q: np.linalg.norm(q[:, 1:] - c, axis=1).mean()
    n = L.shape[1]; at = lambda x: np.array([[x, *[np.interp(x, H[:, j, 0], H[:, j, k]) for k in (1, 2)]] for j in range(n)]); assert rad(L[4]) < rad(L[0]) - 3 and rad(L[-1]) < rad(at(L[-1, :, 0].mean())) - 3


def test_chassis_lines():
    c = S.DEFAULT['chassis']; X = np.linspace(900, 1840, 12); H, top = B.chassis_half(c, X)
    for f in (.5, .98, 1., 1.3, 50.): q = B.chassis_skin(c, X, f); assert abs(q[:, 1]).max() < 400 and (q[:, 2] <= H[:, -1, 2] + 5).all(), f
    low = {'chassis': {'top': [[x, z-150 if x > 600 else z] for x, z in c['top']]}, 'body': {'on_chassis': {**S.DEFAULT['body']['on_chassis'], 'valley': .2}}}; T = B.body_tracks(S.merge(S.DEFAULT, low)); assert T['valley'][0, 2] > T['under'][0, 2] + 60
    T = B.body_tracks(S.merge(S.DEFAULT, {'body': {'on_chassis': {**S.DEFAULT['body']['on_chassis'], 'valley': [[900, 640], [1840, 636]]}, 'tracks': {**S.DEFAULT['body']['tracks'], 'ridge_side': None}}})); assert 'ridge_side' not in T and abs(T['valley'][3, 2] - 639) < 6


def test_endplates():
    from f1base.livery import targets; two = targets('endplates', ['endplates']); assert len(two) == 2
    assert targets('endplates', ['endplates', 'endplates_L', 'endplates_R']) == [] and targets('endplates', ['endplates', 'endplates_L']) == two[1:] and targets('nonsense', []) == []


if __name__ == '__main__':
    for n, f in list(globals().items()):
        if n.startswith('test_'): f(); print('ok', n)
