# PI Dedektör devre şeması — 4 sayfa (schemdraw)
# Kullanım: python tools/sema.py  -> docs/sema_1..4.png ve docs/Devre_Semasi.pdf
import schemdraw, schemdraw.elements as elm
from schemdraw.elements import IcPin
import pathlib
schemdraw.use('matplotlib')
import matplotlib; matplotlib.use('Agg')
OUT = pathlib.Path(__file__).resolve().parent.parent / 'docs'; OUT.mkdir(exist_ok=True)

def tag(d, at, name, left=False):
    t = elm.Tag(width=max(1.4, 0.17 * len(name) + 0.6)).at(at).label(name, fontsize=10)
    d.add(t.left() if left else t.right())

def IC(**k):
    return elm.Ic(**k).theta(0)

def title(d, x, y, t, sub):
    d.add(elm.Label().at((x, y)).label(t, fontsize=16, halign='left'))
    d.add(elm.Label().at((x, y - 0.8)).label(sub, fontsize=10, halign='left', color='#555'))

def gnd(d, at): d.add(elm.Ground().at(at))

# =================================================================== SAYFA 1 — GÜÇ
def sheet1():
    with schemdraw.Drawing(show=False) as d:
        d.config(fontsize=11, unit=2.5)
        title(d, 0, 9, 'Sayfa 1/4 — Güç kaynağı', '12 V akü → koruma → depo kondansatörü, +5 V (dijital), ±5 V ve 3,3 V (analog)')
        b = d.add(elm.BatteryCell().up().label('BT1\n12 V\n7–9 Ah', loc='bot'))
        gnd(d, b.start)
        d.add(elm.Line().up(1).at(b.end))
        d.add(elm.Switch().right().label('SW1\nAç/Kapa'))
        d.add(elm.Fuse().right().label('F1\n5 A'))
        sd = d.add(elm.Schottky().right().label('D1\nSB560'))
        n12 = d.add(elm.Dot())
        d.add(elm.Line().right(1.5))
        c1t = d.add(elm.Dot())
        d.add(elm.Capacitor(polar=True).down().label('C1\n2200µ\n25 V', loc='bot'))
        gnd(d, d.here)
        d.add(elm.Line().right(2.2).at(c1t.center))
        c2t = d.add(elm.Dot())
        d.add(elm.Capacitor(polar=True).down().label('C2\n2200µ\n25 V', loc='bot'))
        gnd(d, d.here)
        d.add(elm.Line().right(1.5).at(c2t.center))
        tag(d, d.here, '+12V (TX)')
        # +5 V buck modülü
        y = -4.5
        d.add(elm.Line().down(7).at(n12.center))
        j = d.add(elm.Dot())
        d.add(elm.Line().right(1))
        u1 = d.add(IC(pins=[IcPin(name='IN+', side='left'), IcPin(name='IN-', side='left'),
                               IcPin(name='OUT+', side='right'), IcPin(name='OUT-', side='right')],
                          size=(3, 2), pinspacing=1).anchor('IN+').label('U1  MP1584 buck modül (5,0 V)', fontsize=9, loc='top'))
        gnd(d, d.add(elm.Line().down(0.8).at(u1['IN-'])).end)
        d.add(elm.Line().right(2.5).at(u1['OUT+']))
        c3 = d.add(elm.Dot())
        d.add(elm.Capacitor(polar=True).down().label('C3\n470µ', loc='bot')); gnd(d, d.here)
        d.add(elm.Line().right(1.2).at(c3.center)); tag(d, d.here, '+5V (ESP32 VIN, GPS)')
        gnd(d, d.add(elm.Line().down(0.8).at(u1['OUT-'])).end)

        # Analog +5 V: RC filtre + 78L05
        d.add(elm.Line().down(4).at(j.center))
        d.add(elm.Resistor().right().label('R3 47Ω'))
        f1 = d.add(elm.Dot())
        d.add(elm.Capacitor(polar=True).down().label('C4\n100µ', loc='bot')); gnd(d, d.here)
        d.add(elm.Line().right(1).at(f1.center))
        u2 = d.add(IC(pins=[IcPin(name='IN', side='left'), IcPin(name='GND', side='bot'), IcPin(name='OUT', side='right')],
                          size=(2, 1.5)).anchor('IN').label('U2  78L05', fontsize=9, loc='top'))
        gnd(d, d.add(elm.Line().down(0.6).at(u2.GND)).end)
        d.add(elm.Line().right(1).at(u2.OUT))
        a5 = d.add(elm.Dot())
        d.add(elm.Capacitor().down().label('C5\n10µ', loc='bot')); gnd(d, d.here)
        d.add(elm.Line().right(1.5).at(a5.center))
        a5b = d.add(elm.Dot())
        tag(d, d.add(elm.Line().up(1.2).at(a5b.center)).end, '+5VA')

        # -5 V: TC7660S
        d.add(elm.Line().right(1.5).at(a5b.center))
        u3 = d.add(IC(pins=[IcPin(name='V+', side='left', pin='8'), IcPin(name='CAP+', side='top', pin='2'),
                               IcPin(name='CAP-', side='top', pin='4'), IcPin(name='GND', side='bot', pin='3'),
                               IcPin(name='VOUT', side='right', pin='5')],
                          size=(3, 2)).anchor('V+').label('U3  TC7660S', fontsize=9, loc='bot'))
        d.add(elm.Capacitor(polar=True).at(u3['CAP+']).to(u3['CAP-']).label('C6 10µ', loc='top'))
        gnd(d, d.add(elm.Line().down(0.6).at(u3.GND)).end)
        d.add(elm.Resistor().right().at(u3.VOUT).label('R4 10Ω'))
        m5 = d.add(elm.Dot())
        d.add(elm.Capacitor(polar=True).down().label('C7\n100µ\n(+ uç GND)', loc='bot')); gnd(d, d.here)
        d.add(elm.Line().right(1.2).at(m5.center)); tag(d, d.here, '−5VA')

        # 3,3 V analog: MCP1700
        d.add(elm.Line().down(5.5).at(a5b.center))
        d.add(elm.Line().right(1))
        u4 = d.add(IC(pins=[IcPin(name='VIN', side='left'), IcPin(name='GND', side='bot'), IcPin(name='VOUT', side='right')],
                          size=(2.4, 1.5)).anchor('VIN').label('U4  MCP1700-3302', fontsize=9, loc='top'))
        gnd(d, d.add(elm.Line().down(0.6).at(u4.GND)).end)
        d.add(elm.Line().right(1).at(u4.VOUT))
        a3 = d.add(elm.Dot())
        d.add(elm.Capacitor().down().label('C8\n1µ', loc='bot')); gnd(d, d.here)
        d.add(elm.Line().right(1.2).at(a3.center)); tag(d, d.here, '+3V3A (ADS1115)')

        d.add(elm.Label().at((0, -20)).label(
            'Notlar: C1–C2 MOSFET kaynağına en yakın yere; ağır akım yolu (BT1→C1/C2→Q1→bobin→GND) kalın bakır (≥3 mm).\n'
            'Analog ve güç toprakları yalnızca C1 eksi ucunda birleşir (yıldız toprak). TC7660S girişine 10µ + 100n koyun.',
            fontsize=9, halign='left'))
        d.save(str(OUT / 'sema_1.png'), dpi=130)
        d.save(str(OUT / 'sema_1.pdf'))

# =================================================================== SAYFA 2 — VERİCİ + ÖN YÜKSELTEÇ
def sheet2():
    with schemdraw.Drawing(show=False) as d:
        d.config(fontsize=11, unit=2.5)
        title(d, -3, 13, 'Sayfa 2/4 — Verici (TX) ve ön yükselteç',
              "P-kanal MOSFET üst tarafta: bobin GND'ye bağlı, geri tepme sinyali 0 V referanslı")
        # Kapı sürücü
        tag(d, (-1, 6), 'TX_GATE (GPIO25)', left=True)
        d.add(elm.Line().at((-1, 6)).to((1.5, 6)))
        u5 = d.add(IC(pins=[IcPin(name='IN', side='left', pin='2'), IcPin(name='VDD', side='top', pin='1,8'),
                            IcPin(name='GND', side='bot', pin='4,5'), IcPin(name='OUT', side='right', pin='6,7')],
                      size=(2.6, 2)).at((1.5, 6)).anchor('IN').label('U5  TC4429 (evirici)', fontsize=9, loc='bot'))
        d.add(elm.Dot().at((0.4, 6)))
        d.add(elm.Resistor().down().at((0.4, 6)).label('R5\n10k', loc='bot')); gnd(d, d.here)
        gnd(d, d.add(elm.Line().down(0.5).at(u5.GND)).end)
        tag(d, d.add(elm.Line().up(0.8).at(u5.VDD)).end, '+12V')
        d.add(elm.Resistor().right().at(u5.OUT).label('R6 10Ω'))
        g = d.add(elm.Dot())
        G = g.center
        q1 = d.add(elm.PFet(bulk=False).right().reverse().anchor('gate').at(G)
                   )
        S, D = q1.source, q1.drain
        d.add(elm.Label().at((S[0] + 0.4, S[1] - 0.75)).label('Q1 IRF9640\n−200 V / 11 A\nsoğutuculu', fontsize=10, halign='left'))
        top = S[1] + 1.2
        d.add(elm.Line().at(G).to((G[0], top)))
        d.add(elm.Resistor().at((G[0], top)).to((S[0], top)).label('R7 1k', loc='top', fontsize=9))
        d.add(elm.Line().at(S).to((S[0], top)))
        d.add(elm.Dot().at((S[0], top)))
        d.add(elm.Line().at((S[0], top)).up(0.8)); tag(d, d.here, '+12V (TX)')
        # Drain / bobin
        N = (D[0], D[1] - 1.2)
        d.add(elm.Line().at(D).to(N))
        d.add(elm.Dot().at(N).label('COIL_HOT', loc='left', fontsize=9, ofst=0.2))
        d.add(elm.Line().at(N).right(3)); rdn = d.here; d.add(elm.Dot())
        d.add(elm.Resistor().down().at(rdn).label('RD 820Ω 1W\n(sönüm)', loc='bot')); gnd(d, d.here)
        d.add(elm.Line().at(rdn).right(3)); cn = d.here
        d.add(elm.Inductor2(loops=4).down().at(cn).label('L1 BOBİN\nJ1 pin1–pin2\n280–330 µH', loc='bot')); gnd(d, d.here)
        # Ön yükselteç
        P = (N[0], N[1] - 6)
        d.add(elm.Line().at(N).to(P))
        d.add(elm.Resistor().right().at(P).label('R8 1k'))
        c1 = d.here; d.add(elm.Dot())
        d.add(elm.Diode().down().at(c1).label('D2\n1N4148', loc='bot')); gnd(d, d.here)
        d.add(elm.Line().right(1.6).at(c1)); c2 = d.here; d.add(elm.Dot())
        d.add(elm.Diode().down().reverse().at(c2).label('D3\n1N4148', loc='bot')); gnd(d, d.here)
        d.add(elm.Line().right(3).at(c2))
        op = d.add(elm.Opamp(leads=True).flip().anchor('in2').label('U6\nNE5534', loc='center', ofst=(-0.3, 0), fontsize=9))
        for pin, name in ((op.vd, '+5VA'), (op.vs, '−5VA')):
            dy = 0.6 if pin[1] > op.out[1] else -0.6
            d.add(elm.Line().at(pin).to((pin[0], pin[1] + dy))); tag(d, d.here, name)
        F = (op.in1[0] - 0.8, op.in1[1])
        d.add(elm.Line().at(op.in1).to(F))
        F2 = (F[0], F[1] - 2.6)
        d.add(elm.Line().at(F).to(F2)); d.add(elm.Dot().at(F2))
        d.add(elm.Resistor().down().at(F2).label('R10\n1k', loc='bot')); gnd(d, d.here)
        OX = op.out[0] + 0.8
        d.add(elm.Resistor().at(F2).to((OX, F2[1])).label('R9 47k (kazanç ×48)', loc='bot', fontsize=9))
        d.add(elm.Line().at((OX, F2[1])).to((OX, op.out[1])))
        d.add(elm.Line().at(op.out).to((OX, op.out[1]))); d.add(elm.Dot().at((OX, op.out[1])))
        d.add(elm.Line().at((OX, op.out[1])).right(1)); tag(d, d.here, 'PREAMP_OUT')
        d.add(elm.Label().at((-3, P[1] - 6)).label(
            'GPIO25 = 1  →  TC4429 çıkışı 0 V  →  Vgs = −12 V  →  Q1 iletimde (darbe).  R7: kapı-kaynak boşaltma.\n'
            'TX kapanınca COIL_HOT negatife (≈ −200 V) fırlar, RD ile sönümlenir. D2/D3 ön yükselteci ±0,7 V\'a kırpar.\n'
            'RD osiloskopta salınımsız en hızlı sönüme göre 600–1000 Ω arasında ayarlanır (bkz. BOBIN.md).\n'
            'U6 dekuplaj: her besleme pininde 100n + 10µ. R8 ve D2/D3 U6 girişine 1 cm içinde.',
            fontsize=9, halign='left'))
        d.save(str(OUT / 'sema_2.png'), dpi=130)
        d.save(str(OUT / 'sema_2.pdf'))

# =================================================================== SAYFA 3 — ÖRNEKLEME + ENTEGRATÖR + ADC
def integrator(d, x, y, sw, name, ctl, ain):
    tag(d, (x - 3.4, y), 'PREAMP_OUT', left=True)
    d.add(elm.Line().right(0.6).at((x - 3.4, y)))
    s = d.add(elm.Switch().right().label(f'{sw}\nDG442', loc='top'))
    d.add(elm.Label().at((s.center[0], s.center[1] - 0.9)).label(f'kontrol: {ctl}', fontsize=9))
    d.add(elm.Resistor().right().label('10k'))
    n = d.add(elm.Dot())
    op = d.add(elm.Opamp(leads=True).anchor('in1').label(name, loc='center', ofst=(0.6, 0), fontsize=9))
    gnd(d, d.add(elm.Line().down(0.5).at(op.in2)).end)
    d.add(elm.Line().up(0.4).at(op.vd)); tag(d, d.here, '+5VA')
    d.add(elm.Line().down(0.4).at(op.vs)); tag(d, d.here, '−5VA')
    d.add(elm.Line().up(2).at(n.center))
    t = d.add(elm.Dot())
    d.add(elm.Capacitor().right().label('1µ film').tox(op.out[0] + 0.6))
    d.add(elm.Line().toy(op.out[1]))
    o = d.add(elm.Dot())
    d.add(elm.Line().up(1.3).at(t.center))
    d.add(elm.Resistor().right().label('1M (sızıntı)').tox(op.out[0] + 0.6))
    d.add(elm.Line().toy(op.out[1] + 2))
    d.add(elm.Line().left(0.6).at(o.center).to(op.out))
    d.add(elm.Resistor().right().at(o.center).label('10k'))
    m = d.add(elm.Dot())
    d.add(elm.Resistor().up().label('10k', loc='bot')); tag(d, d.here, '+3V3A')
    d.add(elm.Capacitor().down().at(m.center).label('100n', loc='bot')); gnd(d, d.here)
    d.add(elm.Line().right(1.2).at(m.center)); tag(d, d.here, ain)

def sheet3():
    with schemdraw.Drawing(show=False) as d:
        d.config(fontsize=11, unit=2.2)
        title(d, -4, 6, 'Sayfa 3/4 — Örnekleme kapıları, entegratörler, ADS1115',
              'İki kanal: hedef (erken) ve referans (geç) örnek. Çıkış = 1,65 V + Vint/2 → ADS1115 0…3,3 V aralığında')
        integrator(d, 0, 0, 'S1', 'U8A TL072', 'S_MAIN (GPIO26)', 'AIN0')
        integrator(d, 0, -9, 'S2', 'U8B TL072', 'S_REF (GPIO27)', 'AIN1')
        # DG442 besleme notu
        d.add(elm.Label().at((-4, -15.5)).label(
            'U7 DG442: V+ = +5VA, V− = −5VA, VL = +5VA, GND. IN1 = S_MAIN, IN2 = S_REF (TTL uyumlu, 3,3 V lojik yeter). S3/S4 boşta: IN3/IN4 → GND.',
            fontsize=9, halign='left'))
        # ADS1115
        ads = d.add(IC(pins=[IcPin(name='AIN3', side='left'), IcPin(name='AIN2', side='left'),
                                IcPin(name='AIN1', side='left'), IcPin(name='AIN0', side='left'),
                                IcPin(name='VDD', side='top'), IcPin(name='GND', side='bot'),
                                IcPin(name='ADDR', side='bot'),
                                IcPin(name='ALRT', side='right'), IcPin(name='SCL', side='right'), IcPin(name='SDA', side='right')],
                         size=(5.2, 4.5), pinspacing=1).at((19, -1)).anchor('AIN0').label('U9\nADS1115\n16 bit\nI²C 0x48', loc='center', fontsize=10))
        tag(d, d.add(elm.Line().left(0.8).at(ads.AIN0)).end, 'AIN0', left=True)
        tag(d, d.add(elm.Line().left(0.8).at(ads.AIN1)).end, 'AIN1', left=True)
        gnd(d, d.add(elm.Line().left(0.8).at(ads.AIN2)).end)
        gnd(d, d.add(elm.Line().left(0.8).at(ads.AIN3)).end)
        tag(d, d.add(elm.Line().up(0.6).at(ads.VDD)).end, '+3V3A')
        gnd(d, d.add(elm.Line().down(0.4).at(ads.GND)).end)
        gnd(d, d.add(elm.Line().down(0.4).at(ads.ADDR)).end)
        tag(d, d.add(elm.Line().right(0.8).at(ads.SDA)).end, 'SDA')
        tag(d, d.add(elm.Line().right(0.8).at(ads.SCL)).end, 'SCL')
        d.add(elm.Line().right(0.6).at(ads.ALRT)); d.add(elm.Label().label('boş', loc='right', fontsize=9))
        d.add(elm.Label().at((17, -8)).label('SDA/SCL 4,7k pull-up → ESP32 3V3\nVDD yanında 100n + 10µ\nAIN girişlerinde BAT54S kırpıcı (opsiyon)', fontsize=9, halign='left'))
        d.save(str(OUT / 'sema_3.png'), dpi=130)
        d.save(str(OUT / 'sema_3.pdf'))

# =================================================================== SAYFA 4 — ESP32 + GPS + ÇEVRE
def sheet4():
    with schemdraw.Drawing(show=False) as d:
        d.config(fontsize=11, unit=2.2)
        title(d, -12, 9, 'Sayfa 4/4 — ESP32, GPS alıcısı, bobin soketi, ses, tuşlar',
              'ESP32 DevKit V1 (38 pin). Bluetooth LE ve Wi-Fi modülün içindedir. Aynı etiketli uçlar birbirine bağlıdır.')
        L = [('GND', None), ('VIN', '+5V'), ('GPIO33', 'BTN_SENS'), ('GPIO32', 'BTN_ZERO'), ('GPIO35', 'BAT_SENSE'),
             ('GPIO34', 'COIL_ID'), ('GPIO27', 'S_REF'), ('GPIO26', 'S_MAIN'), ('GPIO25', 'TX_GATE')]
        R = [('3V3', '3V3'), ('GPIO2', 'LED (kart üstü)'), ('GPIO18', 'BUZ'), ('GPIO17', 'GPS_RX'), ('GPIO16', 'GPS_TX'),
             ('GPIO22', 'SCL'), ('GPIO21', 'SDA')]
        esp = d.add(IC(pins=[IcPin(name=n, side='left') for n, _ in reversed(L)] + [IcPin(name=n, side='right') for n, _ in reversed(R)],
                       size=(4, 10), pinspacing=1).at((0, -6)).label('U10  ESP32 DevKit V1', loc='top', fontsize=12))
        for n, net in L:
            e = d.add(elm.Line().left(1.2).at(esp[n])).end
            gnd(d, e) if net is None else tag(d, e, net, left=True)
        for n, net in R:
            tag(d, d.add(elm.Line().right(1.2).at(esp[n])).end, net)

        # --- GPS alıcısı (sağ üst)
        gps = d.add(IC(pins=[IcPin(name='TX', side='left'), IcPin(name='RX', side='left'),
                             IcPin(name='VCC', side='top'), IcPin(name='GND', side='bot'), IcPin(name='ANT', side='right')],
                       size=(3.6, 2.4), pinspacing=1).at((14, 2)).anchor('TX')
                  .label('U11 GPS alıcısı  u-blox NEO-M8N\n(GY-NEO6MV2 / BN-220 de olur)', loc='bot', fontsize=9))
        tag(d, d.add(elm.Line().left(1).at(gps.TX)).end, 'GPS_TX', left=True)
        tag(d, d.add(elm.Line().left(1).at(gps.RX)).end, 'GPS_RX', left=True)
        tag(d, d.add(elm.Line().up(0.6).at(gps.VCC)).end, '+5V')
        gnd(d, d.add(elm.Line().down(0.4).at(gps.GND)).end)
        d.add(elm.Line().right(0.8).at(gps.ANT)); d.add(elm.Antenna().up().label('Aktif seramik anten\n25×25 mm (kutunun üstüne)', loc='right', fontsize=9))

        # --- Ses (sağ orta)
        tag(d, (11, -6), 'BUZ', left=True)
        d.add(elm.Line().at((11, -6)).right(0.5))
        d.add(elm.Resistor().right().label('R12 1k'))
        q = d.add(elm.BjtNpn(circle=True).anchor('base').right().label('Q2 BC547', loc='right', fontsize=9))
        gnd(d, q.emitter)
        d.add(elm.Resistor().up().at(q.collector).label('R13 100Ω', loc='bot', fontsize=9))
        sp = d.add(elm.Speaker().up().anchor('in1').label('BZ1 piezo / 3,5 mm kulaklık', loc='right', fontsize=9))
        d.add(elm.Line().right(1.2).at(sp.in2)); tag(d, d.here, '+5V')

        # --- Bobin kimliği (sol alt)
        X0, Y0 = -12, -14
        tag(d, (X0, Y0 + 3), '3V3', left=True)
        d.add(elm.Resistor().down().at((X0, Y0 + 3)).label('R11 10k %1', loc='bot'))
        d.add(elm.Dot()); k = d.here
        d.add(elm.Capacitor().down().at(k).label('C10 100n', loc='bot')); gnd(d, d.here)
        d.add(elm.Line().right(1.5).at(k)); tag(d, d.here, 'COIL_ID')

        # --- Akü ölçümü
        X1 = -4
        tag(d, (X1, Y0 + 3), '+12V', left=True)
        d.add(elm.Resistor().down().at((X1, Y0 + 3)).label('R1 100k', loc='bot'))
        d.add(elm.Dot()); bnode = d.here
        d.add(elm.Resistor().down().at(bnode).label('R2 22k', loc='bot')); gnd(d, d.here)
        d.add(elm.Line().right(2).at(bnode)); bn2 = d.here; d.add(elm.Dot())
        d.add(elm.Capacitor().down().at(bn2).label('C11 100n', loc='bot')); gnd(d, d.here)
        d.add(elm.Line().right(1).at(bn2)); tag(d, d.here, 'BAT_SENSE')

        # --- Tuşlar
        for i, (net, nm) in enumerate((('BTN_ZERO', 'SW2 Sıfırla (uzun: zemin dengesi)'), ('BTN_SENS', 'SW3 Hassasiyet'))):
            y = Y0 - 6 - i * 2.2
            tag(d, (-12, y), net, left=True)
            d.add(elm.Button().right().at((-12, y)).label(nm, fontsize=9, loc='top'))
            gnd(d, d.here)

        # --- Bobin soketi
        J = d.add(IC(pins=[IcPin(name='P4', side='right', pin='4'), IcPin(name='P3', side='right', pin='3'),
                           IcPin(name='P2', side='right', pin='2'), IcPin(name='P1', side='right', pin='1')],
                     size=(2.4, 4), pinspacing=1).at((9, -14)).label('J1 GX16-4\nbobin soketi', loc='center', fontsize=9))
        tag(d, d.add(elm.Line().right(1).at(J.P1)).end, 'COIL_HOT (bobin ucu A)')
        gnd(d, d.add(elm.Line().right(1).at(J.P2)).end)
        tag(d, d.add(elm.Line().right(1).at(J.P3)).end, 'COIL_ID')
        d.add(elm.Line().right(1).at(J.P4)); d.add(elm.Label().label('GND + ekran', loc='right', fontsize=9))
        d.add(elm.Label().at((6, -21)).label('Bobin fişinin içinde pin3–pin4 arasına kimlik direnci:\n'
                                             '30cm 1k · 40cm 2,2k · 50cm 3,3k · 60cm 4,7k · 70cm 6,8k · 1m 10k · 2,5m 15k · 5m 22k',
                                             fontsize=9, halign='left'))
        d.add(elm.Label().at((-12, -26)).label('SDA/SCL: 4,7k pull-up → 3V3 (ESP).  GPS 9600 baud NMEA.  ESP32 VIN = +5V (MP1584).',
                                               fontsize=9, halign='left'))
        d.save(str(OUT / 'sema_4.png'), dpi=130)
        d.save(str(OUT / 'sema_4.pdf'))

if __name__ == '__main__':
    for f in (sheet1, sheet2, sheet3, sheet4):
        try: f(); print('ok', f.__name__)
        except Exception as e:
            import traceback; traceback.print_exc()
