import numpy as np, bpy, math
def crease(b, J, head=(0,0,0)):
    """sharpest fold (degrees between neighbouring faces) around the hood in a pose"""
    g = b.garments[0]; n = len(g.data.vertices); a = np.empty(n*3, 'f4'); g.data.vertices.foreach_get('co', a); R = a.reshape(-1, 3); b.pose(J, headrot=head)
    bpy.context.view_layer.update(); e = g.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); F = np.empty(len(m.polygons)*3, 'f4'); m.polygons.foreach_get('normal', F); F = F.reshape(-1, 3)
    E = {}; out = []
    ok = (R[:, 2] > -.47) & (abs(R[:, 0]) < .27) & (R[:, 1] < .12)
    for p in m.polygons:
        for k in p.edge_keys:
            if ok[k[0]] and ok[k[1]]: E.setdefault(k, []).append(p.index)
    P = np.array([v for v in E.values() if len(v) == 2]); d = (F[P[:, 0]]*F[P[:, 1]]).sum(1).clip(-1, 1); e.to_mesh_clear(); w = np.array(list(k for k, v in E.items() if len(v) == 2))[d < math.cos(math.radians(60))]; crease.at = R[w[:, 0]].round(2) if len(w) else None; return np.sort(np.degrees(np.arccos(d)))[[-1, -20, -200]]
