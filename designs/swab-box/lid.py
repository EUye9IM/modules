"""平底滑盖、内嵌导向槽与左右两条弹片。"""
from build123d import (Box, Pos, Rot, Plane, loft, Cylinder, SlotOverall,
                       mirror, extrude, Wire, Edge, Face, Axis, fillet)
from parameters import (HALF_W,GAP,THICK,TOP,SEAT,BUMP,BUMP_Y,HOLE,ANGLE,
                        TRACK,SEAM,OUT,END,LIP_TOP,RIM_IN,outline,START,PIN,SLOT,NECK,TRAVEL,SLANT,PLATE_TOP,
                        RECESS,GUIDE_RADIUS,SPRING_LEN,SPRING_WIDTH)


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


def pocket():
    # 圆头与取签孔同心，末端给小盖保留 0.3 行程余量。
    end = 26 + TRAVEL + .3
    depth = RECESS + .5
    tool = Pos(end/2,0,TOP+depth/2)*Box(end,2*GUIDE_RADIUS,depth)
    tool = fillet(tool.edges().filter_by(Axis.Z).group_by(Axis.X)[-1],1.2)
    return tool + Pos(0,0,TOP+depth/2)*Cylinder(GUIDE_RADIUS,depth)


def plate():
    # 直边与左端圆角使用相同的导向斜面。
    joint = TRACK + SEAM
    blank = loft([outline(HALF_W,GAP,15),outline(HALF_W,PLATE_TOP-SLANT,15),
                  outline(RIM_IN,PLATE_TOP,15)],ruled=True)
    blank -= Pos(joint+15,0,0)*Box(30,2*OUT+2,12)
    # 右端两个圆角与盖一体，包边只向上加厚，底面贴床。
    cap = extrude(outline(OUT,GAP), amount=LIP_TOP-GAP)
    cap &= Pos((joint+END)/2,0,0)*Box(END-joint,2*OUT+2,12)
    cap -= extrude(outline(RIM_IN,PLATE_TOP),amount=1)
    return blank + cap


def lid():
    cover = plate()
    # 凸点位于直壁段，弹性槽在内腔投影之外。
    bump = Pos(SEAT,BUMP_Y,GAP+.7)*Cylinder(BUMP,1.4)
    spring = Pos(SEAT,HALF_W-2,0)*extrude(SlotOverall(SPRING_LEN,SPRING_WIDTH),amount=PLATE_TOP+1)
    cover = cover - spring - mirror(spring, about=Plane.XZ)
    cover = cover + bump + mirror(bump, about=Plane.XZ)
    frame = Pos(*HOLE,0)*Rot(Z=ANGLE)
    cover -= frame*pocket()
    cover -= Pos(*HOLE,1)*Cylinder(3,5)
    cover -= frame*mirror(slot_tool(),about=Plane.XZ)
    cover -= frame*Pos(16.25,-3.4,0)*extrude(SlotOverall(16.5,.8),amount=TOP+1)
    cover.label='lid'
    return cover
