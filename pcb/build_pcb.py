# PI Dedektör — KiCad 7 PCB üretici
# Şemadaki (docs/Devre_Semasi.pdf) tüm bağlantıları, footprintleri ve yerleşimi tanımlar.
# Kullanım: python3 build_pcb.py place   -> PI_Dedektor.kicad_pcb (yolsuz) + .kicad_pro + .dsn
#           python3 build_pcb.py finish  -> SES içe al, GND dolgusu, DRC, kaydet
import sys, json, pathlib, pcbnew

HERE = pathlib.Path(__file__).resolve().parent
PCB = str(HERE / 'PI_Dedektor.kicad_pcb')
FPL = '/usr/share/kicad/footprints/'
OX, OY = 50.0, 50.0           # sayfa ofseti (mm)
W, H = 170.0, 115.0           # kart boyutu (mm)

R10 = ('Resistor_THT', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal')
R1W = ('Resistor_THT', 'R_Axial_DIN0414_L11.9mm_D4.5mm_P15.24mm_Horizontal')
CD = ('Capacitor_THT', 'C_Disc_D5.0mm_W2.5mm_P5.00mm')
CF = ('Capacitor_THT', 'C_Rect_L13.0mm_W5.0mm_P10.00mm_FKS3_FKP3_MKS4')
CP16 = ('Capacitor_THT', 'CP_Radial_D16.0mm_P7.50mm')
CP10 = ('Capacitor_THT', 'CP_Radial_D10.0mm_P5.00mm')
CP6 = ('Capacitor_THT', 'CP_Radial_D6.3mm_P2.50mm')
D35 = ('Diode_THT', 'D_DO-35_SOD27_P7.62mm_Horizontal')
D201 = ('Diode_THT', 'D_DO-201AD_P15.24mm_Horizontal')
TO92 = ('Package_TO_SOT_THT', 'TO-92_Inline_Wide')
TO220 = ('Package_TO_SOT_THT', 'TO-220-3_Vertical')
DIP8 = ('Package_DIP', 'DIP-8_W7.62mm')
DIP16 = ('Package_DIP', 'DIP-16_W7.62mm')
S19 = ('Connector_PinSocket_2.54mm', 'PinSocket_1x19_P2.54mm_Vertical')
S10 = ('Connector_PinSocket_2.54mm', 'PinSocket_1x10_P2.54mm_Vertical')
H4 = ('Connector_PinHeader_2.54mm', 'PinHeader_1x04_P2.54mm_Vertical')
H2 = ('Connector_PinHeader_2.54mm', 'PinHeader_1x02_P2.54mm_Vertical')
TB2 = ('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal')
TB4 = ('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-1,5-4_1x04_P5.00mm_Horizontal')
FUSE = ('Fuse', 'Fuseholder_Clip-5x20mm_Littelfuse_111_Inline_P20.00x5.00mm_D1.05mm_Horizontal')
BTN = ('Button_Switch_THT', 'SW_PUSH_6mm')
HOLE = ('MountingHole', 'MountingHole_3.2mm_M3')

G = 'GND'
# (ref, footprint, değer, x, y, dönüş, {pad: net})
PARTS = [
    # ---------------- Güç girişi
    ('J1', TB2, 'AKÜ 12V', 6, 20, 90, {'1': 'BAT_RAW', '2': G}),
    ('J2', TB2, 'ANAHTAR', 6, 38, 90, {'1': 'BAT_RAW', '2': 'SW_OUT'}),
    ('F1', FUSE, '5A', 16, 52, 0, {'1': 'SW_OUT', '2': 'FUSED'}),
    ('D1', D201, 'SB560', 32, 60, 180, {'1': '+12V', '2': 'FUSED'}),
    ('C1', CP16, '2200u/25V', 22, 20, 0, {'1': '+12V', '2': G}),
    ('C2', CP16, '2200u/25V', 42, 20, 0, {'1': '+12V', '2': G}),
    # ---------------- Verici
    ('Q1', TO220, 'IRF9640', 60, 8, 0, {'1': 'Q1_G', '2': 'COIL_HOT', '3': '+12V'}),
    ('U5', DIP8, 'TC4429', 58, 30, 0, {'1': '+12V', '8': '+12V', '2': 'TX_GATE', '4': G, '5': G, '6': 'GATE_DRV', '7': 'GATE_DRV'}),
    ('R5', R10, '10k', 72, 26, 90, {'1': 'TX_GATE', '2': G}),
    ('R6', R10, '10R', 76, 26, 90, {'1': 'GATE_DRV', '2': 'Q1_G'}),
    ('R7', R10, '1k', 80, 26, 90, {'1': 'Q1_G', '2': '+12V'}),
    ('CD1', CD, '100n', 52, 44, 0, {'1': '+12V', '2': G}),
    ('RD', R1W, '820R 1W', 86, 6, 0, {'1': 'COIL_HOT', '2': G}),
    ('J3', TB4, 'BOBIN', 88, 18, 0, {'1': 'COIL_HOT', '2': G, '3': 'COIL_ID', '4': G}),
    # ---------------- Besleme regülatörleri
    ('J4', H2, 'BUCK GİRİŞ', 6, 72, 0, {'1': '+12V', '2': G}),
    ('J5', H2, 'BUCK ÇIKIŞ 5V', 6, 82, 0, {'1': '+5V', '2': G}),
    ('C3', CP10, '470u', 16, 80, 0, {'1': '+5V', '2': G}),
    ('R3', R10, '47R', 28, 70, 0, {'1': '+12V', '2': 'RC_12'}),
    ('C4', CP6, '100u', 30, 78, 0, {'1': 'RC_12', '2': G}),
    ('U2', TO92, '78L05', 40, 78, 0, {'1': '+5VA', '2': G, '3': 'RC_12'}),
    ('C5', CP6, '10u', 51, 78, 0, {'1': '+5VA', '2': G}),
    ('U3', DIP8, 'TC7660S', 14, 92, 0, {'8': '+5VA', '2': 'CAP_P', '4': 'CAP_N', '3': G, '5': 'NEG_RAW'}),
    ('C6', CP6, '10u', 28, 92, 0, {'1': 'CAP_P', '2': 'CAP_N'}),
    ('CD8', CD, '100n', 28, 100, 0, {'1': '+5VA', '2': G}),
    ('R4', R10, '10R', 36, 92, 0, {'1': 'NEG_RAW', '2': '-5VA'}),
    ('C7', CP6, '100u', 50, 92, 0, {'1': G, '2': '-5VA'}),
    ('U4', TO92, 'MCP1700-3.3', 40, 106, 0, {'1': G, '2': '+5VA', '3': '+3V3A'}),
    ('C8', CD, '1u', 48, 106, 0, {'1': '+3V3A', '2': G}),
    ('CE1', CP6, '10u', 58, 84, 0, {'1': '+5VA', '2': G}),
    ('CE2', CP6, '10u', 58, 92, 0, {'1': G, '2': '-5VA'}),
    # ---------------- Ön yükselteç
    ('R8', R10, '1k', 68, 42, 0, {'1': 'COIL_HOT', '2': 'CLAMP'}),
    ('D2', D35, '1N4148', 68, 48, 0, {'1': G, '2': 'CLAMP'}),
    ('D3', D35, '1N4148', 68, 54, 0, {'1': 'CLAMP', '2': G}),
    ('U6', DIP8, 'NE5534', 84, 44, 0, {'3': 'CLAMP', '2': 'FB', '6': 'PREAMP_OUT', '7': '+5VA', '4': '-5VA'}),
    ('R9', R10, '47k', 68, 62, 0, {'1': 'FB', '2': 'PREAMP_OUT'}),
    ('R10', R10, '1k', 68, 66, 0, {'1': 'FB', '2': G}),
    ('CD2', CD, '100n', 96, 42, 90, {'1': '+5VA', '2': G}),
    ('CD3', CD, '100n', 100, 42, 90, {'1': G, '2': '-5VA'}),
    # ---------------- Örnekleme + entegratörler
    ('U7', DIP16, 'DG442', 70, 76, 0, {'1': 'S_MAIN', '16': 'S_REF', '3': 'PREAMP_OUT', '14': 'PREAMP_OUT',
                                       '2': 'SW_A', '15': 'SW_B', '4': '-5VA', '13': '+5VA', '12': '+5VA',
                                       '5': G, '8': G, '9': G}),
    ('CD4', CD, '100n', 60, 100, 0, {'1': '+5VA', '2': G}),
    ('CD5', CD, '100n', 60, 106, 0, {'1': G, '2': '-5VA'}),
    ('R14', R10, '10k', 84, 76, 90, {'1': 'SW_A', '2': 'INT_A_N'}),
    ('R15', R10, '10k', 88, 76, 90, {'1': 'SW_B', '2': 'INT_B_N'}),
    ('U8', DIP8, 'TL072', 94, 64, 0, {'2': 'INT_A_N', '3': G, '1': 'INT_A_OUT', '6': 'INT_B_N', '5': G,
                                      '7': 'INT_B_OUT', '8': '+5VA', '4': '-5VA'}),
    ('CD6', CD, '100n', 99, 60, 0, {'1': '+5VA', '2': G}),
    ('CD7', CD, '100n', 99, 56, 0, {'1': G, '2': '-5VA'}),
    ('C12', CF, '1u film', 94, 92, 0, {'1': 'INT_A_N', '2': 'INT_A_OUT'}),
    ('C13', CF, '1u film', 94, 100, 0, {'1': 'INT_B_N', '2': 'INT_B_OUT'}),
    ('R16', R10, '1M', 94, 108, 0, {'1': 'INT_A_N', '2': 'INT_A_OUT'}),
    ('R17', R10, '1M', 94, 84, 0, {'1': 'INT_B_N', '2': 'INT_B_OUT'}),
    ('R18', R10, '10k', 110, 64, 90, {'1': 'INT_A_OUT', '2': 'AIN0'}),
    ('R19', R10, '10k', 114, 64, 90, {'1': '+3V3A', '2': 'AIN0'}),
    ('R20', R10, '10k', 110, 80, 90, {'1': 'INT_B_OUT', '2': 'AIN1'}),
    ('R21', R10, '10k', 114, 80, 90, {'1': '+3V3A', '2': 'AIN1'}),
    ('C14', CD, '100n', 110, 96, 0, {'1': 'AIN0', '2': G}),
    ('C15', CD, '100n', 110, 102, 0, {'1': 'AIN1', '2': G}),
    ('J6', S10, 'ADS1115', 122, 64, 0, {'1': '+3V3A', '2': G, '3': 'SCL', '4': 'SDA', '5': G,
                                        '7': 'AIN0', '8': 'AIN1', '9': G, '10': G}),
    # ---------------- ESP32 DevKitC V4 (38 pin)
    ('J7', S19, 'ESP32 sol', 136, 10, 0, {'1': '+3V3D', '5': 'COIL_ID', '6': 'BAT_SENSE', '7': 'BTN_ZERO',
                                          '8': 'BTN_SENS', '9': 'TX_GATE', '10': 'S_MAIN', '11': 'S_REF',
                                          '14': G, '19': '+5V'}),
    ('J8', S19, 'ESP32 sag', 161.4, 10, 0, {'1': G, '3': 'SCL', '6': 'SDA', '7': G, '9': 'BUZ',
                                            '11': 'GPS_RX', '12': 'GPS_TX'}),
    ('R11', R10, '10k 1%', 126, 18, 90, {'1': '+3V3D', '2': 'COIL_ID'}),
    ('C10', CD, '100n', 130, 30, 90, {'1': 'COIL_ID', '2': G}),
    ('R1', R10, '100k 1%', 126, 34, 90, {'1': '+12V', '2': 'BAT_SENSE'}),
    ('R2', R10, '22k 1%', 130, 44, 90, {'1': 'BAT_SENSE', '2': G}),
    ('C11', CD, '100n', 126, 50, 90, {'1': 'BAT_SENSE', '2': G}),
    # ---------------- GPS, tuşlar, ses
    ('J9', H4, 'GPS VCC RX TX GND', 140, 74, 90, {'1': '+5V', '2': 'GPS_RX', '3': 'GPS_TX', '4': G}),
    ('SW2', BTN, 'SIFIRLA', 136, 84, 0, {'1': 'BTN_ZERO', '2': G}),
    ('SW3', BTN, 'HASSASIYET', 152, 84, 0, {'1': 'BTN_SENS', '2': G}),
    ('Q2', TO92, 'BC547', 140, 102, 0, {'1': 'BUZ_C', '2': 'BUZ_B', '3': G}),
    ('R12', R10, '1k', 124, 98, 0, {'1': 'BUZ', '2': 'BUZ_B'}),
    ('R13', R10, '100R', 148, 106, 0, {'1': 'BUZ_C', '2': 'BUZ_N'}),
    ('J10', H2, 'BUZZER', 162, 98, 0, {'1': '+5V', '2': 'BUZ_N'}),
    # ---------------- Montaj delikleri
    ('H1', HOLE, '', 4, 4, 0, {}), ('H2', HOLE, '', W - 4, 4, 0, {}),
    ('H3', HOLE, '', 4, H - 4, 0, {}), ('H4', HOLE, '', W - 4, H - 4, 0, {}),
]

NETCLASSES = {
    'HV':    dict(track=1.0, clear=0.8, nets=['COIL_HOT']),
    'POWER': dict(track=1.8, clear=0.5, nets=['+12V', 'BAT_RAW', 'SW_OUT', 'FUSED']),
    'GND':   dict(track=1.0, clear=0.5, nets=['GND']),
    'SUPPLY': dict(track=1.0, clear=0.4, nets=['+5V', '+5VA', '-5VA', '+3V3A', '+3V3D', 'RC_12', 'NEG_RAW', 'GATE_DRV', 'Q1_G']),
}
DEFAULT = dict(track=0.6, clear=0.4, via=1.6, drill=0.8)

mm = pcbnew.FromMM
def V(x, y): return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))

def write_project():
    classes = [{"name": "Default", "clearance": DEFAULT['clear'], "track_width": DEFAULT['track'],
                "via_diameter": DEFAULT['via'], "via_drill": DEFAULT['drill'],
                "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25,
                "diff_pair_width": 0.2, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)",
                "schematic_color": "rgba(0, 0, 0, 0.000)", "wire_width": 6, "bus_width": 12}]
    pats = []
    for n, c in NETCLASSES.items():
        d = dict(classes[0]); d.update(name=n, clearance=c['clear'], track_width=c['track'])
        classes.append(d)
        pats += [{"netclass": n, "pattern": net} for net in c['nets']]
    pro = {"board": {"design_settings": {"rules": {"min_clearance": 0.4, "min_track_width": 0.5,
                                                   "min_via_diameter": 1.2, "min_through_hole_diameter": 0.6,
                                                   "min_copper_edge_clearance": 0.5}}},
           "meta": {"filename": "PI_Dedektor.kicad_pro", "version": 1},
           "net_settings": {"classes": classes, "meta": {"version": 3}, "net_colors": None,
                            "netclass_assignments": None, "netclass_patterns": pats},
           "pcbnew": {"last_paths": {}, "page_layout_descr_file": ""}}
    (HERE / 'PI_Dedektor.kicad_pro').write_text(json.dumps(pro, indent=2))

def place():
    b = pcbnew.BOARD()
    nets = {}
    def net(n):
        if n not in nets:
            ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni
        return nets[n]
    for ref, (lib, fpn), val, x, y, rot, pads in PARTS:
        fp = pcbnew.FootprintLoad(FPL + lib + '.pretty', fpn)
        assert fp, fpn
        fp.SetReference(ref); fp.SetValue(val)
        fp.SetFPID(pcbnew.LIB_ID(lib, fpn))
        if ref.startswith('H'): fp.Reference().SetVisible(False)
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0))); fp.Reference().SetTextThickness(mm(0.15))
        b.Add(fp)
        fp.SetPosition(V(x, y)); fp.SetOrientationDegrees(rot)
        names = {p.GetNumber() for p in fp.Pads()}
        for pn, n in pads.items():
            assert pn in names, (ref, pn, names)
        for p in fp.Pads():
            if p.GetNumber() in pads: p.SetNet(net(pads[p.GetNumber()]))
    # kart çerçevesi (köşeler yuvarlatılmadan, CNC için düz)
    pts = [(0, 0), (W, 0), (W, H), (0, H)]
    for i in range(4):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
        s.SetStart(V(*pts[i])); s.SetEnd(V(*pts[(i + 1) % 4])); s.SetWidth(mm(0.1)); b.Add(s)
    # yazılar
    def text(t, x, y, size=1.5, layer=pcbnew.F_SilkS):
        tx = pcbnew.PCB_TEXT(b); tx.SetText(t); tx.SetPosition(V(x, y)); tx.SetLayer(layer)
        tx.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); tx.SetTextThickness(mm(size * 0.15)); b.Add(tx)
    text('PI DEDEKTOR v1.0', 105, 112, 2.0)
    text('GUC / VERICI', 30, 3, 1.5)
    text('ANALOG', 100, 36, 1.5)
    text('ESP32 DevKitC V4 (38 pin) - USB asagi', 148, 2, 1.2)
    text('!! COIL_HOT -200V !!', 92, 30, 1.2)
    b.SetFileName(PCB)
    write_project()
    pcbnew.SaveBoard(PCB, b)
    return b

def overlaps(b):
    boxes = []
    for fp in b.GetFootprints():
        cy = fp.GetCourtyard(pcbnew.F_CrtYd)
        bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False, False)
        boxes.append((fp.GetReference(), bb))
    bad = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b2 = boxes[i][1], boxes[j][1]
            if a.Intersects(b2): bad.append((boxes[i][0], boxes[j][0]))
    edge = pcbnew.BOX2I(V(0, 0), pcbnew.VECTOR2I(mm(W), mm(H)))
    out = [r for r, bb in boxes if not edge.Contains(bb)]
    return bad, out

def add_zones(b):
    for layer in (pcbnew.B_Cu, pcbnew.F_Cu):
        z = pcbnew.ZONE(b)
        z.SetLayer(layer); z.SetNetCode(b.FindNet('GND').GetNetCode())
        z.SetLocalClearance(mm(0.6)); z.SetMinThickness(mm(0.5))
        z.SetThermalReliefGap(mm(0.6)); z.SetThermalReliefSpokeWidth(mm(0.8))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        ol = z.Outline(); ol.NewOutline()
        for x, y in [(0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)]:
            ol.Append(mm(OX + x), mm(OY + y))
        b.Add(z)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'place':
        b = place()
        b = pcbnew.LoadBoard(PCB)
        bad, out = overlaps(b)
        print('OVERLAP', bad); print('OUTSIDE', out)

    elif cmd == 'finish':
        b = pcbnew.LoadBoard(PCB)
        add_zones(b)
        pcbnew.SaveBoard(PCB, b)
        print('saved')
    elif cmd == 'drc':
        b = pcbnew.LoadBoard(PCB)
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        print('DRC', pcbnew.WriteDRCReport(b, str(HERE / 'DRC_raporu.txt'), pcbnew.EDA_UNITS_MILLIMETRES, True))
