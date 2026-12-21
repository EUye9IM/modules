"""毫米。盒口中心为原点，+X 为大盖抽出方向。"""
from math import sqrt
from build123d import Plane, Polygon, extrude

L, W, WALL, BOTTOM, INNER_R = 60., 35., 2., 2., 3.
HEIGHT, TEST_HEIGHT = 104. + BOTTOM, 15.
X, Y, R = L/2, W/2, WALL + INNER_R
HOLE = (X-R, Y-R)
RAIL, BAND, GAP, SKIN = 1.2, 2., .25, 1.6
EDGE = Y + RAIL
OUT = EDGE + GAP + SKIN
SEAT, BUMP, SNAP = -12., 1.5, .15
THICK, LID_RADIUS = 2., 6.5
TOP = GAP + THICK
TRAVEL, ANGLE = 9., -135.
START, PIN, WIDTH, SLOT = 9.25, 5., 3.2, 3.6
NECK = 3.05
FOOT, PLAY, TAB = .5, .22, 1.6
RELIEF_WIDTH, RELIEF_DEPTH = 7.8, 1.1
RELIEF_Y = HOLE[1] - (START+PIN/2)/sqrt(2)
UNDER = GAP - PLAY - FOOT


def section(plane: Plane, points, length):
    return extrude(plane * Polygon(*points, align=None), amount=length, dir=plane.z_dir)
