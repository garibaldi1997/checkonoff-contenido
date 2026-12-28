"""Las veinte personas (inventadas; cuerpos parametricos, nadie real) y como camina cada una."""
from gente import *
OL, OC, GR, CA, AZ = (.17, .20, .11), (.36, .22, .07), (.17, .17, .15), (.24, .15, .08), (.11, .14, .15); P1, P2, P3 = (.09, .10, .11), (.14, .13, .10), (.07, .07, .06)
#        sexo edad musc peso alto ropa pelo carga colores clip vel
R = [(1, .25, .1, .05, 0.07, 'chamarra', 'corto', ('mochila',), (OL, P1), '82_08', 1.),
     (0, .3, 0, .05, 0.1, 'abrigo', 'cola', ('cafe.R', 'cruzada'), (CA, P3), '137_29', 1.),
     (1, .55, .2, .85, 0.01, 'camisa', 'gorra', ('lonchera.L',), (GR, P1), '113_25', 1.),
     (0, .75, 0, .55, 0.08, 'sueter', 'chongo', ('cruzada',), (OC, P3), '111_34', 1.),
     (1, .05, -.4, -.6, 0.24, 'gorro', 'chino', ('mochila3',), (AZ, P2), '142_13', 1.05),
     (1, .4, .6, .25, 0.17, 'chaleco', 'casco', (), (OC, P1), '69_01', 1.),
     (0, .1, 0, -.35, 0.15, 'chamarra', 'largo', ('mochila2',), (GR, P1), '07_04', 1.),
     (1, .85, -.1, .4, 0.01, 'sueter', 'gorra', ('termo.L',), (OL, P2), '16_15', .95),
     (0, .35, .2, .8, 0.08, 'chamarra', 'cola', ('lonchera.R',), (OC, P1), '104_19', .9),
     (1, .2, .3, -.1, 0.12, 'gorro', 'copete', ('cruzada',), (GR, P3), '82_11', 1.1),
     (0, .5, 0, .2, 0.13, 'abrigo', 'largo', (), (OL, P1), '113_25', .95),
     (1, .3, 0, .55, 0.1, 'chamarra', 'casco', ('mochila2',), (AZ, P1), '91_12', .95),
     (1, .6, -.2, -.3, 0.02, 'camisa', 'corto', ('cafe.R',), (OC, P2), '07_04', 1.05),
     (0, .15, .1, -.1, 0.24, 'gorro', 'chongo', ('mochila3',), (AZ, P3), '142_13', 1.),
     (1, .45, .5, .6, 0.23, 'chaleco', 'gorra', (), (OL, P1), '69_01', 1.05),
     (0, .6, -.1, .35, 0.06, 'chamarra', 'chino', ('cruzada',), (CA, P2), '111_34', 1.05),
     (1, .1, 0, -.2, 0.04, 'sueter', 'copete', ('mochila',), (GR, P1), '82_08', 1.05),
     (0, .4, 0, .0, 0.17, 'camisa', 'cola', ('termo.L',), (OL, P3), '104_19', .95),
     (1, .7, .1, .7, 0.1, 'abrigo', 'corto', (), (GR, P3), '16_15', 1.),
     (1, .2, .2, .1, 0.03, 'chamarra', 'gorra', ('mochila3',), (CA, P1), '82_11', 1.)]
VELM = {}
def persona(i, **k):
    s, e, m, p, a, ro, pe, ca, co, cl, v = R[i]; ca = k.pop('carga', ca); q = Persona(s, e, m, p, a, ro, pe, ca, co, sem=i + 1, **k); q.i = i; q.clip = cl; q.v0 = v; return q
def taza(l='R', w=1.): # antebrazo al frente con el vaso
    return brazo(l, (.18, -.95, .12), (-.12, .12, .95), w, giro=-1.35)
def camina(i, x0, z0, rumbo=180., fase=0., capas=(), vel=1., reps=9, clip_=None, **k):
    q = persona(i, **k); cp = list(capas)
    if any(c.startswith('cafe') for c in R[i][7]) and not k.get('carga') == (): cp = [taza()] + cp
    return q.anima(clip_ or q.clip, x0, z0, rumbo, ciclo=True, reps=reps, vel=q.v0 * vel, fase=fase, capas=cp)
def parado(i, x0, z0, rumbo, clip_='77_02', a=0, b=None, fase=0., capas=(), vel=1., **k):
    q = persona(i, **k); cp = list(capas)
    if any(c.startswith('cafe') for c in R[i][7]) and not k.get('carga') == (): cp = [taza()] + cp
    return q.anima(clip_, x0, z0, rumbo, a=a, b=b, vel=vel, fase=fase, capas=cp)
