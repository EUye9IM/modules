"""毫米。盒口中心为原点，+X 为大盖抽出方向。"""
from math import sqrt
from build123d import Plane, Polygon, RectangleRounded, Pos, extrude

L, W, WALL, BOTTOM, INNER_R = 60., 35., 2., 2., 3.
HEIGHT, TEST_HEIGHT = 104. + BOTTOM, 15.
X, Y, R = L/2, W/2, WALL + INNER_R
HOLE = (X-R, Y-R)
# 大盖底面在盒口上方 GAP 处；TOP 为小盖浅槽底面。
GAP, THICK, RECESS = .25, 2., 1.2
TOP = GAP + THICK
PLATE_TOP = TOP + RECESS
HALF_W, SLANT, SKIN = 20., 1.4, 1.75
TRACK, CY = HOLE
SEAM = .25
EDGE = HALF_W + GAP
OUT = EDGE + SKIN
FLARE = OUT - Y
END = X + FLARE
RIM_IN = HALF_W - SLANT
BEVEL_SUM = HALF_W + PLATE_TOP - SLANT
LIP_SUM = BEVEL_SUM + GAP*sqrt(2)
LIP_TOP = LIP_SUM - (HALF_W-SLANT)
SEAT, BUMP, SNAP = -12., 1.5, .25
BUMP_Y = EDGE + SNAP - BUMP
SPRING_LEN, SPRING_WIDTH = 20., .8
GUIDE_RADIUS = 5.
TRAVEL, ANGLE = 9., -135.
START, PIN, WIDTH, SLOT = 9.25, 5., 3.2, 3.6
NECK = 3.05
FOOT, PLAY, TAB = .5, .22, 1.6
RELIEF_WIDTH, RELIEF_DEPTH = 7.8, 1.1
RELIEF_Y = HOLE[1] - (START+PIN/2)/sqrt(2)
UNDER = GAP - PLAY - FOOT


def section(plane: Plane, points, length):
    return extrude(plane * Polygon(*points, align=None), amount=length, dir=plane.z_dir)


def outline(half_width, z=0., extension=0.):
    """共用四角圆心；延长右端供滑轨和大盖在接缝处截断。"""
    radius = half_width - CY
    return Pos(extension/2, 0, z)*RectangleRounded(
        2*(TRACK+radius)+extension, 2*half_width, radius)
