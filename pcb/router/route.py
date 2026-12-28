# PI Dedektör — basit iki katmanlı otomatik yönlendirici (KiCad pcbnew + C çekirdek)
# Kullanım: python3 route.py ../PI_Dedektor.kicad_pcb
import sys, ctypes, pathlib, time, random
import numpy as np
from scipy.ndimage import distance_transform_edt
import pcbnew

HERE = pathlib.Path(__file__).resolve().parent
lib = ctypes.CDLL(str(HERE / 'libastar.so'))
lib.route.restype = ctypes.c_int

RES = 0.25          # ızgara (mm)
MARGIN = 0.15       # çapraz/ızgara yuvarlama payı (mm)
EDGE_CLR = 0.6      # kart kenarı aralığı (mm)
VIA_D, VIA_DRILL = 1.6, 0.8
# ağ -> (iz genişliği, aralık)
CLASS = {'COIL_HOT': (1.0, 0.8), '+12V': (1.8, 0.5), 'BAT_RAW': (1.8, 0.5), 'SW_OUT': (1.8, 0.5),
         'FUSED': (1.8, 0.5), 'GND': (1.0, 0.5)}
for n in ['+5V', '+5VA', '-5VA', '+3V3A', '+3V3D', 'RC_12', 'NEG_RAW', 'GATE_DRV', 'Q1_G']:
    CLASS[n] = (1.0, 0.4)
DEF = (0.6, 0.4)

pcbf = sys.argv[1]
b = pcbnew.LoadBoard(pcbf)
for t in list(b.GetTracks()): b.Remove(t)
mm, tomm = pcbnew.FromMM, pcbnew.ToMM
bb = b.GetBoardEdgesBoundingBox()
X0, Y0 = tomm(bb.GetX()), tomm(bb.GetY())
BW, BH = tomm(bb.GetWidth()), tomm(bb.GetHeight())
W, H = int(round(BW / RES)), int(round(BH / RES))
yy, xx = np.mgrid[0:H, 0:W]
cx, cy = (xx + 0.5) * RES, (yy + 0.5) * RES      # hücre merkezleri (kart koordinatı, mm)

# ---------------------------------------------------------------- bakırı ızgaraya dök
owner = np.full((2, H, W), -1, np.int32)          # -1 boş, >=0 ağ kodu, büyük sayılar: ağsız bakır/delik
names = {}
def netname(code): return names.get(code, '')
def clsof(code):
    return CLASS.get(netname(code), DEF)

def rasterize_poly(poly, code, layers):
    for oi in range(poly.OutlineCount()):
        ol = poly.Outline(oi)
        pts = np.array([(tomm(ol.CPoint(i).x) - X0, tomm(ol.CPoint(i).y) - Y0) for i in range(ol.PointCount())])
        x0, y0 = pts.min(0); x1, y1 = pts.max(0)
        i0, i1 = max(0, int(x0 / RES) - 1), min(W, int(x1 / RES) + 2)
        j0, j1 = max(0, int(y0 / RES) - 1), min(H, int(y1 / RES) + 2)
        px, py = cx[j0:j1, i0:i1], cy[j0:j1, i0:i1]
        inside = np.zeros(px.shape, bool); n = len(pts)
        for k in range(n):
            xa, ya = pts[k]; xb, yb = pts[(k + 1) % n]
            cond = ((ya > py) != (yb > py))
            xint = (xb - xa) * (py - ya) / np.where(yb - ya == 0, 1e-12, yb - ya) + xa
            inside ^= cond & (px < xint)
        for L in layers:
            owner[L, j0:j1, i0:i1][inside] = code

pads_of = {}
dummy = 100000
for fp in b.GetFootprints():
    for p in fp.Pads():
        code = p.GetNetCode()
        poly = pcbnew.SHAPE_POLY_SET()
        p.TransformShapeToPolygon(poly, pcbnew.F_Cu, 0, mm(0.01))
        if code <= 0:
            code = dummy; dummy += 1
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:      # montaj deliği
                r = tomm(p.GetDrillSize().x) / 2 + 0.3
                pos = p.GetPosition(); px_, py_ = tomm(pos.x) - X0, tomm(pos.y) - Y0
                m = (cx - px_) ** 2 + (cy - py_) ** 2 <= r * r
                owner[0][m] = code; owner[1][m] = code
                continue
        else:
            names[code] = p.GetNetname()
            pads_of.setdefault(code, []).append(p)
        rasterize_poly(poly, code, (0, 1))

pad_owner = owner.copy()
edge = (cx < EDGE_CLR) | (cy < EDGE_CLR) | (cx > BW - EDGE_CLR) | (cy > BH - EDGE_CLR)

def clr_groups():
    g = {}
    for code in set(np.unique(owner)) - {-1}:
        c = 0.8 if netname(code) == 'COIL_HOT' else (0.5 if CLASS.get(netname(code), DEF)[1] == 0.5 else 0.4)
        g.setdefault(c, []).append(code)
    return g

def draw_segment(code, L, a, b2, w):
    (xa, ya), (xb, yb) = a, b2
    r = w / 2
    x0, x1 = min(xa, xb) - r, max(xa, xb) + r; y0, y1 = min(ya, yb) - r, max(ya, yb) + r
    i0, i1 = max(0, int(x0 / RES) - 1), min(W, int(x1 / RES) + 2)
    j0, j1 = max(0, int(y0 / RES) - 1), min(H, int(y1 / RES) + 2)
    px, py = cx[j0:j1, i0:i1], cy[j0:j1, i0:i1]
    dx, dy = xb - xa, yb - ya; ll = dx * dx + dy * dy
    t = np.clip(((px - xa) * dx + (py - ya) * dy) / ll, 0, 1) if ll > 0 else 0
    d2 = (px - xa - t * dx) ** 2 + (py - ya - t * dy) ** 2
    m = d2 <= r * r
    for LL in ([L] if L in (0, 1) else [0, 1]):
        sub = owner[LL, j0:j1, i0:i1]; sub[m & (sub == -1)] = code

def free_masks(code):
    w, c_own = clsof(code)
    hv = netname(code) == 'COIL_HOT'
    fr = np.ones((2, H, W), bool); via = np.ones((H, W), bool)
    for c, codes in clr_groups().items():
        cl = max(c_own, c)
        oth = np.isin(owner, [k for k in codes if k != code])
        for L in range(2):
            if not oth[L].any(): continue
            dist = distance_transform_edt(~oth[L]) * RES
            fr[L] &= dist > (w / 2 + cl + MARGIN)
            via &= dist > (VIA_D / 2 + cl + MARGIN)
    for L in range(2): fr[L] &= ~edge
    via &= ~edge
    # delikler arası: via, başka ağın padine çok yakın olmasın (yukarıda kapsandı)
    return fr, via

def cells_to_mm(i): return ((i % W) + 0.5) * RES, ((i // W) + 0.5) * RES

tracks, vias, unrouted = [], [], []   # (code, layer, (x,y), (x,y), w) / (code, (x,y))

def route_net(code):
    w, _ = clsof(code)
    pads = pads_of[code]
    if len(pads) < 2: return True
    pad_cells = []
    for p in pads:
        m = np.zeros((2, H, W), bool)
        pos = p.GetPosition(); px_, py_ = tomm(pos.x) - X0, tomm(pos.y) - Y0
        m[:] = (pad_owner == code)
        # yalnızca bu padin bölgesi
        rr = (tomm(p.GetSize().x) ** 2 + tomm(p.GetSize().y) ** 2) ** 0.5 / 2 + RES
        near = (cx - px_) ** 2 + (cy - py_) ** 2 <= rr * rr
        m &= near[None]
        pad_cells.append(m)
    connected = pad_cells[0].copy()
    todo = list(range(1, len(pads)))
    # en yakın paddan başla
    while todo:
        fr, via = free_masks(code)
        fr |= (owner == code)          # kendi bakırı her zaman geçilebilir
        tgt = np.zeros((2, H, W), bool)
        for k in todo: tgt |= pad_cells[k]
        src = connected & fr
        out = np.zeros(200000, np.int32)
        n = lib.route(W, H, fr.astype(np.uint8).ctypes.data_as(ctypes.c_void_p),
                      via.astype(np.uint8).ctypes.data_as(ctypes.c_void_p),
                      src.astype(np.uint8).ctypes.data_as(ctypes.c_void_p),
                      tgt.astype(np.uint8).ctypes.data_as(ctypes.c_void_p),
                      ctypes.c_float(25.0), ctypes.c_float(0.6), ctypes.c_float(3.0),
                      out.ctypes.data_as(ctypes.c_void_p), 200000, 6000000)
        if n == 0:
            unrouted.append((netname(code), [pads[k].GetParent().GetReference() + '.' + pads[k].GetNumber() for k in todo]))
            return False
        path = out[:n]
        end = path[-1]; L_end, r_end = end // (W * H), end % (W * H)
        hit = [k for k in todo if pad_cells[k][L_end].flat[r_end]]
        k = hit[0]; todo.remove(k)
        # yolu segmentlere çevir
        segs = []
        cur = [path[0]]
        for a, c2 in zip(path[:-1], path[1:]):
            if a // (W * H) != c2 // (W * H):        # katman değişimi = via
                segs.append(cur); cur = [c2]
                xy = cells_to_mm(a % (W * H)); vias.append((code, xy))
                vm = (cx - xy[0]) ** 2 + (cy - xy[1]) ** 2 <= (VIA_D / 2) ** 2
                for LL in range(2): owner[LL][vm & (owner[LL] == -1)] = code
                connected[:, vm] = True
            else:
                cur.append(c2)
        segs.append(cur)
        for sg in segs:
            L = sg[0] // (W * H)
            pts = [cells_to_mm(i % (W * H)) for i in sg]
            # doğrusal parçaları birleştir
            simp = [pts[0]]
            for i in range(1, len(pts) - 1):
                (x0, y0), (x1, y1), (x2, y2) = simp[-1], pts[i], pts[i + 1]
                if abs((x1 - x0) * (y2 - y1) - (y1 - y0) * (x2 - x1)) > 1e-9: simp.append(pts[i])
            simp.append(pts[-1])
            for a, c2 in zip(simp[:-1], simp[1:]):
                if a == c2: continue
                tracks.append((code, L, a, c2, w)); draw_segment(code, L, a, c2, w)
            for i in sg: connected[L].flat[i % (W * H)] = True
        # iz bakırını bağlı say
        connected |= (owner == code) & ~np.isin(np.arange(1), [])  # tüm kendi bakırı
        for kk in todo:  # henüz bağlanmamış padleri bağlı sayma
            connected &= ~pad_cells[kk]
        connected |= pad_cells[k]
    return True

codes = sorted(pads_of, key=lambda c: (0 if netname(c) == 'COIL_HOT' else 1 if clsof(c)[0] >= 1.8 else 3 if netname(c) == 'GND' else 2,
                                       len(pads_of[c])))
order = codes[:]
best = None
for attempt in range(3):
    owner[:] = pad_owner; tracks.clear(); vias.clear(); unrouted.clear()
    failed = []
    t0 = time.time()
    for c in order:
        if not route_net(c): failed.append(c)
    print(f'deneme {attempt + 1}: {len(failed)} başarısız {[netname(c) for c in failed]}  ({time.time() - t0:.0f} s)', flush=True)
    if best is None or len(failed) < len(best[0]):
        best = (failed[:], list(tracks), list(vias), list(unrouted))
    if not failed: break
    order = failed + [c for c in order if c not in failed]
    random.shuffle(order[len(failed):]) if attempt >= 2 else None

failed, tracks, vias, unrouted = best
print('bağlanamayan padler:', unrouted)
for code, L, a, c2, w in tracks:
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(pcbnew.VECTOR2I(mm(float(X0 + a[0])), mm(float(Y0 + a[1])))); t.SetEnd(pcbnew.VECTOR2I(mm(float(X0 + c2[0])), mm(float(Y0 + c2[1]))))
    t.SetWidth(mm(float(w))); t.SetLayer(pcbnew.F_Cu if L == 0 else pcbnew.B_Cu); t.SetNetCode(int(code)); b.Add(t)
for code, xy in vias:
    v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(mm(float(X0 + xy[0])), mm(float(Y0 + xy[1]))))
    v.SetWidth(mm(VIA_D)); v.SetDrill(mm(VIA_DRILL)); v.SetNetCode(int(code)); b.Add(v)
pcbnew.SaveBoard(pcbf, b)
print('iz', len(tracks), 'via', len(vias), 'başarısız', [netname(c) for c in failed])
