"""盒身与测试段共用整圈托边、右端连续压边及定位窝。"""
from build123d import Box, Pos, Cylinder, extrude, loft
from parameters import (Y, WALL, BOTTOM, HEIGHT, TEST_HEIGHT, RAIL_START, EDGE, OUT,
                        LIP_TOP, LIP_SUM, SEAT, BUMP, POCKET_Y, FLARE, END, RIM_IN, outline)


def rails():
    # 用同心截面形成连续的 45° 压边，左侧留出垂直放盖区。
    shoulder = LIP_SUM - EDGE
    rail = extrude(outline(OUT), amount=LIP_TOP)
    rail &= Pos((RAIL_START+END)/2,0,0)*Box(END-RAIL_START,2*OUT+2,12)
    channel = loft([outline(EDGE,-1), outline(EDGE,shoulder),
                    outline(RIM_IN,LIP_TOP)],ruled=True)
    rail -= channel
    for side in (-1, 1):
        rail -= Pos(SEAT,side*POCKET_Y,1.05)*Cylinder(BUMP+.15,2.1)
    return rail


def body(test=False):
    h = TEST_HEIGHT if test else HEIGHT
    shell = extrude(outline(Y,-FLARE),amount=FLARE-h)
    shell += loft([outline(Y,-FLARE),outline(OUT)],ruled=True)
    depth = h+1 if test else h-BOTTOM
    shell -= extrude(outline(Y-WALL),amount=-depth)
    shell += rails()
    shell.label = 'test_body' if test else 'body'
    return shell
