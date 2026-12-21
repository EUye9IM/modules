"""盒体与无底试印段共用盒口。"""
from build123d import Box, Plane, RectangleRounded, Pos, Cylinder, extrude, mirror
from parameters import (L,W,X,Y,R,WALL,INNER_R,BOTTOM,HEIGHT,TEST_HEIGHT,RAIL,
                        EDGE,BAND,SEAT,BUMP,SNAP,section,RELIEF_WIDTH,RELIEF_DEPTH,RELIEF_Y)


def body(test=False):
    h = TEST_HEIGHT if test else HEIGHT
    shell = extrude(RectangleRounded(L,W,R), amount=-h)
    depth = h+1 if test else h-BOTTOM
    shell -= extrude(RectangleRounded(L-2*WALL,W-2*WALL,INNER_R), amount=-depth)
    rail = section(Plane.YZ.offset(-X+R), [(Y-.4,0),(EDGE,0),(EDGE,-BAND),
                   (Y,-BAND-RAIL),(Y-.4,-BAND-RAIL)], L-2*R)
    shell = shell + rail + mirror(rail, about=Plane.XZ)
    shell -= Pos(SEAT,EDGE+BUMP-SNAP,-1)*Cylinder(BUMP+.15,6)
    # 关闭小盖后，倒扣沿 +X 穿过端壁。
    shell -= Pos(X-WALL/2,RELIEF_Y,.5-RELIEF_DEPTH/2)*Box(WALL+1,RELIEF_WIDTH,RELIEF_DEPTH+1)
    shell.label = 'test_body' if test else 'body'
    return shell
