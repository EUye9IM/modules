"""盒体与无底试印段共用盒口。"""
from build123d import Box, Plane, RectangleRounded, Pos, Cylinder, extrude, mirror
from parameters import (L,W,X,Y,R,WALL,INNER_R,BOTTOM,HEIGHT,TEST_HEIGHT,TRACK,
                        EDGE,OUT,LIP_TOP,LIP_SUM,SEAT,BUMP,BUMP_Y,HALF_L,section,
                        RELIEF_WIDTH,RELIEF_DEPTH,RELIEF_Y)


def rails():
    # 外壁 45° 外扩；上缘沿相同斜率内收。两侧凹窝与盖上弹片对应。
    rail = section(Plane.YZ.offset(-TRACK), [
        (Y-.4,0),(EDGE,0),(EDGE,LIP_SUM-EDGE),(LIP_SUM-LIP_TOP,LIP_TOP),
        (OUT,LIP_TOP),(OUT,0),(Y,Y-OUT),(Y-.4,Y-OUT)],2*TRACK)
    rail -= Pos(SEAT,BUMP_Y,1.05)*Cylinder(BUMP+.15,2.1)
    return rail + mirror(rail,about=Plane.XZ)


def stop():
    # 关闭时左挡块接触大盖短边，底部斜面支承挡块。
    outer = HALF_L+1.2
    return section(Plane.XZ.offset(-8), [(-X+.4,0),(-HALF_L,0),(-HALF_L,3.2),
                   (-outer,3.2),(-outer,0),(-X,X-outer),(-X+.4,X-outer)],16)


def body(test=False):
    h = TEST_HEIGHT if test else HEIGHT
    shell = extrude(RectangleRounded(L,W,R), amount=-h)
    depth = h+1 if test else h-BOTTOM
    shell -= extrude(RectangleRounded(L-2*WALL,W-2*WALL,INNER_R), amount=-depth)
    shell = shell + rails() + stop()
    # 关闭小盖后，倒扣沿 +X 穿过端壁。
    shell -= Pos(X-WALL/2,RELIEF_Y,.5-RELIEF_DEPTH/2)*Box(WALL+1,RELIEF_WIDTH,RELIEF_DEPTH+1)
    shell.label = 'test_body' if test else 'body'
    return shell
