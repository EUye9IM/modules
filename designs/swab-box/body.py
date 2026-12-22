"""盒身与测试段共用整圈托边、三面压边及让位槽。"""
from build123d import Box, Pos, Cylinder, extrude, loft
from parameters import (Y, WALL, BOTTOM, HEIGHT, TEST_HEIGHT, TRACK, EDGE, OUT,
                        LIP_TOP, LIP_SUM, SEAT, BUMP, BUMP_Y, FLARE, END, X,
                        RELIEF_WIDTH, RELIEF_DEPTH, RELIEF_Y, RIM_IN, outline)


def rails():
    # 用同心截面形成连续的 45° 压边，右端在圆角切点结束。
    shoulder = LIP_SUM - EDGE
    rail = extrude(outline(OUT), amount=LIP_TOP)
    rail -= Pos(TRACK+10,0,0)*Box(20,2*OUT+2,12)
    channel = loft([outline(EDGE,-1,15), outline(EDGE,shoulder,15),
                    outline(RIM_IN,LIP_TOP,15)],ruled=True)
    rail -= channel
    for side in (-1, 1):
        rail -= Pos(SEAT,side*BUMP_Y,1.05)*Cylinder(BUMP+.15,2.1)
    return rail


def body(test=False):
    h = TEST_HEIGHT if test else HEIGHT
    shell = extrude(outline(Y,-FLARE),amount=FLARE-h)
    shell += loft([outline(Y,-FLARE),outline(OUT)],ruled=True)
    depth = h+1 if test else h-BOTTOM
    shell -= extrude(outline(Y-WALL),amount=-depth)
    shell += rails()
    # 槽贯穿短边和新增的外扩托边，关闭小盖后沿 +X 抽出。
    start = X-WALL
    shell -= Pos((start+END)/2,RELIEF_Y,(1-RELIEF_DEPTH)/2)*Box(
        END-start+2, RELIEF_WIDTH, RELIEF_DEPTH+1)
    shell.label = 'test_body' if test else 'body'
    return shell
