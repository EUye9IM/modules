"""圆头小盖、倒扣和三道 V 形指槽。"""
from build123d import Box, Pos, Rot, Plane, Cylinder, fillet, Axis
from parameters import (START,PIN,WIDTH,FOOT,PLAY,UNDER,TOP,TAB,HOLE,ANGLE,section)


def slider():
    base = TOP+PLAY
    tab = Pos(13,0,base+TAB/2)*Box(26,9.6,TAB)
    tab = fillet(tab.edges().filter_by(Axis.Z).group_by(Axis.X)[-1],1)
    tab += Pos(0,0,base+TAB/2)*Cylinder(4.8,TAB)
    w = WIDTH/2
    pin = section(Plane.YZ.offset(START),[(-w,base+.1),(w,base+.1),(w,UNDER+FOOT),
                  (w+FOOT,UNDER+FOOT),(w,UNDER),(-w,UNDER),(-w-FOOT,UNDER+FOOT),
                  (-w,UNDER+FOOT)],PIN)
    tab += pin
    for i in (-1,0,1):
        x = START+PIN/2+i*1.6
        z = base+TAB
        tab -= section(Plane.XZ.offset(-3),[(x-.5,z+.1),(x,z-.4),(x+.5,z+.1)],6)
    tab.label='slider'
    return tab


def place(tab,s=0):
    return Pos(*HOLE,0)*Rot(Z=ANGLE)*Pos(s,0,0)*tab
