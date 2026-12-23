"""静态与运动检查。定位凸点属于弹性接触区。"""
from build123d import Pos, Box, Compound, Color, Rot
from slider import place
from parameters import (RAIL_START, SEAM, OUT, EDGE, SEAT, START, PIN, TRAVEL,
                        INSERT, HOLE, ANGLE, PLAY, LIP_TOP, UNDER)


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
    # 小盖关闭时，整体垂直放入；额外检查卡榫按到底的状态。
    entry = Pos(-INSERT,0,0)
    pin_clearance = test.distance_to(entry*closed)
    assert pin_clearance > 1
    print(f'放入位置：卡榫距盒体 {pin_clearance:.3f} mm')
    for i in range(int((LIP_TOP-UNDER+PLAY)*10)+2):
        pose = Pos(-INSERT,0,i/10)
        check(test,pose*lid)
        check(test,pose*closed)
        check(test,pose*Pos(0,0,-PLAY)*closed)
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
    # 大盖向左移动 2 mm 时，两处实心凸点同时接触侧轨。
    contacts = (test & (Pos(-2,0,0)*lid)).solids()
    assert len(contacts)==2 and {c.center().Y > 0 for c in contacts} == {True,False}
    # 侧边探针只穿过上层包边，测量两处接缝和顶面高度。
    for sign in (-1,1):
        probe = Pos(RAIL_START,sign*(OUT-.65),3.2)*Box(2,.5,1.6)
        fixed = (test & probe).bounding_box()
        cap = (lid & probe).bounding_box()
        assert abs(fixed.min.X-cap.max.X-SEAM) < .001
        assert abs(cap.max.Z-fixed.max.Z) < .001
    print(f'两侧接缝 {SEAM} mm，包边顶面齐平')
    for i in range(1,round(INSERT*4)+1):
        x = -i/4
        check(test,Pos(x,0,0)*closed)
        allowed = [Pos(SEAT+x,sign*EDGE,.95)*Box(3.1,.6,1.42) for sign in (-1,1)]
        check(test,Pos(x,0,0)*lid,Compound(children=allowed))
    print('垂直取放与双盖水平行程采样通过，仅定位凸点允许过盈')


def assembly(body,lid,tab):
    t = place(tab)
    for part, name, color in zip((body,lid,t),('body','lid','slider'),
                                  ((.47,.66,.8),(.28,.7,.62),(1,.64,.23))):
        part.label=name
        part.color=Color(*color)
    return Compound(children=[body,lid,t],label='swab_box')
