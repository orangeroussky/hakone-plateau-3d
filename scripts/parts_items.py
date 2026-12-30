"""街の小物: 自販機・室外機・換気フード・メーター・マンホール・貯水槽・アンテナ・ダクト・視線誘導標・消火栓標識・郵便ポスト"""
from parts_lib import *
import random
def vend(hi):
    p = Part(); b = .02 if hi else 0; p.box((0, 0, .95), (1.03, .7, 1.78), "#ffffff", 2, b, 2); p.box((0, 0, .03), (.98, .62, .06), "#202224", 3); F = -.35   # 前は-y
    p.box((0, F-.005, 1.3), (.93, .04, .98), "#e7edf0", 9, .01 if hi else 0); p.box((0, F-.012, 1.3), (.88, .05, .92), "#b9c6cc", 9); rnd = random.Random(3); C = ["#2c5f9e", "#c0392b", "#e8e2d0", "#3d8b4f", "#6b3f23", "#d8a531", "#1c1d20", "#e07a2c"]
    for r in range(3):
        z = .93+r*.3; p.box((0, F-.05, z-.02), (.88, .07, .03), "#f3f5f6", 9)
        for i in range(10):
            x = -.396+i*.088; c = rnd.choice(C); t = rnd.random() < .45; h = .2 if t else .135
            if hi: p.lathe([(0, z), (.029, z), (.03, z+.01), (.03, z+h*.78), (.016 if t else .026, z+h*.93), (.016 if t else .026, z+h), (0, z+h)], [(c, 3), (c, 3), (c, 3), (c, 3), ("#eceef0", 3), ("#eceef0", 3)], 3, 10, Matrix.Translation((x, F-.055, 0))); p.box((x, F-.088, z-.02), (.05, .006, .02), "#d8362a" if rnd.random() < .3 else "#2f6fc0", 3)
            else: p.box((x, F-.055, z+h/2), (.055, .05, h), c, 3)
    p.box((0, F-.02, .74), (.93, .03, .1), "#24282b", 3, .005 if hi else 0); p.box((-.1, F-.02, .34), (.62, .035, .22), "#111315", 3, .01 if hi else 0); p.box((-.1, F-.035, .36), (.56, .02, .15), "#3a4247", 4); p.box((.34, F-.02, .6), (.2, .03, .14), "#b9bec2", 4, .005 if hi else 0); p.box((.33, F-.038, .62), (.07, .012, .012), "#111315", 3); p.box((.36, F-.04, .545), (.1, .01, .03), "#46d07a", 9); p.box((.36, F-.02, .27), (.11, .035, .08), "#17191b", 3)
    if hi: p.cyl((.44, F-.02, .82), (.44, F-.05, .82), .02, "#c8ccd0", 4, 12); [p.box((-.3+i*.07, F-.026, .13), (.035, .02, .06), "#17191b", 3) for i in range(9)]
    return p
def ac(hi):
    p = Part(); b = .018 if hi else 0; p.box((0, 0, .36), (.8, .29, .58), "#d7d5cb", 0, b, 2); F = -.147; n = 26 if hi else 12; M = Matrix.Translation((-.13, F, .36)) @ Matrix.Rotation(math.pi/2, 4, "X")
    p.lathe([(.235, .0), (.235, .014), (.215, .014), (.21, -.0), (0, -.0)], [("#c9c7bd", 0), ("#c9c7bd", 0), ("#8d8d86", 0), ("#1d1f20", 3)], 0, n, M)
    if hi:
        for r in np.arange(.04, .21, .028): p.lathe([(r-.003, .012), (r+.003, .012)], "#c4c2b8", 0, n, M)
        for k in range(8): a = k*math.pi/4; p.box(M @ Vector((.105*math.cos(a), .105*math.sin(a), .01)), (.2, .006, .006), "#c4c2b8", 0, 0, 1, M.to_3x3().to_4x4() @ Matrix.Rotation(a, 4, "Z"))
        for k in range(3): a = k*2.094; p.box(M @ Vector((.09*math.cos(a), .09*math.sin(a), -.004)), (.16, .085, .004), "#5a5c5d", 3, 0, 1, M.to_3x3().to_4x4() @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(.25, 4, "X"))
        for i in range(12): p.box((.29, F-.001, .16+i*.034), (.15, .006, .009), "#a5a39a", 0)
        p.cyl((.4, .02, .2), (.46, .02, .2), .02, "#b8a98c", 0, 8); p.cyl((.455, .02, .2), (.455, .1, .75), .024, "#cfc6ae", 0, 8); p.box((.4, .04, .24), (.03, .16, .2), "#c4c2b8", 0, .008)
    for x in (-.3, .3): p.box((x, 0, .035), (.06, .36, .07), "#77766f", 0, .008 if hi else 0)
    return p
def vent(hi):
    p = Part(); n = 14 if hi else 7; M = Matrix.Rotation(math.pi/2, 4, "X"); p.lathe([(.085, 0), (.085, .012), (.07, .016)], "#c9c9c4", 0, n, M)
    G = [[(r*math.cos(a), -d, r*math.sin(a)*1.05) for a in np.linspace(-.35, math.pi+.35, n)] for d, r in ((0, .075), (.05, .078), (.085, .06), (.1, .001))]; p.grid(G, "#c9c9c4", 0); p.box((0, -.03, -.01), (.12, .02, .09), "#1c1d1e", 3); return p
def meter(hi):
    p = Part(); b = .015 if hi else 0; p.box((0, -.06, 0), (.24, .12, .36), "#b9bab4", 0, b, 2); p.box((0, -.122, .06), (.15, .012, .11), "#0e1214", 4); p.box((.32, -.05, -.12), (.2, .1, .2), "#c3bfae", 0, b, 2); p.cyl((.32, -.06, -.22), (.32, -.06, -1.0), .014, "#c9c5b5", 0, 7); p.cyl((0, -.05, .18), (0, -.05, 1.3), .014, "#6e6f6c", 0, 7); p.cyl((.38, -.06, -.02), (.38, -.06, .16), .012, "#c9c5b5", 0, 7); return p
def manhole(hi):
    p = Part(); n = 32 if hi else 16; p.lathe([(.36, 0), (.355, .008), (.32, .008), (.318, .003), (.31, .003), (.308, .008), (.0, .008)], [("#2f2f2e", 3), ("#3a3937", 3), ("#191919", 3), ("#191919", 3), ("#191919", 3), ("#2e2d2c", 3)], 3, n)
    if hi:
        for i in range(-6, 7):
            for j in range(-6, 7):
                x, y = i*.045+(j % 2)*.022, j*.045
                if .06 < math.hypot(x, y) < .285: p.box((x, y, .009), (.026, .026, .006), "#434140", 3)
        p.lathe([(.055, .012), (0, .012)], "#5d5a54", 3, 14)
    return p
def tank(hi):
    p = Part(); b = .02 if hi else 0
    for x in (-.8, 0, .8):
        p.box((x, 0, .25), (.12, 1.5, .5), "#8d8a83", 10)
        for y in (-.45, .45): p.box((x*.62, y, 1.1), (.98 if x else .98, .88, 1.1), "#cfc9b4", 0, .06 if hi else 0, 2) if x == 0 or hi else None
    p.box((0, 0, 1.1), (1.95, 1.75, 1.2), "#c9c3ae", 0, .05 if hi else 0, 2)
    for x in (-.96, -.32, .32, .96): p.box((x, 0, 1.1), (.05, 1.83, 1.24), "#b7b19c", 0)
    p.box((0, 0, 1.1), (2.0, 1.83, .05), "#b7b19c", 0); p.cyl((.5, .4, 1.7), (.5, .4, 1.8), .28, "#bdb7a2", 0, 16)
    for s in (-.18, .18): p.cyl((-1.06, s, .0), (-1.06, s, 1.9), .02, "#8c8f8f", 3, 6)
    for z in np.arange(.2, 1.9, .28): p.cyl((-1.06, -.18, z), (-1.06, .18, z), .012, "#8c8f8f", 3, 5)
    p.cyl((1.05, .6, 0), (1.05, .6, .9), .05, "#a9a69a", 0, 8); return p
def antenna(hi):
    p = Part(); C = "#9ea2a3"; p.cyl((0, 0, 0), (0, 0, 3.4), .022, C, 4, 7); p.box((0, 0, .05), (.5, .5, .1), "#8d8a83", 10)
    for z, n, l in ((3.2, 12, .3), (2.6, 5, .9)):
        p.cyl((-.6, 0, z), (.6, 0, z), .012, C, 4, 6)
        for x in np.linspace(-.56, .56, n): p.cyl((x, -l/2, z), (x, l/2, z), .005, C, 4, 4)
    for a in (0, 2.1, 4.2): p.cyl((0, 0, 2.2), (1.2*math.cos(a), 1.2*math.sin(a), 0), .004, C, 4, 4)
    p.lathe([(.27, .1), (.2, .04), (.1, .01), (0, 0)], "#d5d6d4", 0, 18 if hi else 9, Matrix.Translation((.12, 0, 1.7)) @ Matrix.Rotation(1.0, 4, "Y")); return p
def duct(hi):
    p = Part(); b = .03 if hi else 0; p.box((0, 0, .7), (1.5, 1.1, 1.2), "#a9aba8", 0, b, 2); p.box((1.4, 0, .45), (1.4, .5, .45), "#b4b6b3", 0, b, 2); p.cyl((-.2, 0, 1.3), (-.2, 0, 1.55), .36, "#8d908e", 0, 20 if hi else 10); p.box((2.05, 0, .25), (.12, .5, .5), "#77766f", 0)
    for z in np.arange(.3, 1.2, .11): p.box((0, -.56, z), (1.2, .02, .05), "#7d807d", 0)
    return p
def guide(hi):
    """車線のオレンジ/白の柔らかいポール(写真の中央分離帯)"""
    p = Part(); n = 14 if hi else 7; O, W = ("#d9571a", 3), ("#e9e8e2", 3); p.lathe([(.12, 0), (.12, .015), (.05, .05), (.04, .07), (.04, .3), (.041, .3), (.041, .42), (.04, .42), (.04, .55), (.041, .55), (.041, .67), (.04, .67), (.04, .78), (0, .8)], [O, O, O, O, O, W, O, O, O, W, O, O, O], 3, n); return p
def hydrant(hi):
    p = Part(); n = 28 if hi else 14; p.cyl((0, 0, 0), (0, 0, 3.0), .035, "#c9cbc9", 3, 10); 
    for s in (1, -1): M = Matrix.Translation((0, s*.02, 2.7)) @ Matrix.Rotation(-s*math.pi/2, 4, "X"); p.lathe([(.29, 0), (.29, .012), (.262, .012), (.26, .012), (.0, .012)], [("#e8e7e2", 3), ("#e8e7e2", 3), ("#c81d1a", 3), ("#c81d1a", 3)], 3, n, M); p.box((0, s*.036, 2.7), (.34, .004, .075), "#eceae4", 3)
    p.box((0, 0, 2.16), (.4, .025, .3), "#e9e7df", 3, .006 if hi else 0); p.box((0, 0, 2.16), (.34, .03, .06), "#a8322a", 3); return p
def postbox(hi):
    p = Part(); b = .035 if hi else 0; R = "#c4161a"; p.box((0, 0, .32), (.12, .12, .64), R, 3); p.box((0, 0, .02), (.36, .36, .04), "#7d7a72", 10); p.box((0, 0, .98), (.46, .38, .72), R, 3, b, 3); p.box((0, -.02, 1.355), (.49, .43, .05), R, 3, .02 if hi else 0, 2); p.box((0, -.196, 1.2), (.36, .02, .045), "#111", 3) if False else p.box((0, -.196, 1.2), (.36, .02, .045), "#111111", 3); p.box((0, -.2, 1.245), (.38, .035, .02), "#d9dad8", 4); p.box((0, -.193, .95), (.3, .008, .22), "#ece9df", 3); p.box((0, -.198, .97), (.24, .005, .02), "#a8322a", 3); return p
def rrail(hi):
    """滝通りの川沿いの柵(2m): 厚い平手すり・川側へ反る支柱・3本の横桟・苔のついた基礎(Mapillaryの写真で確認)"""
    from parts_bridge import beam
    p = Part(); C, D = "#4d3a36", "#3b2c29"; b = .012 if hi else 0; p.box((1, -.02, .06), (2.02, .34, .3), "#6d6b5a", 10, .02 if hi else 0)
    beam(p, (0, .02, .99), (2.02, .02, .99), .2, .075, C, 14, b); beam(p, (0, -.03, .93), (2.02, -.03, .93), .1, .05, D, 0)
    for h, y in ((.34, -.02), (.52, -.05), (.70, -.06)): beam(p, (0, y, h), (2.02, y, h), .045, .075, C, 14, b)
    P = [(.0, .18), (-.09, .36), (-.12, .56), (-.10, .76), (-.02, .95)]
    for x in ((.05, .13) if hi else (.09,)):
        for (y0, z0), (y1, z1) in zip(P, P[1:]): beam(p, (x, y0, z0), (x, y1, z1), .028 if hi else .1, .085, D, 0)
    return p
def lamp2(hi):
    """滝通りの街灯: 曲がった腕に六角の灯籠が2つ下がる(Mapillaryの写真で確認)。腕は +x(道路側)"""
    p = Part(); C, n = "#1f3a31", 12 if hi else 6; p.lathe([(.15, 0), (.15, .1), (.105, .16), (.1, 1.0), (.075, 1.08), (.06, 4.4), (0, 4.4)], "#27231f", 3, n)
    A = [(0, 4.3), (.05, 4.62), (.2, 4.82), (.45, 4.9), (1.35, 4.88)]
    for (x0, z0), (x1, z1) in zip(A, A[1:]): p.cyl((x0, 0, z0), (x1, 0, z1), .032, C, 3, 8 if hi else 5)
    p.cyl((0, 0, 4.25), (.5, 0, 4.87), .016, C, 3, 5)
    for x in (.55, 1.2):
        M = Matrix.Translation((x, 0, 4.2)); p.cyl((x, 0, 4.62), (x, 0, 4.9), .016, C, 3, 5); p.lathe([(.11, 0), (.16, .36)], "#e6ead9", 9, 6, M); p.lathe([(.25, .34), (.24, .38), (.09, .47), (.05, .5), (0, .52)], C, 3, 6, M); p.lathe([(0, -.05), (.06, -.04), (.125, 0), (.125, .02)], C, 3, 6, M)
        if hi: [p.cyl(M @ Vector((.115*math.cos(a), .115*math.sin(a), 0)), M @ Vector((.168*math.cos(a), .168*math.sin(a), .36)), .011, C, 3, 5) for a in np.arange(6)*math.pi/3]
    return p
def bfence(hi):
    """国道1号の川沿いの柵(2m): 焦茶の角柱と縦格子(Mapillaryの写真で確認)"""
    from parts_bridge import beam
    p = Part(); C, D = "#4a2a22", "#3c221c"; b = .008 if hi else 0; p.box((.05, 0, .55), (.09, .09, 1.1), C, 14, b); beam(p, (0, 0, 1.06), (2.01, 0, 1.06), .07, .06, C, 14, b); beam(p, (0, 0, .14), (2.01, 0, .14), .045, .045, D, 0); beam(p, (0, 0, .9), (2.01, 0, .9), .04, .035, D, 0)
    for x in np.arange(.19, 1.98, .125 if hi else .25): p.box((x, 0, .52), (.022 if hi else .035, .022, .76), D, 0)
    return p
def redrail(hi):
    """石段の赤茶の手すり(2m)"""
    from parts_bridge import beam
    p = Part(); C = "#8a3226"; n = 9 if hi else 5
    for h, r in ((.92, .03), (.5, .02)): p.cyl((0, 0, h), (2.01, 0, h), r, C, 14, n)
    p.cyl((.04, 0, -.1), (.04, 0, .92), .026, C, 14, n); return p
def bollard(hi):
    p = Part(); p.lathe([(.075, 0), (.075, .78), (.06, .84), (0, .86)], "#b9b7af", 10, 14 if hi else 7); p.lathe([(.078, .62), (.078, .70)], "#6e3a2c", 3, 14 if hi else 7); return p
def lamp3(hi):
    """国道・三枚橋の街灯: 焦茶の角柱と箱形の灯具(Mapillaryの写真で確認)"""
    p = Part(); C = "#3a2c28"; b = .01 if hi else 0; p.box((0, 0, .1), (.26, .26, .2), "#6b6963", 10, .02 if hi else 0); p.box((0, 0, 2.35), (.11, .11, 4.5), C, 14, b); p.box((.42, 0, 4.55), (.85, .07, .07), C, 14, b); p.box((.87, 0, 4.5), (.5, .24, .13), C, 14, .025 if hi else 0); p.box((.87, 0, 4.43), (.42, .18, .02), "#f0ecd8", 9); return p
JOBS = dict(bfence=bfence, redrail=redrail, bollard=bollard, lamp3=lamp3, vend=vend, ac=ac, vent=vent, meter=meter, manhole=manhole, tank=tank, antenna=antenna, duct=duct, guide=guide, hydrant=hydrant, postbox=postbox, rrail=rrail, lamp2=lamp2)
