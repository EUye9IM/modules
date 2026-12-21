"""外包滑盖、单侧定位凸点与弹性条。"""
from build123d import Box, RectangleRounded, Pos, Rot, Plane, Cylinder, SlotOverall, mirror, extrude, Wire, Edge, Face
from parameters import (X,L,Y,EDGE,OUT,GAP,THICK,TOP,SEAT,BUMP,SNAP,HOLE,ANGLE,
                        SKIN,LID_RADIUS,BAND,START,PIN,SLOT,NECK,TRAVEL,section,sqrt)


def slot_tool():
    a,b = START, START+PIN+TRAVEL
    h = SLOT/2
    k = a+PIN+.65
    # 刀具体镜像后，凸点朝向辅助槽，凸点两侧各有平滑过渡。
    pts = [(a,-h),(b,-h),(b,h),(k+.8,h)]
    edges = [Edge.make_line(p,q) for p,q in zip(pts,pts[1:])]
    edges += [Edge.make_bezier((k+.8,h),(k+.4,h),(k+.32,NECK-h),(k,NECK-h)),
              Edge.make_bezier((k,NECK-h),(k-.32,NECK-h),(k-.4,h),(k-.6,h)),
              Edge.make_line((k-.6,h),(a,h)),Edge.make_line((a,h),(a,-h))]
    return extrude(Face(Wire(edges)),amount=TOP+1)


def lid():
    length = L + SKIN
    outline = RectangleRounded(length, 2*OUT, LID_RADIUS)
    cover = Pos(SKIN/2,0,GAP)*extrude(outline,amount=THICK)
    inner = EDGE+GAP
    low = Y+.35
    z = -BAND + GAP*(sqrt(2)-1)
    side = section(Plane.YZ.offset(-X+LID_RADIUS),[(inner,GAP+.1),(OUT,GAP+.1),(OUT,-4.2),
                   (low,-4.2),(low,z-inner+low),(inner,z)],length-2*LID_RADIUS)
    cover = cover + side + mirror(side,about=Plane.XZ)
    cover += Pos(X+SKIN/2,0,-.85)*Box(SKIN,2*(OUT-LID_RADIUS),2.4)
    bump = Pos(SEAT,EDGE+BUMP-SNAP,-.7)*Cylinder(BUMP,2.1)
    cover += bump & (Pos(SEAT,OUT-2,0)*Box(5,4,5))
    frame = Pos(*HOLE,0)*Rot(Z=ANGLE)
    cover -= Pos(*HOLE,1)*Cylinder(3,5)
    cover -= frame*mirror(slot_tool(),about=Plane.XZ)
    cover -= frame*Pos(16.25,-3.4,0)*extrude(SlotOverall(16.5,.8),amount=TOP+1)
    cover.label='lid'
    return cover
