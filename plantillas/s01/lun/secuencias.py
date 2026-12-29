# Se ejecuta dentro de escena.py: decide que hay en cada cuadro y lo dibuja. Tiempo local de cada secuencia en cuadros a 30 por segundo.
FPS = 30; q = K.get('seq'); hay = K.get('hay', ''); d0, d1 = int(K.get('desde', 0)), int(K.get('hasta', 0))
def mece(c, b, a, de=0): G[(c, b)].rotation_euler = (0, a, 0)  # gira en el plano del muro, colgado de la barra
def cae(o, t, t0, alt=.95, g=9.8):
    """t0 = momento en que toca; cae con gravedad y rebota una vez, chiquito"""
    s = t - t0; z = o['z']
    if s < 0: h = .5 * g * s * s; o.location[2] = z + h; return h < alt
    T = .15; r = .022; u = s / T; o.location[2] = z + (4 * r * u * (1 - u) if u < 1 else 0) - .010 * math.exp(-s / .10) * math.sin(min(s / .10, math.pi)); return True
def golpe_(t, t0, a, f=1.25, tau=.55): s = t - t0; return 0 if s < 0 else a * math.sin(2 * math.pi * f * s) * math.exp(-s / tau)
for i in range(5): mete(i, str(i) in hay)
if K.get('eti', '0') == '1': pon_etiqueta()
if K.get('sin4', '0') == '1': [setattr(o, 'hide_render', True) for o in MA[4].children_recursive]
if q == 'toma' or K.get('mano'):  # el brazo del dueño: cuerpo MakeHuman (CC0), piel y camisa
    sys.path.insert(0, str(AQ.parents[1] / 's53b/mie')); from gente import Persona, brazo, CLAVES
    PE = Persona(1, .62, .1, .45, .10, 'camisa', 'corto', (), sem=2); PE.dedo = {'L': .95, 'R': .5}
    PE.anima('77_02', 0, 0, 90, vel=.8, fase=10, capas=[brazo('L', lambda t: (.95, -.26, .20), lambda t: (.95, .02, .30), 1.)]); cam_ = mat('camisa', (.90, .88, .82), .9, grano=260, gf=.25); piel = mat('piel', (.50, .27, .165), .48, sss=.12, grano=330, gf=.10); pant = mat('pant', (.10, .12, .15), .9); pelo = mat('pelo', (.05, .04, .035), .7)
    npiel, F_ = PE.tramo[0][1], PE.F; po_ = PE.cuadro(0.); Bp = np.c_[po_[:, 0], -po_[:, 2], po_[:, 1]]; ob = malla('dueno', Bp, F_, piel); ob.data.materials.append(cam_); ob.data.materials.append(pant); ob.data.materials.append(pelo); tr = PE.tramo; ti_ = np.searchsorted([b for _, b in tr], F_[:, 0], side='right'); ob.data.polygons.foreach_set('material_index', np.where(ti_ == 0, 0, np.where(ti_ == len(tr) - 1, 3, np.where(np.isin(ti_, (1, 2, 3, 4, 5)), 2, 1))).astype(np.int32)); x = ob.modifiers.new('s', 'SUBSURF'); x.levels = 0; x.render_levels = 1
    ix = PE.ix; pinza = lambda: (PE.X[ix['finger2-2.L']] + PE.X[ix['finger1-3.L']]) / 2
    def dueno(t, x, z, y=-.12):
        P_ = PE.cuadro(t); g_ = pinza(); Q_ = np.c_[P_[:, 0] - g_[0] + x, -(P_[:, 2] - g_[2]) + y, P_[:, 1] - g_[1] + z]; Q_[:, 2] = np.maximum(Q_[:, 2], .80); ob.data.vertices.foreach_set('co', Q_.astype(np.float32).ravel()); ob.data.update()
    dueno(0., float(K.get('mx', .25)), B2 + COLG - .012)
if not q: pinta(TOMA + K.get('suf', '')); raise SystemExit
for n in range(d0, d1):
    t = n / FPS
    if q in ('p0', 'p1', 'p2', 'p3', 'p4'):  # un permiso cae en su bolsa; t0 = 0.40 s
        i = int(q[1]); mete(i, cae(OBJ[i], t, .40)); c, b = PUESTOS[i]; mece(c, b, golpe_(t, .40, (.030, -.028, .022, .022, -.020)[i], 1.25, (.36, .36, .18, .2, .2)[i])); 
        if i > 2: OBJ[i].rotation_euler[1] = (.10, -.13)[i - 3] + .5 * max(0, .40 - t) * math.sin(t * 16) * 2
    if q == 'rueda':  # el rodillo se va solo un poco y se detiene
        u = min(max(t / 1.05, 0), 1); s = .115 * (1 - (1 - u) ** 2.2); rod.location = (RX0 + .02 * u, RY0 - .055 + s, Z + .031); rod.rotation_euler = (0, 0, .05 * u); giro.rotation_euler = (0, 0, -s / .031)
    if q == 'gancho':  # el gancho vacio se mece
        s_ = t; mece(2, 1, .45 * math.sin(2 * math.pi * 1.49 * s_) * math.exp(-s_ / .75))
    if q == 'etiqueta': u = t - .23; eti.location = (0, 0, max(0, .5 * 26 * u * u) if u < 0 else .012 * math.sin(math.pi * min(u / .12, 1))); mece(2, 1, 0 if u < 0 else .055 * math.sin(2 * math.pi * 1.05 * u) * math.exp(-u / .30))
    if q == 'toma':  # entra la mano (0-.45 s), toma la cinta, la levanta (.62-.80) y se la lleva a la derecha
        sv = lambda a, b: (lambda u: u * u * (3 - 2 * u))(min(max((t - a) / (b - a), 0), 1)); lle = sv(-.05, .45); al = sv(.60, .80); fu_ = max(t - .78, 0); dx = 2.1 * fu_ ** 1.75
        hx, hz = .25 + 1.05 * (1 - lle) + dx, B2 + COLG - .014 - .05 * (1 - lle) + .085 * al - .10 * min(fu_ / .5, 1); PE.dedo['L'] = .30 + .72 * sv(.42, .60); dueno(t, hx, hz, -.128 - .03 * al)
        m = MA[4]; m.location = (hx - .25 if t > .60 else 0, -.03 * al, hz - (B2 + COLG - .014) if t > .60 else 0); m.rotation_euler = (0, .16 * sv(.80, 1.1) + .015 * math.sin(max(t - .5, 0) * 14) * al, 0)
        s_ = t - .76; mece(2, 1, 0 if s_ < 0 else .45 * math.sin(2 * math.pi * 1.49 * s_) * math.exp(-s_ / .75))
    if n == d0 or True: pinta(f'{TOMA}-{q}-{n:03d}')
