# PI Dedektör — CNC router için PCB G-code üretici (yalıtım kazıma + delme + kesim)
# KiCad kartından doğrudan bakır geometrisini okur (pcbnew + shapely).
# Kullanım: python3 cnc_gcode.py ../PI_Dedektor.kicad_pcb  -> ./gcode/*.nc ve önizleme PNG
#
# Koordinat: X0 Y0 = kartın SOL ALT köşesi, Z0 = bakır yüzeyi. Birim mm.
# Alt yüz dosyaları kart SOL-SAĞ çevrilmiş (dikey eksen etrafında) olarak üretilir.
import sys, math, pathlib
import pcbnew
from shapely.geometry import Polygon, LineString, MultiPolygon, Point, box
from shapely.ops import unary_union

# ------------------------------------------------------------------ AYARLAR (makinenize göre değiştirin)
ISO_TOOL_W   = 0.20    # V-uç kesim genişliği (mm) — 20°/0.1 mm uç, ~0.08 mm derinlikte
ISO_PASSES   = 3       # bakır çevresinde iç içe geçiş sayısı
ISO_OVERLAP  = 0.15    # geçişler arası bindirme oranı
ISO_DEPTH    = -0.08   # yalıtım derinliği (mm)
ISO_FEED     = 250     # mm/dk
PLUNGE_FEED  = 60
SAFE_Z       = 2.0
TRAVEL_Z     = 1.0
SPINDLE      = 12000
DRILL_DEPTH  = -1.9    # 1,6 mm kart + pay
DRILL_FEED   = 60
PECK         = 0.6
CUT_TOOL_D   = 2.0     # kesim freze çapı
CUT_DEPTH    = -1.8
CUT_STEP     = 0.45
CUT_FEED     = 200
TAB_W, TAB_H = 3.0, 0.6  # kesim köprüleri: genişlik, bırakılan yükseklik
# ------------------------------------------------------------------

pcbf = sys.argv[1]
OUT = pathlib.Path(__file__).resolve().parent / 'gcode'; OUT.mkdir(exist_ok=True)
b = pcbnew.LoadBoard(pcbf)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
T = pcbnew.ToMM
bb = b.GetBoardEdgesBoundingBox()
# kenar çizgisinin kalınlığını at
X0, Y0 = T(bb.GetX()) + 0.05, T(bb.GetY()) + 0.05
BW, BH = T(bb.GetWidth()) - 0.1, T(bb.GetHeight()) - 0.1

def to_xy(p, mirror=False):
    x, y = T(p.x) - X0, BH - (T(p.y) - Y0)          # Y yukarı
    return (BW - x if mirror else x), y

def sps_to_shapely(sps, mirror):
    polys = []
    for i in range(sps.OutlineCount()):
        ol = sps.Outline(i)
        ext = [to_xy(ol.CPoint(k), mirror) for k in range(ol.PointCount())]
        holes = []
        for h in range(sps.HoleCount(i)):
            hl = sps.Hole(i, h); holes.append([to_xy(hl.CPoint(k), mirror) for k in range(hl.PointCount())])
        if len(ext) >= 3:
            polys.append(Polygon(ext, holes).buffer(0))
    return polys

def copper(layer, mirror):
    polys = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if not p.IsOnLayer(layer): continue
            s = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, layer, 0, pcbnew.FromMM(0.005))
            polys += sps_to_shapely(s, mirror)
    for t in b.GetTracks():
        if not t.IsOnLayer(layer): continue
        if t.GetClass() == 'PCB_VIA':
            polys.append(Point(*to_xy(t.GetPosition(), mirror)).buffer(T(t.GetWidth()) / 2, 32))
        else:
            polys.append(LineString([to_xy(t.GetStart(), mirror), to_xy(t.GetEnd(), mirror)]).buffer(T(t.GetWidth()) / 2, 32))
    for z in b.Zones():
        if z.IsOnLayer(layer):
            polys += sps_to_shapely(z.GetFilledPolysList(layer), mirror)
    return unary_union(polys)

def rings(geom):
    gs = geom.geoms if hasattr(geom, 'geoms') else [geom]
    out = []
    for g in gs:
        if g.is_empty: continue
        if g.geom_type == 'Polygon':
            out.append(list(g.exterior.coords)); out += [list(r.coords) for r in g.interiors]
        elif g.geom_type in ('LineString', 'LinearRing'):
            out.append(list(g.coords))
        elif hasattr(g, 'geoms'):
            out += rings(g)
    return out

def order_paths(paths):
    res, cur = [], (0.0, 0.0)
    left = paths[:]
    while left:
        i = min(range(len(left)), key=lambda k: (left[k][0][0] - cur[0]) ** 2 + (left[k][0][1] - cur[1]) ** 2)
        p = left.pop(i); res.append(p); cur = p[-1]
    return res

def header(title, tool):
    return [f'( PI Dedektor PCB - {title} )', f'( Takim: {tool} )',
            '( Sifir: kartin SOL ALT kosesi, Z0 = bakir yuzeyi, birim mm )',
            'G21', 'G90', 'G17', 'G94', f'G0 Z{SAFE_Z:.3f}', f'M3 S{SPINDLE}', 'G4 P2']

def footer():
    return [f'G0 Z{SAFE_Z:.3f}', 'M5', 'G0 X0 Y0', 'M2']

def isolation(layer, mirror, name, title):
    cu = copper(layer, mirror)
    board = box(0, 0, BW, BH)
    paths = []
    step = ISO_TOOL_W * (1 - ISO_OVERLAP)
    for k in range(ISO_PASSES):
        off = ISO_TOOL_W / 2 + k * step
        g = cu.buffer(off, join_style=1).simplify(0.01).boundary.intersection(board.buffer(-0.05))
        paths += [p for p in rings(g) if len(p) >= 2]
    paths = order_paths([[(round(x, 3), round(y, 3)) for x, y in p] for p in paths])
    g = header(title, f'V-uc, kesim genisligi {ISO_TOOL_W} mm, derinlik {ISO_DEPTH} mm')
    for p in paths:
        g.append(f'G0 Z{TRAVEL_Z:.3f}'); g.append(f'G0 X{p[0][0]:.3f} Y{p[0][1]:.3f}')
        g.append(f'G1 Z{ISO_DEPTH:.3f} F{PLUNGE_FEED}'); g.append(f'F{ISO_FEED}')
        for x, y in p[1:]: g.append(f'G1 X{x:.3f} Y{y:.3f}')
    g += footer()
    (OUT / name).write_text('\n'.join(g) + '\n')
    return cu, paths

def drills(mirror):
    holes = {}
    for fp in b.GetFootprints():
        for p in fp.Pads():
            d = round(T(p.GetDrillSize().x), 2)
            if d > 0: holes.setdefault(d, []).append(to_xy(p.GetPosition(), mirror))
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_VIA':
            holes.setdefault(round(T(t.GetDrillValue()), 2), []).append(to_xy(t.GetPosition(), mirror))
    # matkap ucu gruplaması (atölyede bulunan uçlar)
    bits = [0.8, 1.0, 1.2, 1.5, 2.0, 3.2]
    grouped = {}
    for d, pts in holes.items():
        bit = min(bits, key=lambda x: (x < d - 0.05, abs(x - d)))
        grouped.setdefault(bit, []).extend(pts)
    files = []
    for i, (bit, pts) in enumerate(sorted(grouped.items())):
        pts = order_paths([[p] for p in pts])
        g = header(f'Delme {bit} mm ({len(pts)} delik)', f'{bit} mm matkap ucu')
        for (x, y), in pts:
            g.append(f'G0 X{x:.3f} Y{y:.3f}'); g.append(f'G0 Z{TRAVEL_Z:.3f}')
            z = 0.0
            while z > DRILL_DEPTH:
                z = max(DRILL_DEPTH, z - PECK)
                g.append(f'G1 Z{z:.3f} F{DRILL_FEED}'); g.append(f'G0 Z{TRAVEL_Z:.3f}')
        g += footer()
        name = f'01_delme_{i + 1}_{str(bit).replace(".", "-")}mm.nc'
        (OUT / name).write_text('\n'.join(g) + '\n'); files.append((name, bit, len(pts)))
    return files

def outline():
    r = CUT_TOOL_D / 2
    x0, y0, x1, y1 = -r, -r, BW + r, BH + r
    tabs = [((x0 + x1) / 2, y0, 'x'), ((x0 + x1) / 2, y1, 'x'), (x0, (y0 + y1) / 2, 'y'), (x1, (y0 + y1) / 2, 'y')]
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    g = header('Kart kesimi (dis cevre, kopruler ile)', f'{CUT_TOOL_D} mm duz freze')
    g.append(f'G0 X{x0:.3f} Y{y0:.3f}'); g.append(f'G0 Z{TRAVEL_Z:.3f}')
    z = 0.0
    while z > CUT_DEPTH:
        z = max(CUT_DEPTH, z - CUT_STEP)
        tab_z = CUT_DEPTH + TAB_H
        g.append(f'G1 Z{z:.3f} F{PLUNGE_FEED}'); g.append(f'F{CUT_FEED}')
        for (xa, ya), (xb, yb) in zip(corners[:-1], corners[1:]):
            if z < tab_z:   # köprüleri atla
                for tx, ty, ax in tabs:
                    on = (ax == 'x' and abs(ya - ty) < 1e-6 and abs(yb - ty) < 1e-6) or \
                         (ax == 'y' and abs(xa - tx) < 1e-6 and abs(xb - tx) < 1e-6)
                    if on:
                        dirx, diry = (1 if xb > xa else -1 if xb < xa else 0), (1 if yb > ya else -1 if yb < ya else 0)
                        sx, sy = tx - dirx * (TAB_W / 2 + r), ty - diry * (TAB_W / 2 + r)
                        ex, ey = tx + dirx * (TAB_W / 2 + r), ty + diry * (TAB_W / 2 + r)
                        g.append(f'G1 X{sx:.3f} Y{sy:.3f}'); g.append(f'G1 Z{tab_z:.3f}')
                        g.append(f'G1 X{ex:.3f} Y{ey:.3f}'); g.append(f'G1 Z{z:.3f}')
            g.append(f'G1 X{xb:.3f} Y{yb:.3f}')
    g += footer()
    (OUT / '04_kart_kesimi.nc').write_text('\n'.join(g) + '\n')

def preview(cu, paths, name, title):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(14, 14 * BH / BW))
    for gpoly in (cu.geoms if hasattr(cu, 'geoms') else [cu]):
        xs, ys = gpoly.exterior.xy; ax.fill(xs, ys, color='#d9a441', lw=0)
        for r_ in gpoly.interiors: xs, ys = r_.xy; ax.fill(xs, ys, color='white', lw=0)
    for p in paths:
        xs, ys = zip(*p); ax.plot(xs, ys, color='#1d4e89', lw=0.4)
    ax.plot([0, BW, BW, 0, 0], [0, 0, BH, BH, 0], 'k-', lw=1)
    ax.set_aspect('equal'); ax.set_title(title); ax.set_xlabel('X (mm)'); ax.set_ylabel('Y (mm)')
    fig.tight_layout(); fig.savefig(OUT / name, dpi=110); plt.close(fig)

def alignment():
    # Kartın dikey orta eksenine göre simetrik iki pim: çevirince yer değiştirir, hizayı korur
    pts = [(-8.0, BH / 2), (BW + 8.0, BH / 2)]
    g = header('Hizalama pimleri (plaket + altlik tahtasina 3 mm derin)', '3.0 mm matkap veya freze')
    for x, y in pts:
        g.append(f'G0 X{x:.3f} Y{y:.3f}'); g.append(f'G0 Z{TRAVEL_Z:.3f}')
        z = 0.0
        while z > -4.6:
            z = max(-4.6, z - PECK)
            g.append(f'G1 Z{z:.3f} F{DRILL_FEED}'); g.append(f'G0 Z{TRAVEL_Z:.3f}')
    g += footer()
    (OUT / '00_hizalama_pimleri.nc').write_text('\n'.join(g) + '\n')

if __name__ == '__main__':
    alignment()
    cu_f, p_f = isolation(pcbnew.F_Cu, False, '02_ust_yuz_yalitim.nc', 'UST YUZ yalitim kazima')
    cu_b, p_b = isolation(pcbnew.B_Cu, True, '03_alt_yuz_yalitim.nc', 'ALT YUZ yalitim kazima (kart sol-sag cevrilmis)')
    dr = drills(False)
    outline()
    preview(cu_f, p_f, 'onizleme_ust_yuz.png', 'Üst yüz: bakır (sarı) ve freze yolları (mavi)')
    preview(cu_b, p_b, 'onizleme_alt_yuz.png', 'Alt yüz (çevrilmiş): bakır ve freze yolları')
    print('kart', round(BW, 2), 'x', round(BH, 2), 'mm')
    print('ust yol sayisi', len(p_f), 'alt', len(p_b))
    for f in dr: print('delme', f)
    for f in sorted(OUT.glob('*.nc')): print(f.name, sum(1 for _ in open(f)), 'satir')
