"""静态与运动检查。定位凸点属于弹性接触区。"""
from build123d import Pos, Box, Compound, Color
from slider import place
from parameters import (TRACK,SEAM,OUT,END,EDGE,SEAT,START,WIDTH,PIN,FOOT,TRAVEL,UNDER,PLAY,
                        RELIEF_DEPTH,RELIEF_WIDTH,HOLE,ANGLE,sqrt)
from build123d import Rot


def check(a, b, allowed=None):
    common = a & b
    if not common or common.volume < 1e-6:
        return 0
    if allowed is not None:
        common = common - allowed
        if not common or common.volume < 1e-6:
            return 1
    raise ValueError(f'非定位区干涉: {common.volume} mm³, {common.bounding_box()}')


def verify(body, test, lid, tab):
    closed = place(tab)
    for part in (body,test,lid,tab):
        assert part.is_valid and len(part.solids()) == 1 and part.volume > 0
    for shell in (body,test):
        assert not check(shell,lid) and not check(shell,closed)
    # 最大横向投影和按到底时的竖向余量覆盖整个抽出过程。
    lateral = (RELIEF_WIDTH-(PIN+WIDTH+2*FOOT)/sqrt(2))/2
    vertical = RELIEF_DEPTH + UNDER - PLAY
    assert min(lateral,vertical) > .2
    print(f'让位槽单侧余量 {lateral:.3f}，按到底时竖向余量 {vertical:.3f} mm')
    detent = Pos(*HOLE,0)*Rot(Z=ANGLE)*Pos(START+PIN+.65,-1.5,1)*Box(2,1,4)
    for i in range(int(TRAVEL*2)+1):
        s = i/2
        moving = place(tab,s)
        check(test,moving)
        check(lid,moving,None if s in (0,TRAVEL) else detent)
    # 固定连接柱中心，验证两侧槽壁均限制小盖偏转。
    pivot = START + PIN/2
    for angle in (-1, 1):
        tilted = Pos(pivot,0,0)*Rot(Z=angle)*Pos(-pivot,0,0)*tab
        contact = lid & place(tilted)
        assert contact and contact.volume > 1e-5
    # 两侧同时越过定位窝，压入量由弹片吸收。
    contacts = (test & (Pos(2,0,0)*lid)).solids()
    assert len(contacts)==2 and {c.center().Y > 0 for c in contacts} == {True,False}
    # 侧边探针只穿过上层包边，测量两处接缝和顶面高度。
    for sign in (-1,1):
        probe = Pos(TRACK,sign*(OUT-.65),3.2)*Box(2,.5,1.6)
        fixed = (test & probe).bounding_box()
        cap = (lid & probe).bounding_box()
        assert abs(cap.min.X-fixed.max.X-SEAM) < .001
        assert abs(cap.max.Z-fixed.max.Z) < .001
    print(f'两侧接缝 {SEAM} mm，包边顶面齐平')
    travel = int(END-lid.bounding_box().min.X)+2
    for x in [.1,.25,.5,*range(1,travel)]:
        check(test,Pos(x,0,0)*closed)
        allowed = [Pos(SEAT+x,sign*EDGE,1)*Box(3.2,1,2) for sign in (-1,1)]
        check(test,Pos(x,0,0)*lid,Compound(children=allowed))
    print('双盖行程采样通过，仅允许定位区弹性接触')


def assembly(body,lid,tab):
    t = place(tab)
    for part, name, color in zip((body,lid,t),('body','lid','slider'),
                                  ((.47,.66,.8),(.28,.7,.62),(1,.64,.23))):
        part.label=name
        part.color=Color(*color)
    return Compound(children=[body,lid,t],label='swab_box')
