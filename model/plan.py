"""The measured plan. Metres. Walls are given in the WALL FRAME (x east, y north, turned 1.8 degrees; kit3d.wf() converts). Roof points are in the HOUSE FRAME.
Measured from 80 drone photos (fits are flat to 6-26 mm); openings read off flattened photos, +-5 cm. 'guess' marks what no photo shows."""
# levels (z)
RIDGE = 7.24; LOFT = 1.90; FIRST = -1.10; COURT = -1.43; LANDING_E = -2.13; GROUND = -4.55   # finished floors; GROUND: check against the sill (-4.50) and the deck
CEIL1 = 1.70; SLAB1 = (-1.40, -1.10)   # first-floor ceiling; edge of the white balcony slab
# outer faces of the walls
XW, XE = -7.13, 7.38; YS1 = -3.95; YSG = -4.17; YN = 5.20; GROUND_BACK = .68   # first-floor front, ground-floor front, back wall, and where the ground-floor rooms end (behind that is the hillside)
WALL, THIN = .23, .15
BALCONY = dict(x=(-7.55, 7.25), y=(-5.15, YS1), rail=-.10)    # timber handrail top
FINS = [(-2.82, -2.08), (1.88, 2.58), (-7.25, -6.78), (6.82, 7.38)]     # white wall ends seen from the front, first floor
PART1 = (-2.45, 2.23)                                          # first-floor walls between bedroom two | living | bedroom one (centre lines)
# openings: (from, to, bottom, top, frame positions). South openings along x, west and east along y
SOUTH1 = dict(bed2=(-6.78, -2.82, FIRST, 1.25, (-5.93, -5.18, -4.18, -3.43)), living=(-2.08, 1.88, FIRST, 1.25, 'six folding leaves, photo 06827-like doors, 06521'), bed1=(2.58, 6.82, FIRST, 1.25, (3.38, 4.18, 5.08, 5.98)))
SOUTHG = dict(bed3=(-6.87, -2.57, -4.45, -2.15, (-6.02, -5.22, -4.27, -3.42)), sunken=(-2.22, 1.75, GROUND, -2.45, 'folding timber doors, 06827 and 06492'), bed4=(2.53, 6.63, -4.50, -2.20, (3.38, 4.18, 4.98, 5.78)))
WEST1 = dict(bunk=(2.08, 4.83, -.70, 1.05, 'three parts: 4.83-4.13 and 2.73-2.08 from z 0.0 up, 4.13-2.73 from z -0.70 up with a deep sill'), bath=(.75, 1.75, .0, .95, 'patterned dark green glass, behind the steel stairs'), bed2=(-3.87, -.32, -1.0, .90, (-1.17, -2.12, -2.97, 'level bar at z -0.30')))
WESTG = dict(bath3=(-1.07, .28, -3.35, -2.45, ()), bed3=(-3.82, -1.37, -4.3, -2.45, ()))
EAST1 = dict(bed1=(-3.67, .58, -.85, 1.50, (-2.87, -1.62, -.67, 'level bar at z -0.05')), bath1=(2.38, 3.33, 0, 1.50, ()))
EASTG = dict(bed4=(-3.62, -1.22, -3.95, -1.80, (-2.9, -2.0)), bath4=(-.72, .58, -3.0, -1.75, ()))
# roof, house frame
ROOF = dict(ridge=((-8.99, 0, 7.25), (8.99, 0, 7.23)), front_eave=((-7.45, -6.22, 1.05), (7.0, -6.23, 1.07)), back_eave_west=(-7.24, 6.29, 1.25), pitch=44.0,
  dormers=[dict(front=(-3.45, -6.61, 6.95), back=(-3.28, -.2, 7.0), west=(-6.28, -5.3, 3.95), east=(-.45, -5.3, 3.97)), dict(front=(2.81, -6.63, 6.93), back=(2.93, -.2, 6.95), west=(-.05, -5.3, 3.97), east=(5.74, -5.3, 3.98))],
  dormer_fronts='glass and railing at y = -5.2, x -5.6..-1.1 and 0.6..5.05, railing top z 3.05, bottom z 2.25',
  wing='back wing: ridge runs north at x = 1.9, z = 7.0 or a little less, from the main roof to y = 11.5; west eave x = -3.0, z 1.35..2.1 (check), from y 5 to 9.9; skylight in its EAST slope; see cloud()')
LOFT_GLASS = (-7.22, 7.20)                                     # x of the glass gable ends
