"""The measured roof, house metres. Facets as height functions of plan position; shared by shell.py (geometry) and shell_tex.py (textures)."""
import numpy as np
# mean sheet surface of every slope: z = f(x, y)
def zS(x, y): return 7.27 + y * (.975 - .00178 * x)
def zN(x, y): return 7.249 - .0064 * (x + 6) - .9595 * y
def zWW(x, y): return 1.0143 * x - .0015 * y + 4.185        # wing, west slope
def zWE(x, y): return -1.0213 * x + .0067 * y + 7.859       # wing, east slope
def zAW(x, y): return 1.0075 * x - .0315 * y + 10.165       # dormer A (west), west slope
def zAE(x, y): return -.9957 * x + .0188 * y + 3.738
def zBW(x, y): return 1.0002 * x - .0212 * y + 4.025        # dormer B (east)
def zBE(x, y): return -1.0154 * x + .0111 * y + 9.923
# corners of the sheets (x, y)
RW, RE = (-9.0, .03), (8.99, -.05)                          # main ridge ends
SW, SE = (-7.457, -6.253), (7.04, -6.311)                   # front eave
NW, NE = (-6.966, 6.297), (6.60, 6.40)                      # back eave
WN = (1.844, 11.59); WWN, WEN = (-2.977, 9.785), (6.625, 9.782)   # wing: ridge north end, eave corners
A, AW, AE = (-3.42, -6.70), (-6.296, -5.17), (-.444, -5.245)      # dormer A: front of ridge, front ends of its eaves
B, BW, BE = (2.775, -6.73), (-.12, -5.223), (5.733, -5.28)
def ridge(f, g, y):
    """x where two west/east slopes meet at a given y"""
    a, b = f(np.zeros_like(y), y), g(np.zeros_like(y), y); return (b - a) / ((f(1, 0.) - f(0, 0.)) - (g(1, 0.) - g(0, 0.)))
def inside(poly, x, y):
    r = np.zeros(x.shape, bool); n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]; c = (y0 > y) != (y1 > y)
        with np.errstate(all='ignore'): r ^= c & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r
def facets():
    """name -> (height function, plan outline before trimming by the others)"""
    ra0, ra1 = float(ridge(zAW, zAE, np.array(A[1]))), float(ridge(zAW, zAE, np.array(0.))); rb0, rb1 = float(ridge(zBW, zBE, np.array(B[1]))), float(ridge(zBW, zBE, np.array(0.))); rw0, rw1 = float(ridge(zWW, zWE, np.array(WN[1]))), float(ridge(zWW, zWE, np.array(0.)))
    return dict(S=(zS, [RW, SW, SE, RE]), N=(zN, [RE, NE, NW, RW]), WW=(zWW, [(rw1, 0), (rw0, WN[1]), WWN, (WWN[0] - .0, 0)]), WE=(zWE, [(rw1, 0), (WEN[0], 0), WEN, (rw0, WN[1])]),
        AW=(zAW, [(ra0, A[1]), (ra1, 0), (AW[0] + .02, 0), AW]), AE=(zAE, [(ra0, A[1]), AE, (AE[0], 0), (ra1, 0)]), BW=(zBW, [(rb0, B[1]), (rb1, 0), (BW[0], 0), BW]), BE=(zBE, [(rb0, B[1]), BE, (BE[0], 0), (rb1, 0)]))
def top(x, y):
    """highest facet at plan positions: (z, index of facet or -1)"""
    z = np.full(x.shape, -99.); k = np.full(x.shape, -1)
    for i, (n, (f, p)) in enumerate(facets().items()):
        h = np.where(inside(p, x, y), f(x, y), -99.); m = h > z; z[m] = h[m]; k[m] = i
    return z, k
NAMES = list(facets())
