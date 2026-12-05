"""Draw every set texture + prop and write the 3D set files assets/sets/<set>/<variant>.json for tools/stage3d.py.

  python3 art/sets/build_sets.py            # everything
  python3 art/sets/build_sets.py lawn cafe  # only sets whose name contains these words

World: x right, y away from the camera, z up (metres); the couple stands at x = -0.42 (Abhishek) / +0.42 (Vidhi), y = 0.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import casual as CA  # noqa: E402
import palace  # noqa: E402
import props as PR  # noqa: E402
import valentine as VA  # noqa: E402
import festive as FE  # noqa: E402
import everyday as EV  # noqa: E402
import world_in as WI  # noqa: E402
import world_out as WO  # noqa: E402
from setkit import OUT, REPO  # noqa: E402

_done = {}


def tex(cv_fn, name, *args, **kw):
    """draw a texture once -> repo-relative path"""
    key = (name, args, tuple(sorted(kw.items())))
    if key not in _done:
        path = os.path.join(OUT, "tex", name + ".png")
        if not os.path.exists(path) or REBUILD:
            cv_fn(*args, **kw).save(path)
        _done[key] = os.path.relpath(path, REPO)
    return _done[key]


def prop(fn, name, *args, **kw):
    """draw a prop once -> (path, w_m, h_m)"""
    key = ("p", name)
    if key not in _done:
        sp = fn(*args, **kw)
        path = os.path.join(OUT, "props", name + ".png")
        if not os.path.exists(path) or REBUILD:
            sp.save(path)
        _done[key] = (os.path.relpath(path, REPO), sp.w, sp.h)
    return _done[key]


class Set:
    def __init__(self, name, variant, tod, kind="palace", clear="#000000"):
        self.name, self.variant, self.tod, self.kind = name, variant, tod, kind
        self.planes, self.sprites, self.glows, self.zones, self.fg = [], [], [], [], []
        self.clear = clear
        self.extra = {}

    # planes ----------------------------------------------------------------------------------------------
    def back(self, img, x0, x1, y, z0, z1, order=None):
        self.planes.append({"img": img, "p00": [x0, y, z1], "p10": [x1, y, z1], "p01": [x0, y, z0], "order": order or y})

    def floor(self, img, x0, x1, y_near, y_far, z=0.0, order=None, strips=4):
        self.planes.append({"img": img, "p00": [x0, y_far, z], "p10": [x1, y_far, z], "p01": [x0, y_near, z],
                            "order": order if order is not None else -1, "strips": strips})

    def lwall(self, img, x, y_near, y_far, z0, z1, order=None):
        self.planes.append({"img": img, "p00": [x, y_near, z1], "p10": [x, y_far, z1], "p01": [x, y_near, z0], "order": order or 0.5, "strips": 3})

    def rwall(self, img, x, y_near, y_far, z0, z1, order=None):
        self.planes.append({"img": img, "p00": [x, y_far, z1], "p10": [x, y_near, z1], "p01": [x, y_far, z0], "order": order or 0.5, "strips": 3})

    def ceiling(self, img, x0, x1, y_near, y_far, z, order=None):
        self.planes.append({"img": img, "p00": [x0, y_near, z], "p10": [x1, y_near, z], "p01": [x0, y_far, z], "order": order or 0.4, "strips": 3})

    # sprites ---------------------------------------------------------------------------------------------
    def sp(self, p, x, y, z=0.0, anchor="bottom", flip=False, h=None, **kw):
        path, w, hh = p
        d = {"img": path, "x": x, "y": y, "h": h or hh, "z": z, "anchor": anchor}
        if flip:
            d["flip"] = True
        d.update(kw)
        self.sprites.append(d)
        return d

    def glow(self, x, y, z, r=0.3, color="#FFD27A", k=1.0, flicker=0.0):
        self.glows.append({"p": [x, y, z], "r": r, "color": color, "k": k, "flicker": flicker})

    def zone(self, x0, x1, y0, y1, seated=False, z=0.0):
        self.zones.append({"x": [x0, x1], "y": [y0, y1], "seated": seated, "z": z})

    def write(self):
        path = os.path.join(OUT, self.name, self.variant + ".json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        d = {"name": self.name, "variant": self.variant, "time_of_day": self.tod, "kind": self.kind, "clear": self.clear,
             "planes": self.planes, "sprites": self.sprites, "glows": self.glows, "crowd_zones": self.zones,
             "foreground": self.fg}
        d.update(self.extra)
        with open(path, "w") as f:
            json.dump(d, f, indent=1)
        print("set %-16s %-8s %2d planes %3d sprites %3d glows" % (self.name, self.variant, len(self.planes), len(self.sprites), len(self.glows)))


# ================================================================================================= palace sets
def light_pool_tex(col):
    from setkit import Canvas
    cv = Canvas(4, 4, 40)
    cv.add('<ellipse cx="2" cy="2" rx="2" ry="2" fill="%s"/>' % cv.rad([(0, col, 0.55), (0.6, col, 0.18), (1, col, 0)]))
    return cv


def pool(S, x, y, r=2.2, col="#FFC861"):
    """a warm pool of light on the floor (night lamps, candles, a stage spot)"""
    S.floor(tex(light_pool_tex, "pool_" + col.strip("#"), col), x - r, x + r, y - r, y + r, z=0.006, order=-1.2, strips=1)


def sky_and_facade(S, y_fac, x_half=32.0, flowers=True):
    tod = S.tod
    S.clear = "#7EC3F0" if tod == "day" else "#0E1033"
    S.back(tex(palace.sky_tex, "sky_" + tod, tod), -150, 150, 160, -10, 125, order=1000)
    S.back(tex(palace.facade, "facade_%s%s" % (tod, "" if flowers else "_plain"), tod, flowers), -x_half, x_half, y_fac, 0, 26, order=y_fac)


def lamps(S, pts, tod):
    lp = prop(PR.lamp_post, "lamp_post_" + tod, tod)
    for x, y in pts:
        S.sp(lp, x, y)
        if tod == "night":
            S.glow(x, y, 3.2 - 0.62, 0.35, "#FFC861", 1.0, 0.15)
            pool(S, x, y, 2.4)


def palace_lawn(variant, tod):
    S = Set("palace_lawn", variant, tod)
    sky_and_facade(S, 40)
    S.floor(tex(palace.lawn, "lawn_" + tod, tod), -30, 30, -18, 40)
    tp = prop(PR.topiary, "topiary")
    for x in (-24, -18, -12, -6, 6, 12, 18, 24):
        S.sp(tp, x, 37.5)
    lamps(S, [(-4.6, 1.2), (4.6, 1.2), (-7.5, 9), (7.5, 9), (-10, 18), (10, 18)], tod)
    canopy = prop(PR.drape_canopy, "drape_canopy" + ("_lit" if tod == "night" else ""), lights=tod == "night")
    for y in (4.0, 10.0, 16.0):
        S.sp(canopy, 0, y, z=4.6, anchor="top")
        if tod == "night":
            for x in range(-6, 7, 2):
                S.glow(x, y, 3.9, 0.12, "#FFE29A", 0.7)
    hoop = prop(PR.floral_hoop, "floral_hoop")
    for x, y in ((-3.4, 5.0), (3.4, 5.0), (-6.5, 12.0), (6.5, 12.0)):
        S.sp(hoop, x, y)
    if variant == "E1":                                  # games night
        S.floor(tex(palace.chalk_court, "chalk_court"), -6, 6, -4, 8, z=0.004, order=-1.5, strips=2)
        S.sp(prop(PR.scoreboard, "scoreboard"), -3.8, 8.5)
        S.sp(prop(PR.trophy_table, "trophy_table"), 2.7, 2.6)
        S.sp(prop(PR.balloon_arch, "balloon_arch"), 0.0, 7.0)
        for i, (x, y) in enumerate(((-1.8, 3.2), (-1.2, 4.0), (1.6, 3.6), (4.2, 6.0), (-5.0, 6.5))):
            S.sp(prop(PR.cone, "cone_o" if i % 2 else "cone_l", col="#FF7A3D" if i % 2 else "#B7A3D9"), x, y)
        S.glow(-3.8, 8.5, 2.2, 0.9, "#7FA0FF", 0.5)
    elif variant == "E2":                                # around the globe
        bunt = prop(PR.flag_bunting, "flag_bunting")
        for y in (3.0, 8.0):
            S.sp(bunt, 0, y, z=3.4, anchor="top")
        for x, y, lab, col in ((-5.2, 6.5, "PASTA", "#E8467C"), (5.2, 6.5, "TACOS", "#2BB3A5"), (-8.5, 13, "CHAAT", "#FF7A3D"), (8.5, 13, "MOMOS", "#7B5CFF")):
            S.sp(prop(PR.food_cart, "cart_" + lab.lower(), lab, col), x, y)
        S.sp(prop(PR.globe_prop, "globe"), 2.9, 3.0)
        for k, (x, y) in enumerate(((-4.6, 4.0), (4.8, 4.6), (-2.6, 9.0))):
            S.floor(tex(palace.dhurrie, "dhurrie_%d" % k, seed=k), x - 1.5, x + 1.5, y - 1.0, y + 1.0, z=0.004, order=-1.5, strips=1)
        S.sp(prop(PR.parasol, "parasol_y"), -3.2, 9.5)
        S.sp(prop(PR.parasol, "parasol_t", col="#2BB3A5", col2="#FFFFFF"), 3.4, 11)
    elif variant == "E4":                                # baraat on the lawn
        S.floor(tex(palace.carpet_runner, "petal_runner", 2.0, 24.0, "#F7C6CE", "#D9B65C"), -1.0, 1.0, -6, 18, z=0.004, order=-1.5, strips=3)
        S.sp(prop(PR.floral_arch, "floral_arch"), 0, 6.0)
        S.sp(prop(PR.floral_arch, "floral_arch"), 0, 12.0)
        urn = prop(PR.flower_urn, "flower_urn")
        for x, y in ((-1.6, 2.5), (1.6, 2.5), (-1.6, 8.5), (1.6, 8.5)):
            S.sp(urn, x, y)
    S.zone(-9, -1.6, 1.5, 14)
    S.zone(1.6, 9, 1.5, 14)
    S.zone(-3, 3, 7, 14)
    S.write()


def palace_courtyard(variant, tod):
    S = Set("palace_courtyard", variant, tod)
    sky_and_facade(S, 20)
    S.floor(tex(palace.courtyard, "courtyard_" + tod, tod), -25, 25, -18, 20.5)
    S.sp(prop(PR.fountain, "fountain_" + tod, tod), -6.0, 9.0)
    S.sp(prop(PR.fountain, "fountain_" + tod, tod), 6.0, 9.0)
    lamps(S, [(-3.6, 2.0), (3.6, 2.0), (-9, 6), (9, 6), (-12, 14), (12, 14)], tod)
    tp = prop(PR.topiary, "topiary")
    for x in (-14, -10, 10, 14):
        S.sp(tp, x, 18.5)
    urn = prop(PR.flower_urn, "flower_urn")
    for x in (-3.2, 3.2):
        S.sp(urn, x, 17.5, h=1.8)
    if variant == "E1":
        S.sp(prop(PR.balloon_arch, "balloon_arch"), 0.0, 6.0)
        S.sp(prop(PR.flag_bunting, "bunting_e1", cols=("#2C3E75", "#B7A3D9", "#FFFFFF", "#FF7A3D")), 0, 4, z=3.2, anchor="top")
    if variant == "E5":
        dy = prop(PR.diya_stand, "diya_stand")
        for x in (-2.0, -1.4, 1.4, 2.0):
            S.sp(dy, x, 1.5 if abs(x) > 1.6 else 2.5)
            S.glow(x, 1.5 if abs(x) > 1.6 else 2.5, 0.78, 0.12, "#FFB238", 1.0, 0.4)
        for x in range(-10, 11, 2):
            S.glow(x, 18.5, 0.4, 0.18, "#FFB238", 0.8, 0.3)
    S.zone(-9, -1.6, 1.5, 12)
    S.zone(1.6, 9, 1.5, 12)
    S.write()



def palace_gate(variant, tod):
    S = Set("palace_gate", variant, tod)
    S.clear = "#7EC3F0" if tod == "day" else "#0E1033"
    S.back(tex(palace.sky_tex, "sky_" + tod, tod), -150, 150, 160, -10, 125, order=1000)
    S.back(tex(palace.facade, "facade_%s" % tod, tod, True), -32, 32, 46, 0, 26, order=46)
    S.back(tex(palace.courtyard_beyond, "beyond_" + tod, tod), -6, 6, 15, 0, 9, order=15)
    S.back(tex(palace.gate, "gate_" + tod, tod), -8, 8, 9, 0, 13, order=9)
    S.floor(tex(palace.courtyard, "courtyard_" + tod, tod), -25, 25, -18, 20.5)
    run = ("#F7C6CE", "#D9B65C") if variant == "E4" else ("#2BB3A5", "#FFC93C")
    S.floor(tex(palace.carpet_runner, "runner_" + variant, 2.2, 22.0, run[0], run[1]), -1.1, 1.1, -10, 12, z=0.004, order=-1.5, strips=3)
    urn = prop(PR.flower_urn, "flower_urn")
    for y in (1.5, 4.5, 7.5):
        for x in (-1.7, 1.7):
            S.sp(urn, x, y)
    lamps(S, [(-3.4, 0.5), (3.4, 0.5), (-4.5, 6.5), (4.5, 6.5)], tod)
    if variant == "E2":
        S.sp(prop(PR.flag_bunting, "flag_bunting"), 0, 4.0, z=3.6, anchor="top")
        S.sp(prop(PR.parasol, "parasol_y"), -4.2, 3.0)
        S.sp(prop(PR.parasol, "parasol_t", col="#2BB3A5", col2="#FFFFFF"), 4.4, 3.5)
    S.zone(-7, -2.2, 1.0, 8)
    S.zone(2.2, 7, 1.0, 8)
    S.write()


def corridor(variant, tod):
    S = Set("corridor", variant, tod, clear="#120c10")
    S.back(tex(palace.outside_garden, "garden_" + tod, tod), -40, 40, 60, -2, 30, order=900)
    for x in (-9, 9):
        S.planes.append({"img": tex(palace.outside_garden, "garden_" + tod, tod), "p00": [x, -10, 8], "p10": [x, 40, 8], "p01": [x, -10, 0], "order": 800})
    wall = tex(palace.corridor_wall, "corr_wall_" + tod, tod)
    S.lwall(wall, -2.3, -6, 22, 0, 6)
    S.rwall(wall, 2.3, -6, 22, 0, 6)
    S.ceiling(tex(palace.corridor_ceiling, "corr_ceil_" + tod, tod), -2.3, 2.3, -6, 22, 6)
    S.floor(tex(palace.corridor_floor, "corr_floor_" + tod, tod), -2.3, 2.3, -6, 22)
    S.floor(tex(palace.lawn, "lawn_" + tod, tod), -30, 30, -18, 40, z=-0.01, order=10)
    S.back(tex(palace.gate, "gate_" + tod, tod), -3.0, 3.0, 22, 0, 5.2, order=22)
    for y in range(-4, 22, 3):
        S.glow(-2.1, y + 1.6, 4.3, 0.2, "#FFE29A", 0.8, 0.2)
        S.glow(2.1, y + 1.6, 4.3, 0.2, "#FFE29A", 0.8, 0.2)
        pool(S, 0, y + 1.6, 1.4)
    if variant == "E3":
        S.sp(prop(PR.marquee_sign, "marquee_retro", "RETRO NIGHT"), 0, 14, z=4.6, anchor="top")
    S.zone(-1.9, -1.3, 2.5, 14)
    S.zone(1.3, 1.9, 2.5, 14)
    S.write()


def banquet(variant, tod):
    retro = variant == "E3"
    S = Set("banquet_hall", variant, tod, clear="#1a1018")
    S.back(tex(palace.hall_back, "hall_back" + ("_retro" if retro else ""), tod, retro=retro), -9, 9, 14, 0, 7.5)
    side = tex(palace.hall_side, "hall_side" + ("_retro" if retro else ""), tod, retro=retro)
    S.lwall(side, -9, -10, 14, 0, 7.5)
    S.rwall(side, 9, -10, 14, 0, 7.5)
    S.ceiling(tex(palace.ceiling_tex, "hall_ceiling" + ("_retro" if retro else ""), tod, retro=retro), -9, 9, -10, 14, 7.5)
    S.floor(tex(palace.marble, "marble_" + ("retro" if retro else "ivory"), tod, base="#2A1A2E" if retro else "#F4ECE0", inlay="#D8B65A"), -9, 9, -10, 14)
    S.extra["reflect"] = 0.28
    ch = prop(PR.chandelier, "chandelier")
    for x, y in ((-4.5, 3), (4.5, 3), (0, 8), (-4.5, 10), (4.5, 10)):
        S.sp(ch, x, y, z=7.3, anchor="top")
        S.glow(x, y, 6.4, 0.6, "#FFE29A", 0.8, 0.05)
    tb = prop(PR.round_table, "table_gold" if retro else "table_white", cloth="#2A1A2E" if retro else "#FFFFFF",
              runner="#D8B65A", flowers=("#D8B65A", "#FFFFFF") if retro else PR.PINKS)
    for x, y in ((-6.0, 2.5), (6.0, 2.5), (-6.5, 7.0), (6.5, 7.0), (-3.6, 10.5), (3.6, 10.5)):
        S.sp(tb, x, y)
        S.glow(x, y, 0.55, 0.15, "#FFB238", 0.9, 0.4)
    if retro:
        S.floor(tex(palace.dance_floor, "dance_floor"), -4, 4, -3, 5, z=0.005, order=-1.5, strips=2)
        S.sp(prop(PR.gold_curtains, "gold_curtains"), 0, 13.2, z=6.2, anchor="top", shadow=False)
        S.sp(prop(PR.marquee_sign, "marquee_retro", "RETRO NIGHT"), 0, 12.8, z=5.9, anchor="top")
        S.sp(prop(PR.disco_ball, "disco_ball"), 0, 2.2, z=7.5, anchor="top")
        for x, c in ((-3, "#FF5FA2"), (0, "#8F6BFF"), (3, "#5FE0D2")):
            S.glow(x, 1.5, 0.05, 1.0, c, 0.45)
        S.glow(0, 2.2, 6.1, 0.5, "#FFFFFF", 0.7, 0.6)
    else:
        S.sp(prop(PR.floral_wall, "floral_wall_wide", 10.0, 4.8), 0, 12.6, shadow=False)
        S.sp(prop(PR.throne_sofa, "throne_sofa"), 0, 11.8)
        urn = prop(PR.flower_urn, "flower_urn")
        for x in (-2.4, 2.4):
            S.sp(urn, x, 11.6, h=1.6)
    S.zone(-7.5, -2.0, 1.0, 11)
    S.zone(2.0, 7.5, 1.0, 11)
    S.write()


def varmala(variant, tod):
    S = Set("varmala_stage", variant, tod)
    sky_and_facade(S, 42)
    S.floor(tex(palace.lawn, "lawn_" + tod, tod), -30, 30, -18, 42)
    S.floor(tex(palace.stage_floor, "stage_floor"), -5, 5, -2.5, 4.5, z=0.005, order=-1.5, strips=2)
    S.sp(prop(PR.floral_wall, "floral_wall"), 0, 3.6, shadow=False)
    pil = prop(PR.palace_pillar, "palace_pillar_" + tod, 4.5, tod)
    for x in (-4.6, 4.6):
        S.sp(pil, x, 3.4)
    S.sp(prop(PR.drape_canopy, "drape_canopy"), 0, 3.2, z=5.0, anchor="top", h=1.6)
    urn = prop(PR.flower_urn, "flower_urn")
    for x, y in ((-3.6, 1.6), (3.6, 1.6), (-3.0, -1.6), (3.0, -1.6)):
        S.sp(urn, x, y)
    S.zone(-10, -5.2, 1.0, 14)
    S.zone(5.2, 10, 1.0, 14)
    S.write()


def mandap(variant, tod):
    S = Set("mandap", variant, tod)
    sky_and_facade(S, 34)
    S.floor(tex(palace.courtyard, "courtyard_" + tod, tod), -25, 25, -18, 34)
    S.floor(tex(palace.rangoli_floor, "rangoli_" + tod, tod), -2.6, 2.6, -2.2, 3.0, z=0.004, order=-1.5, strips=2)
    pil = prop(PR.mandap_pillar, "mandap_pillar")
    for x, y in ((-1.9, -1.1), (1.9, -1.1), (-1.9, 1.9), (1.9, 1.9)):
        S.sp(pil, x, y)
    S.sp(prop(PR.mandap_canopy, "mandap_canopy"), 0, 1.9, z=3.35, anchor="top", shadow=False)
    S.sp(prop(PR.mandap_canopy, "mandap_canopy"), 0, -1.1, z=3.35, anchor="top", shadow=False)
    S.sp(prop(PR.havan_kund, "havan_kund"), 0, 1.1)
    S.glow(0, 1.1, 0.75, 0.28, "#FF9A2E", 0.75, 0.6)
    pool(S, 0, 1.1, 2.0, "#FF9A2E")
    dy = prop(PR.diya_stand, "diya_stand")
    for x, y in ((-3.2, 0.5), (3.2, 0.5), (-3.2, -2.5), (3.2, -2.5)):
        S.sp(dy, x, y)
        S.glow(x, y, 0.78, 0.12, "#FFB238", 1.0, 0.4)
    lamps(S, [(-6, 5), (6, 5), (-9, 12), (9, 12)], tod)
    S.zone(-10, -3.5, 2.5, 14)
    S.zone(3.5, 10, 2.5, 14)
    S.write()


# ================================================================================================= casual sets
def restaurant(variant="C", tod="night"):
    S = Set("restaurant", variant, tod, kind="casual", clear="#1a0f0c")
    S.back(tex(CA.resto_back, "resto_back"), -6, 6, 6, 0, 4.2)
    S.lwall(tex(CA.resto_side, "resto_side_l"), -6, -8, 6, 0, 4.2)
    S.rwall(tex(CA.resto_side, "resto_side_r", seed=2), 6, -8, 6, 0, 4.2)
    S.ceiling(tex(CA.wood_ceiling, "wood_ceiling"), -6, 6, -8, 6, 4.2)
    S.floor(tex(CA.wood_floor, "wood_floor"), -6, 6, -8, 6)
    S.extra["couple"] = {"z": -0.45, "seated": True, "clip_y": 0.0}
    S.sp(prop(CA.booth_back, "booth_back"), 0, 0.45)
    S.sp(prop(CA.resto_table, "resto_table"), 0, -0.55)
    S.glow(0, -0.55, 0.86, 0.05, "#FFB238", 0.8, 0.5)
    lamp = prop(CA.pendant_lamp, "pendant_lamp")
    for x, y in ((0, -0.4), (-3.4, 2.4), (3.4, 2.4), (-3.4, 4.6), (3.4, 4.6)):
        S.sp(lamp, x, y, z=4.2, anchor="top", shadow=False)
        S.glow(x, y, 3.0, 0.3, "#FFD27A", 0.9, 0.05)
        pool(S, x, y, 1.6)
    tb = prop(CA.resto_table, "resto_table")
    bb = prop(CA.booth_back, "booth_back")
    spots = []
    for x, y in ((-3.4, 2.4), (3.4, 2.4), (-3.4, 4.6), (3.4, 4.6)):
        S.sp(bb, x, y + 0.9)
        S.sp(tb, x, y)
        S.glow(x, y, 0.86, 0.05, "#FFB238", 0.8, 0.5)
        spots += [[x - 0.42, y + 0.55, -0.45], [x + 0.42, y + 0.55, -0.45]]
    S.extra["crowd_spots"] = spots
    S.sp(prop(CA.monstera, "monstera"), -5.2, 0.5)
    S.sp(prop(CA.monstera, "monstera"), 5.2, 5.2, flip=True)
    S.sp(prop(CA.chalkboard, "chalkboard"), 4.9, 0.8)
    S.sp(prop(CA.counter, "counter"), -4.2, 5.4)
    S.write()


def cinema(variant="C", tod="night"):
    S = Set("cinema", variant, tod, kind="casual", clear="#0b0508")
    S.back(tex(CA.cinema_back, "cinema_back"), -8, 8, 9.5, 0, 7.0)
    side = tex(CA.cinema_side, "cinema_side")
    S.lwall(side, -8, -4, 9.5, 0, 7.0)
    S.rwall(side, 8, -4, 9.5, 0, 7.0)
    S.ceiling(tex(CA.dark_ceiling, "dark_ceiling"), -8, 8, -4, 9.5, 7.0)
    S.floor(tex(CA.carpet, "cinema_carpet"), -8, 8, -4, 9.5)
    S.extra["couple"] = {"z": -0.42, "seated": True, "clip_y": 0.0}
    back, front = prop(CA.seat_row_back, "seat_row_back"), prop(CA.seat_row_front, "seat_row_front")
    spots = []
    rnd_pat = [0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1]
    for r in range(7):
        y, z = r * 1.25, r * 0.32
        S.sp(back, 0, y + 0.32, z=z, shadow=False)
        S.sp(front, 0, y - 0.32, z=z - 0.45, shadow=False)
        if r:
            S.planes.append({"img": tex(CA.carpet, "cinema_carpet"), "p00": [-8, y + 0.62, z], "p10": [8, y + 0.62, z], "p01": [-8, y - 0.62, z], "order": -1.1 - r * 0.01})
        for k in range(-8, 8):
            x = 0.42 + k * 0.84
            if abs(x) > 7 or (r <= 2 and abs(x) < 1):        # nobody sits right behind the couple (heads in the close-ups)
                continue
            if rnd_pat[(k + r * 3) % len(rnd_pat)]:
                spots.append([x, y, z - 0.42])
    S.extra["crowd_spots"] = spots
    S.sp(prop(CA.popcorn, "popcorn"), 0.0, -0.3, z=0.08, shadow=False)
    S.sp(prop(CA.soda, "soda_t"), -0.84, -0.3, z=0.1, shadow=False)
    S.sp(prop(CA.soda, "soda_p", col="#FF7A9C"), 0.84, -0.3, z=0.1, shadow=False)
    S.glow(0, 9.4, 6.0, 0.45, "#FFF2C4", 1.0, 0.3)
    for x in (-7.9, 7.9):
        for y in (1, 4.5, 8):
            S.glow(x, y, 2.2, 0.25, "#FFD27A", 0.6)
    S.extra["screen_light"] = True
    S.write()


def cinema_screen(variant="C", tod="night"):
    """the reverse shot: from behind the audience towards the screen (the couple is not in this shot)"""
    S = Set("cinema_screen", variant, tod, kind="casual", clear="#0b0508")
    S.back(tex(CA.screen_tex, "screen_trailer", ("NOW SHOWING", "ABHISHEK  &  VIDHI", "A LOVE STORY  ·  @FLATFRAMEDOCS")), -4.6, 4.6, 10, 1.4, 5.4)
    S.back(tex(CA.cinema_back, "cinema_screen_wall", projector=False), -8, 8, 10.2, 0, 7.0, order=10.2)
    side = tex(CA.cinema_side, "cinema_side")
    S.lwall(side, -8, -4, 10.5, 0, 7.0)
    S.rwall(side, 8, -4, 10.5, 0, 7.0)
    S.ceiling(tex(CA.dark_ceiling, "dark_ceiling"), -8, 8, -4, 10.5, 7.0)
    S.floor(tex(CA.carpet, "cinema_carpet"), -8, 8, -4, 10.5)
    sb = prop(CA.seat_backs_from_behind, "seat_backs_behind")
    for r in range(5):
        S.sp(sb, 0, 1.0 + r * 1.25, z=-r * 0.3, shadow=False)
    S.glow(0, 9.9, 3.4, 1.2, "#8A7BFF", 0.12)
    S.extra["couple"] = {"hidden": True}
    S.extra["view"] = {"look": [0.0, 10.0, 3.3], "dist": 12.5, "h": 2.4, "lens": 24.0}
    S.write()


def boutique(variant="C", tod="day"):
    S = Set("boutique", variant, tod, kind="casual", clear="#f6e6ea")
    S.back(tex(CA.boutique_back, "boutique_back"), -6, 6, 6, 0, 4.6)
    S.lwall(tex(CA.boutique_side, "boutique_side_l"), -6, -8, 6, 0, 4.6)
    S.rwall(tex(CA.boutique_side, "boutique_side_r", seed=5), 6, -8, 6, 0, 4.6)
    S.ceiling(tex(CA.white_ceiling, "white_ceiling"), -6, 6, -8, 6, 4.6)
    S.floor(tex(CA.boutique_floor, "boutique_floor"), -6, 6, -8, 6)
    S.extra["reflect"] = 0.18
    for x, col, b in ((-4.0, "#C8102E", "#E8B64C"), (0.0, "#BDE6CF", "#E8467C"), (4.0, "#E6D3A3", "#1E1B1E")):
        S.sp(prop(CA.mannequin, "mannequin_" + col.strip("#"), col, b), x, 5.4)
    S.sp(prop(CA.clothes_rack, "rack_1"), -4.4, 2.0)
    S.sp(prop(CA.clothes_rack, "rack_2", seed=4), 4.6, 2.6)
    S.sp(prop(CA.mirror, "mirror"), -2.4, 3.6)
    S.sp(prop(CA.pouf_sofa, "pouf_sofa"), 2.2, 3.8)
    S.sp(prop(CA.shopping_bags, "shopping_bags"), 1.25, -0.2)
    ch = prop(PR.chandelier, "chandelier")
    for x, y in ((0, 1.5), (-3, 4), (3, 4)):
        S.sp(ch, x, y, z=4.6, anchor="top", h=1.3, shadow=False)
        S.glow(x, y, 3.8, 0.4, "#FFF2C4", 0.6)
    S.zone(-5, -2.5, 0.8, 4.5)
    S.zone(2.8, 5.2, 0.5, 2.0)
    S.write()


# ================================================================================================= Valentine's Week
def rose_garden(variant="V", tod="day"):
    """Rose Day / Propose Day / Promise Day / Hug Day: a rose garden with a heart-of-roses photo frame"""
    S = Set("rose_garden", variant, tod, kind="casual", clear="#7EC3F0")
    S.back(tex(VA.garden_back, "val_garden_back"), -45, 45, 24, 0, 18)
    S.floor(tex(VA.garden_floor, "val_garden_floor"), -20, 20, -10, 26)
    S.lwall(tex(VA.hedge_side, "val_hedge_l"), -9, -10, 24, 0, 2.2)
    S.rwall(tex(VA.hedge_side, "val_hedge_r", seed=5), 9, -10, 24, 0, 2.2)
    S.sp(prop(VA.heart_frame, "val_heart_frame"), 0, 2.3)
    S.sp(prop(VA.bench, "val_bench"), -2.9, 1.7)
    S.sp(prop(VA.rose_cart, "val_rose_cart"), 3.7, 3.3)
    S.sp(prop(VA.balloon_bunch, "val_balloons"), -4.7, 3.8)
    S.sp(prop(VA.balloon_bunch, "val_balloons_2", seed=5), 6.2, 7.5)
    for i, (x, y) in enumerate(((-2.0, 4.6), (2.0, 5.2), (-2.2, 8.0), (2.2, 8.6), (-2.2, 12.0), (2.3, 12.5), (-6.5, 1.0), (6.8, 1.5),
                                (-7.5, 6.0), (7.4, 10.5))):
        S.sp(prop(VA.rose_bush, "val_rose_bush_%d" % (i % 3), seed=i % 3, h=(1.0, 1.25, 0.9)[i % 3]), x, y)
    lp = prop(PR.lamp_post, "lamp_post_day", "day")
    for x, y in ((-3.3, 6.0), (3.3, 6.0), (-3.3, 13.0), (3.3, 13.0)):
        S.sp(lp, x, y)
    S.zone(-8, -3.2, 4.5, 15)
    S.zone(3.4, 8, 5.5, 15)
    S.write()


def rooftop(variant="V", tod="night"):
    """Propose night / Kiss Day / Valentine's Day: a private rooftop over the city, candles and a petal heart"""
    S = Set("rooftop", variant, tod, kind="casual", clear="#0E1033")
    S.back(tex(VA.rooftop_back, "val_rooftop_back"), -60, 60, 34, -12, 20)
    S.back(tex(VA.railing, "val_railing"), -10, 10, 7.0, 0, 1.15)
    S.lwall(tex(VA.parapet, "val_parapet_l"), -10, -8, 7.0, 0, 1.15)
    S.rwall(tex(VA.parapet, "val_parapet_r", seed=4), 10, -8, 7.0, 0, 1.15)
    S.floor(tex(VA.deck_floor, "val_deck", 20.0, 15.0), -10, 10, -8, 7.0)
    S.floor(tex(VA.petal_heart, "val_petal_heart"), -1.7, 1.7, -1.3, 1.9, z=0.004, order=-1.5, strips=1)
    pole = prop(VA.string_light_pole, "val_light_pole")
    for x, y in ((-4.6, 0.0), (4.6, 0.0), (-4.6, 5.6), (4.6, 5.6)):
        S.sp(pole, x, y)
    can = prop(VA.light_canopy, "val_light_canopy", 9.2)
    for y in (1.0, 3.0, 5.2):
        S.sp(can, 0, y, z=3.05, anchor="top", shadow=False)
        for x in range(-4, 5, 2):
            S.glow(x, y, 2.6, 0.12, "#FFE29A", 0.7, 0.1)
    cnd = prop(VA.candles, "val_candles")
    for x, y in ((-1.95, 0.2), (1.95, 0.35), (-1.3, 1.7), (1.3, 1.75), (0.0, 2.15), (-0.9, -1.0), (0.9, -1.0)):
        S.sp(cnd, x, y, shadow=False)
        S.glow(x, y, 0.3, 0.06, "#FFB238", 0.9, 0.5)
        pool(S, x, y, 0.6, "#FFB238")
    lan = prop(VA.lantern, "val_lantern")
    for x, y in ((-2.7, -0.3), (2.8, -0.2), (-3.5, 3.0), (3.6, 3.2)):
        S.sp(lan, x, y)
        S.glow(x, y, 0.3, 0.1, "#FFD27A", 0.9, 0.3)
        pool(S, x, y, 0.9, "#FFC861")
    S.sp(prop(VA.cake_table, "val_cake_table"), 2.4, 1.3)
    S.glow(2.4, 1.3, 1.0, 0.05, "#FFB238", 0.6, 0.4)
    S.sp(prop(VA.cushion_pair, "val_cushions"), -2.5, 2.4)
    S.sp(prop(VA.balloon_bunch, "val_balloons"), -3.8, 4.6)
    S.sp(prop(VA.balloon_bunch, "val_balloons_2", seed=5), 4.1, 4.2)
    S.sp(prop(VA.neon_sign, "val_neon_youme"), -5.8, 6.7, z=1.15)
    S.glow(-5.8, 6.7, 1.7, 0.6, "#FF5FA2", 0.5)
    S.write()


def gift_shop(variant="V", tod="day"):
    """Teddy Day / Chocolate Day: a pink gift shop - plush teddies, heart chocolate boxes, roses, cards"""
    S = Set("gift_shop", variant, tod, kind="casual", clear="#f6e6ea")
    S.back(tex(VA.shop_back, "val_shop_back"), -6, 6, 6, 0, 4.6)
    S.lwall(tex(VA.shop_side, "val_shop_side_l"), -6, -8, 6, 0, 4.6)
    S.rwall(tex(VA.shop_side, "val_shop_side_r", seed=7), 6, -8, 6, 0, 4.6)
    S.ceiling(tex(CA.white_ceiling, "white_ceiling"), -6, 6, -8, 6, 4.6)
    S.floor(tex(VA.checker_floor, "val_checker"), -6, 6, -8, 6)
    S.extra["reflect"] = 0.14
    S.sp(prop(VA.giant_teddy, "val_giant_teddy"), 3.7, 2.9)
    S.sp(prop(VA.rose_buckets, "val_rose_buckets"), -3.9, 2.3)
    S.sp(prop(VA.choco_tower, "val_choco_tower"), 2.0, 4.7)
    S.sp(prop(VA.card_rack, "val_card_rack"), -4.9, 4.6)
    S.sp(prop(VA.balloon_bunch, "val_balloons"), 5.0, 5.0)
    S.sp(prop(VA.balloon_bunch, "val_balloons_2", seed=5), -1.6, 5.3)
    gar = prop(VA.heart_garland, "val_heart_garland")
    for y in (1.2, 3.6):
        S.sp(gar, 0, y, z=4.6, anchor="top", shadow=False)
    ch = prop(PR.chandelier, "chandelier")
    for x, y in ((-3, 2.4), (3, 4.4)):
        S.sp(ch, x, y, z=4.6, anchor="top", h=1.1, shadow=False)
        S.glow(x, y, 3.8, 0.4, "#FFF2C4", 0.6)
    S.zone(-5, -2.6, 0.8, 4.5)
    S.zone(2.6, 5.2, 4.0, 5.2)
    S.write()


def valentine_cafe(variant="V", tod="night"):
    """Chocolate Day / Valentine's dinner: the restaurant dressed for the week (seated, a table for two)"""
    S = Set("valentine_cafe", variant, tod, kind="casual", clear="#1a0f0c")
    S.back(tex(VA.cafe_back, "val_cafe_back"), -6, 6, 6, 0, 4.2)
    S.lwall(tex(VA.cafe_side, "val_cafe_side_l"), -6, -8, 6, 0, 4.2)
    S.rwall(tex(VA.cafe_side, "val_cafe_side_r", seed=2), 6, -8, 6, 0, 4.2)
    S.ceiling(tex(CA.wood_ceiling, "wood_ceiling"), -6, 6, -8, 6, 4.2)
    S.floor(tex(CA.wood_floor, "wood_floor"), -6, 6, -8, 6)
    S.extra["couple"] = {"z": -0.45, "seated": True, "clip_y": 0.0}
    bb = prop(CA.booth_back, "booth_back_red", col="#C8102E")
    S.sp(bb, 0, 0.45)
    S.sp(prop(CA.resto_table, "resto_table"), 0, -0.55)
    S.glow(0, -0.55, 0.86, 0.05, "#FFB238", 0.8, 0.5)
    lamp = prop(CA.pendant_lamp, "pendant_lamp")
    for x, y in ((0, -0.4), (-3.4, 2.4), (3.4, 2.4), (-3.4, 4.6), (3.4, 4.6)):
        S.sp(lamp, x, y, z=4.2, anchor="top", shadow=False)
        S.glow(x, y, 3.0, 0.3, "#FFD27A", 0.9, 0.05)
        pool(S, x, y, 1.6)
    tb = prop(CA.resto_table, "resto_table")
    spots = []
    for x, y in ((-3.4, 2.4), (3.4, 2.4), (-3.4, 4.6), (3.4, 4.6)):
        S.sp(bb, x, y + 0.9)
        S.sp(tb, x, y)
        S.glow(x, y, 0.86, 0.05, "#FFB238", 0.8, 0.5)
        spots += [[x - 0.42, y + 0.55, -0.45], [x + 0.42, y + 0.55, -0.45]]
    S.extra["crowd_spots"] = spots
    S.sp(prop(VA.balloon_bunch, "val_balloons"), -1.75, 1.0)
    S.sp(prop(VA.balloon_bunch, "val_balloons_2", seed=5), 1.85, 1.1)
    gar = prop(VA.heart_garland, "val_heart_garland")
    for y in (1.6, 4.0):
        S.sp(gar, 0, y, z=4.2, anchor="top", shadow=False)
    S.sp(prop(VA.neon_sign, "val_neon_youme"), 0, 5.85, z=2.55, shadow=False)
    S.glow(0, 5.8, 3.0, 0.4, "#FF5FA2", 0.4)
    S.sp(prop(CA.monstera, "monstera"), -5.2, 0.5)
    S.sp(prop(VA.rose_buckets, "val_rose_buckets"), 4.9, 0.9)
    S.write()


# ================================================================================================= festivals
def living_room(S, tod, xmas=False):
    S.back(tex(FE.living_back, "fest_living_back_%s%s" % (tod, "_xmas" if xmas else ""), tod, xmas=xmas), -6, 6, 6, 0, 4.2)
    S.lwall(tex(FE.living_side, "fest_living_side_" + tod, tod=tod), -6, -8, 6, 0, 4.2)
    S.rwall(tex(FE.living_side, "fest_living_side_" + tod, tod=tod), 6, -8, 6, 0, 4.2)
    S.ceiling(tex(CA.white_ceiling, "white_ceiling"), -6, 6, -8, 6, 4.2)
    S.floor(tex(FE.tile_floor, "fest_tile_floor"), -6, 6, -8, 6)
    S.sp(prop(FE.sofa, "fest_sofa"), 0, 1.7)
    S.sp(prop(FE.side_table, "fest_side_table"), -2.1, 1.0)
    S.sp(prop(CA.monstera, "monstera"), 3.6, 3.8, flip=True)


def home(variant="F", tod="day"):
    """a living room by day: birthdays, Women's Day, Good Friday, Easter, Gudi Padwa, Ram Navami, Mahavir Jayanti"""
    S = Set("home", variant, tod, kind="casual", clear="#f3e6d3")
    living_room(S, tod)
    S.sp(prop(FE.floor_lamp, "fest_floor_lamp"), 2.5, 1.6)
    S.sp(prop(CA.monstera, "monstera"), -4.6, 3.0)
    S.zone(-5, -3, 2.5, 5)
    S.write()


def christmas_home(variant="F", tod="night"):
    S = Set("christmas_home", variant, tod, kind="casual", clear="#1a0f0c")
    living_room(S, tod, xmas=True)
    S.sp(prop(FE.xmas_tree, "fest_xmas_tree"), 2.4, 1.9)
    for x in range(0, 5):
        S.glow(1.9 + x * 0.25, 1.9, 0.8 + x * 0.35, 0.12, "#FFE29A", 0.8, 0.3)
    S.glow(2.4, 1.9, 2.55, 0.2, "#FFD23F", 1.0, 0.2)
    S.sp(prop(FE.presents, "fest_presents"), 2.2, 1.2)
    S.sp(prop(FE.floor_lamp, "fest_floor_lamp"), -3.6, 2.6)
    S.glow(-3.6, 2.6, 1.6, 0.3, "#FFD27A", 0.8)
    S.glow(-3.6, 6.0, 0.6, 0.6, "#FF9A3A", 0.7, 0.4)
    S.zone(-5, -3.2, 3.0, 5)
    S.write()


def kite_terrace(variant="F", tod="day"):
    """Uttarayan / Sankranti / Republic Day: a rooftop under a sky full of kites"""
    S = Set("kite_terrace", variant, tod, kind="casual", clear="#7EC3F0")
    S.back(tex(FE.terrace_back, "fest_terrace_back"), -60, 60, 34, -10, 26)
    S.back(tex(FE.parapet_wall, "fest_parapet_back", 20.0, seed=7), -10, 10, 7.0, 0, 1.1)
    S.lwall(tex(FE.parapet_wall, "fest_parapet_l"), -10, -8, 7.0, 0, 1.1)
    S.rwall(tex(FE.parapet_wall, "fest_parapet_r", seed=5), 10, -8, 7.0, 0, 1.1)
    S.floor(tex(FE.terrace_floor, "fest_terrace_floor"), -10, 10, -8, 7.0)
    S.sp(prop(FE.water_tank, "fest_water_tank"), -4.8, 5.4)
    S.sp(prop(FE.kite_table, "fest_kite_table"), 2.6, 1.6)
    S.sp(prop(FE.speaker, "fest_speaker"), -2.8, 2.2)
    S.sp(prop(FE.speaker, "fest_speaker"), 5.6, 4.8, flip=True)
    S.zone(-8, -3.5, 3, 6.5)
    S.zone(3.8, 8, 3.5, 6.5)
    S.write()


def holi_gali(variant="F", tod="day"):
    S = Set("holi_gali", variant, tod, kind="casual", clear="#9FD8F5")
    S.back(tex(FE.gali_back, "fest_gali_back"), -10, 10, 9, 0, 8)
    S.lwall(tex(FE.gali_back, "fest_gali_side_l", 22.0, 8.0, side=True, seed=6), -5, -10, 9, 0, 8)
    S.rwall(tex(FE.gali_back, "fest_gali_side_r", 22.0, 8.0, side=True, seed=8), 5, -10, 9, 0, 8)
    S.floor(tex(FE.lane_floor, "fest_lane_holi"), -5, 5, -10, 9)
    S.sp(prop(FE.gulal_table, "fest_gulal_table"), 2.3, 1.6)
    S.sp(prop(FE.water_drum, "fest_water_drum"), -2.4, 1.9)
    S.sp(prop(FE.holi_balloons, "fest_holi_balloons"), -1.9, 0.9)
    S.zone(-4.2, -1.6, 3, 8)
    S.zone(1.6, 4.2, 3.5, 8)
    S.write()


def party_terrace(variant="F", tod="night"):
    """New Year's Eve, birthdays, Lohri, Holika Dahan: a winter party rooftop with a bonfire"""
    S = Set("party_terrace", variant, tod, kind="casual", clear="#0E1033")
    S.back(tex(VA.rooftop_back, "val_rooftop_back"), -60, 60, 34, -12, 20)
    S.back(tex(VA.railing, "val_railing"), -10, 10, 7.0, 0, 1.15)
    S.lwall(tex(VA.parapet, "val_parapet_l"), -10, -8, 7.0, 0, 1.15)
    S.rwall(tex(VA.parapet, "val_parapet_r", seed=4), 10, -8, 7.0, 0, 1.15)
    S.floor(tex(VA.deck_floor, "val_deck", 20.0, 15.0), -10, 10, -8, 7.0)
    pole = prop(VA.string_light_pole, "val_light_pole")
    for x, y in ((-4.6, 0.0), (4.6, 0.0), (-4.6, 5.6), (4.6, 5.6)):
        S.sp(pole, x, y)
    can = prop(VA.light_canopy, "val_light_canopy", 9.2)
    for y in (1.0, 3.0, 5.2):
        S.sp(can, 0, y, z=3.05, anchor="top", shadow=False)
        for x in range(-4, 5, 2):
            S.glow(x, y, 2.6, 0.12, "#FFE29A", 0.7, 0.1)
    S.sp(prop(FE.party_sign, "fest_party_sign"), 0, 6.6, z=1.15, shadow=False)
    S.sp(prop(FE.bonfire, "fest_bonfire"), -2.7, 1.8)
    S.glow(-2.7, 1.8, 0.7, 0.5, "#FF8A2A", 1.3, 0.6)
    pool(S, -2.7, 1.8, 1.8, "#FF9A3A")
    S.sp(prop(FE.party_cake_table, "fest_party_cake"), 2.6, 1.6)
    S.sp(prop(FE.dj_table, "fest_dj_table"), 4.6, 3.8)
    S.glow(4.6, 3.8, 1.2, 0.4, "#8338EC", 0.6)
    gold = ("#E3B94F", "#FFFFFF", "#C9CED8", "#1A1A22", "#F6D77A")
    S.sp(prop(VA.balloon_bunch, "fest_balloons_gold", cols=gold, seed=3), -4.6, 4.6)
    S.sp(prop(VA.balloon_bunch, "fest_balloons_gold2", cols=gold, seed=8), 2.4, 6.0)
    S.zone(-8, -4, 2.5, 6)
    S.zone(3.2, 8, 1.0, 3.0)
    S.write()


def eid_lane(variant="F", tod="night"):
    """Ramzan iftar, Chand Raat, Eid: an old lane at dusk under lanterns, a crescent moon"""
    S = Set("eid_lane", variant, tod, kind="casual", clear="#2A1F5A")
    S.back(tex(FE.eid_back, "fest_eid_back"), -30, 30, 16, -2, 18)
    S.lwall(tex(FE.eid_side, "fest_eid_side_l"), -5, -8, 16, 0, 6)
    S.rwall(tex(FE.eid_side, "fest_eid_side_r", seed=6), 5, -8, 16, 0, 6)
    S.floor(tex(FE.lane_floor, "fest_lane_plain", holi=False), -5, 5, -8, 16)
    ls = prop(FE.lantern_string, "fest_lantern_string")
    for y in (1.5, 4.5, 8.0):
        S.sp(ls, 0, y, z=4.2, anchor="top", shadow=False)
        for x in range(-3, 4, 2):
            S.glow(x, y, 3.6, 0.15, "#FFD27A", 0.8, 0.2)
    S.sp(prop(FE.sweets_stall, "fest_sweets_stall"), -3.2, 3.2)
    S.sp(prop(FE.iftar_table, "fest_iftar_table"), 2.5, 1.5)
    lan = prop(VA.lantern, "val_lantern")
    for x, y in ((-2.0, 0.4), (2.0, 0.2)):
        S.sp(lan, x, y)
        S.glow(x, y, 0.3, 0.1, "#FFD27A", 0.9, 0.3)
        pool(S, x, y, 0.9, "#FFC861")
    S.zone(-4.5, -1.6, 4, 12)
    S.zone(1.6, 4.5, 4, 12)
    S.write()


def chai_tapri(variant="C", tod="night"):
    """date life (evening): a street-corner chai stall and a chaat cart - chai, samose, golgappe, the bill"""
    S = Set("chai_tapri", variant, tod, kind="casual", clear="#3C3F7A")
    EV.chai_tapri(S, tex, prop, FE, PR)
    S.write()


def park(variant="C", tod="day"):
    """date life (day): a city park - trees, a fountain, flower beds, a kulfi cart, benches"""
    S = Set("park", variant, tod, kind="casual", clear="#7EC3F0")
    EV.park(S, tex, prop, VA, PR)
    S.write()


# ---------------------------------------------------------------------- the wide world (Dec 2026): world_out / world_in
def cricket_ground(variant="C", tod="day"):
    """a club cricket ground (day): stumps, sightscreen, scoreboard, small stands"""
    S = Set("cricket_ground", variant, tod, kind="casual", clear="#7EC3F0")
    WO.cricket_ground(S, tex, prop, VA, PR)
    S.write()


def football_ground(variant="C", tod="day"):
    """a football turf (day): a goal with a net, corner flags, lines, a stand"""
    S = Set("football_ground", variant, tod, kind="casual", clear="#7EC3F0")
    WO.football_ground(S, tex, prop, VA, PR)
    S.write()


def stadium_stands(variant="C", tod="night"):
    """in the stands at a floodlit match (night): railing, seats, the bright field"""
    S = Set("stadium_stands", variant, tod, kind="casual", clear="#0E1033")
    WO.stadium_stands(S, tex, prop, VA, PR)
    S.write()


def beach(variant="C", tod="day"):
    """a beach (day): sand, sea, palms, umbrella, deck chairs, a coconut shack"""
    S = Set("beach", variant, tod, kind="casual", clear="#7EC3F0")
    WO.beach(S, tex, prop, VA, PR)
    S.write()


def beach_sunset(variant="C", tod="sunset"):
    """the same beach at golden hour: the sun low over the sea, a gold path on the water"""
    S = Set("beach_sunset", variant, tod, kind="casual", clear="#F2786A")
    WO.beach(S, tex, prop, VA, PR, tod=tod)
    S.write()


def cruise_deck(variant="C", tod="day"):
    """a cruise ship deck (day): railing, pool, deck chairs, lifebuoys, the funnel"""
    S = Set("cruise_deck", variant, tod, kind="casual", clear="#7EC3F0")
    WO.cruise_deck(S, tex, prop, VA, PR)
    S.write()


def bus_stop(variant="C", tod="day"):
    """a city bus stop (day): the shelter, a bus pulling in, the road"""
    S = Set("bus_stop", variant, tod, kind="casual", clear="#7EC3F0")
    WO.bus_stop(S, tex, prop, VA, PR)
    S.write()


def road_trip(variant="C", tod="day"):
    """a highway pull-over (day): their car, a sports bike, hills, far snow peaks"""
    S = Set("road_trip", variant, tod, kind="casual", clear="#7EC3F0")
    WO.road_trip(S, tex, prop, VA, PR)
    S.write()


def mountain_trail(variant="C", tod="day"):
    """a Himalayan-style trail (day): pines, snow peaks, prayer flags, signpost"""
    S = Set("mountain_trail", variant, tod, kind="casual", clear="#7EC3F0")
    WO.mountain_trail(S, tex, prop, VA, PR)
    S.write()


def glacier(variant="C", tod="day"):
    """a snowfield under ice peaks (day): tent, ice blocks, a snowman"""
    S = Set("glacier", variant, tod, kind="casual", clear="#BFE4F7")
    WO.glacier(S, tex, prop, VA, PR)
    S.write()


def kitchen(variant="C", tod="day"):
    """their kitchen (day): stove, pressure cooker, fridge, spice rack"""
    S = Set("kitchen", variant, tod, kind="casual", clear="#f3e6d3")
    WI.kitchen(S, tex, prop, CA)
    S.write()


def bedroom(variant="C", tod="night"):
    """their bedroom (night): bed, lamps, wardrobe, fairy lights"""
    S = Set("bedroom", variant, tod, kind="casual", clear="#1a0f0c")
    WI.bedroom(S, tex, prop, CA)
    S.write()


def prayer_room(variant="C", tod="day"):
    """the home mandir (day): Ganpati Bappa's murti, diyas, torans, rangoli"""
    S = Set("prayer_room", variant, tod, kind="casual", clear="#f3e6d3")
    WI.prayer_room(S, tex, prop, CA)
    S.write()


def office(variant="C", tod="day"):
    """an open office (day): desks, monitors, whiteboard, coffee machine"""
    S = Set("office", variant, tod, kind="casual", clear="#EEF2F7")
    WI.office(S, tex, prop, CA)
    S.write()


def casino_lounge(variant="C", tod="night"):
    """a game lounge on a cruise (night): card table, roulette, neon"""
    S = Set("casino_lounge", variant, tod, kind="casual", clear="#1a0f0c")
    WI.casino_lounge(S, tex, prop, CA)
    S.write()


def hand_props():
    """the props they hold (rose, bouquet, ring box, chocolates, teddy, kite, pichkari, diya...) -> assets/sets/props/hand/"""
    out = {}
    for name, (fn, kw) in (list(VA.HAND_PROPS.items()) + list(FE.HAND_PROPS.items()) + list(EV.HAND_PROPS.items()) +
                           list(WO.HAND_PROPS.items()) + list(WI.HAND_PROPS.items())):
        sp = fn(**kw)
        path = os.path.join(OUT, "props", "hand", name + ".png")
        if not os.path.exists(path) or REBUILD:
            sp.save(path)
        out[name] = {"img": os.path.relpath(path, REPO), "w_m": round(sp.w, 4), "h_m": round(sp.h, 4)}
    print("hand props: %d" % len(out))
    return out


REBUILD = "--rebuild" in sys.argv


def main(args):
    only = [a for a in args if not a.startswith("--")]
    jobs = [("lawn", lambda: palace_lawn("E1", "night")), ("lawn", lambda: palace_lawn("E2", "day")),
            ("lawn", lambda: palace_lawn("E4", "day")),
            ("courtyard", lambda: palace_courtyard("E1", "night")), ("courtyard", lambda: palace_courtyard("E5", "night")),
            ("gate", lambda: palace_gate("E2", "day")), ("gate", lambda: palace_gate("E4", "day")),
            ("corridor", lambda: corridor("E3", "night")),
            ("banquet", lambda: banquet("E3", "night")), ("banquet", lambda: banquet("E5", "night")),
            ("varmala", lambda: varmala("E4", "day")), ("mandap", lambda: mandap("E5", "night")),
            ("restaurant", restaurant), ("cinema", cinema), ("cinema", cinema_screen), ("boutique", boutique),
            ("valentine rose_garden", rose_garden), ("valentine rooftop", rooftop), ("valentine gift_shop", gift_shop),
            ("valentine cafe", valentine_cafe), ("valentine festival everyday world hand_props", hand_props),
            ("festival home", home), ("festival christmas", christmas_home), ("festival kite", kite_terrace),
            ("festival holi", holi_gali), ("festival party", party_terrace), ("festival eid", eid_lane),
            ("everyday chai_tapri", chai_tapri), ("everyday park", park),
            ("world cricket_ground", cricket_ground), ("world football_ground", football_ground), ("world stadium_stands", stadium_stands), ("world beach", beach), ("world beach_sunset", beach_sunset), ("world cruise_deck", cruise_deck), ("world bus_stop", bus_stop), ("world road_trip", road_trip), ("world mountain_trail", mountain_trail), ("world glacier", glacier), ("world kitchen", kitchen), ("world bedroom", bedroom), ("world prayer_room", prayer_room), ("world office", office), ("world casino_lounge", casino_lounge)]
    for key, fn in jobs:
        if not only or any(o in key for o in only):
            fn()


if __name__ == "__main__":
    main(sys.argv[1:])
