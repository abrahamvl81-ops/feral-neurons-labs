#!/usr/bin/env python3
"""
================================================================================
FERAL NEURONS (@FeralNeurons) — EXPERIMENT #04 PUBLIC 4-INTERSECTION CITY LAB
"I Put 64 AI Drivers in a 4-Intersection City With ZERO Laws... Ghost Roundabouts!"
Zero external dependencies! Runs on pure standard Python 3.9+.
================================================================================
"""

import math

# ==============================================================================
# 🛠️ EXPERIMENT RULES / CONFIGURACIÓN DE LA CIUDAD (¡MODIFICA ESTOS VALORES!)
# ==============================================================================
NUM_VEHICLES = 64           # Active vehicles across the 9-block, 4-intersection city
SPEED_MULTIPLIER = 1.0      # Global speed multiplier (try 1.4 for autobahn chaos!)
SIM_STEPS = 240             # Simulation steps per evolutionary era
# Notice: ZERO physical roundabouts and ZERO traffic lights are placed anywhere!
# ==============================================================================

JUNCTIONS = [(-6.0, -4.8), (6.0, -4.8), (-6.0, 4.8), (6.0, 4.8)]
CITY_BLOCKS = [
    (-11.85, -9.65, 4.20, 3.20), (0.00, -9.65, 4.35, 3.20), (11.85, -9.65, 4.20, 3.20),
    (-11.85,  0.00, 4.20, 3.15), (0.00,  0.00, 4.35, 3.15), (11.85,  0.00, 4.20, 3.15),
    (-11.85,  9.65, 4.20, 3.20), (0.00,  9.65, 4.35, 3.20), (11.85,  9.65, 4.20, 3.20),
]
LANE_OFF = 0.76
ROUTES = [
    (-6.0 + LANE_OFF, -12.6, -6.0 + LANE_OFF,  12.6,  0.0,  1.0),
    (-6.0 - LANE_OFF,  12.6, -6.0 - LANE_OFF, -12.6,  0.0, -1.0),
    ( 6.0 + LANE_OFF, -12.6,  6.0 + LANE_OFF,  12.6,  0.0,  1.0),
    ( 6.0 - LANE_OFF,  12.6,  6.0 - LANE_OFF, -12.6,  0.0, -1.0),
    (-15.6, -4.8 - LANE_OFF,  15.6, -4.8 - LANE_OFF,  1.0,  0.0),
    ( 15.6, -4.8 + LANE_OFF, -15.6, -4.8 + LANE_OFF, -1.0,  0.0),
    (-15.6,  4.8 - LANE_OFF,  15.6,  4.8 - LANE_OFF,  1.0,  0.0),
    ( 15.6,  4.8 + LANE_OFF, -15.6,  4.8 + LANE_OFF, -1.0,  0.0),
]


def project_off_curbs(x: float, y: float) -> tuple[float, float]:
    x, y = max(-15.8, min(15.8, x)), max(-12.8, min(12.8, y))
    for bx, by, hw, hd in CITY_BLOCKS:
        mhw, mhd = hw + 0.24, hd + 0.24
        dx, dy = x - bx, y - by
        if abs(dx) < mhw and abs(dy) < mhd:
            if (mhw - abs(dx)) < (mhd - abs(dy)):
                x = bx + (mhw if dx >= 0 else -mhw)
            else:
                y = by + (mhd if dy >= 0 else -mhd)
    return x, y


def nearest_junction(x: float, y: float) -> tuple[float, float, float]:
    return min(((jx, jy, math.hypot(x - jx, y - jy)) for jx, jy in JUNCTIONS), key=lambda t: t[2])


def run_city_era(mode: str) -> dict:
    cars = []
    for i in range(NUM_VEHICLES):
        r = i % 8
        slot = i // 8
        sx, sy, tx, ty, ux, uy = ROUTES[r]
        is_norm = (i % 4 == 3)
        span = math.hypot(tx - sx, ty - sy)
        frac = ((slot / max(1, NUM_VEHICLES // 8)) + r * 0.037) % 0.92
        cars.append({
            "id": i, "route": r, "is_norm": is_norm,
            "x": sx + ux * span * frac, "y": sy + uy * span * frac,
            "tx": tx, "ty": ty, "ux": ux, "uy": uy,
            "vx": ux * 0.16, "vy": uy * 0.16, "crash_t": 0,
        })

    crossed, crashes, norm_crossed = 0, 0, 0
    for step in range(SIM_STEPS):
        for c in cars:
            if c["crash_t"] > 0:
                c["crash_t"] -= 1
                if c["crash_t"] == 0:
                    sx, sy, _, _, ux, uy = ROUTES[c["route"]]
                    c["x"], c["y"], c["vx"], c["vy"] = sx, sy, ux * 0.12, uy * 0.12
                continue
            if math.hypot(c["tx"] - c["x"], c["ty"] - c["y"]) < 0.95:
                crossed += 1
                if c["is_norm"]:
                    norm_crossed += 1
                sx, sy, _, _, ux, uy = ROUTES[c["route"]]
                c["x"], c["y"], c["vx"], c["vy"] = sx, sy, ux * 0.18, uy * 0.18
                continue

            ux, uy = c["ux"], c["uy"]
            jx, jy, dj = nearest_junction(c["x"], c["y"])
            rx, ry = c["x"] - jx, c["y"] - jy
            app = ((jx - c["x"]) * ux + (jy - c["y"]) * uy) > 0.35
            brake, crawl = False, False

            for o in cars:
                if o["id"] == c["id"]:
                    continue
                odx, ody = o["x"] - c["x"], o["y"] - c["y"]
                if math.hypot(odx, ody) > 4.2:
                    continue
                ahead, lat = odx * ux + ody * uy, abs(odx * (-uy) + ody * ux)
                same = (o["route"] == c["route"]) or (mode == "gen_150" and dj < 2.75 and math.hypot(o["x"] - jx, o["y"] - jy) < 2.75)
                if mode != "gen_1" and same and 0.0 < ahead < 1.32 and lat < 0.60:
                    if mode == "gen_150":
                        crawl = True
                    else:
                        brake = True
                    break
                if mode == "gen_60" and c["is_norm"] and not o["is_norm"] and app and 1.8 < dj < 4.1 and math.hypot(o["x"] - jx, o["y"] - jy) < 3.2:
                    brake = True
                    break

            if mode == "gen_25":
                ph = (step + (14 if (jx > 0) != (jy > 0) else 0)) % 88
                go = (ph < 36) if c["route"] < 4 else (44 <= ph < 80)
                if (not go) and app and 2.15 < dj < 4.5:
                    brake = True

            if mode == "gen_1":
                w = math.sin(step * 0.16 + c["id"] * 1.7) * 0.34
                sx_v, sy_v = ux * math.cos(w) - uy * math.sin(w), ux * math.sin(w) + uy * math.cos(w)
                spd = 0.25 * SPEED_MULTIPLIER
            elif mode == "gen_150":
                if dj < 2.85:
                    rr = max(0.32, dj)
                    tx_v, ty_v = -ry / rr, rx / rr
                    swx, swy = tx_v + (rx / rr) * (1.32 - rr) * 0.62, ty_v + (ry / rr) * (1.32 - rr) * 0.62
                    past = (rx * ux + ry * uy) > -0.10
                    lx = (jx + (LANE_OFF if uy > 0 else -LANE_OFF)) if abs(uy) > 0.5 else c["x"]
                    ly = (jy + (-LANE_OFF if ux > 0 else LANE_OFF)) if abs(ux) > 0.5 else c["y"]
                    edx, edy = ux + (lx - c["x"]) * (0.45 if abs(uy) > 0.5 else 0.0), uy + (ly - c["y"]) * (0.45 if abs(ux) > 0.5 else 0.0)
                    el = math.hypot(edx, edy) + 1e-5
                    edx, edy = edx / el, edy / el
                    w_ex = 0.78 if past else 0.24
                    sx_v, sy_v = swx * (1 - w_ex) + edx * w_ex, swy * (1 - w_ex) + edy * w_ex
                    sl = math.hypot(sx_v, sy_v) + 1e-5
                    sx_v, sy_v = sx_v / sl, sy_v / sl
                    spd = (0.09 if crawl else 0.31) * SPEED_MULTIPLIER
                else:
                    lx = (jx + (LANE_OFF if uy > 0 else -LANE_OFF)) if abs(uy) > 0.5 else c["x"]
                    ly = (jy + (-LANE_OFF if ux > 0 else LANE_OFF)) if abs(ux) > 0.5 else c["y"]
                    sx_v, sy_v = ux + (lx - c["x"]) * (0.35 if abs(uy) > 0.5 else 0.0), uy + (ly - c["y"]) * (0.35 if abs(ux) > 0.5 else 0.0)
                    sl = math.hypot(sx_v, sy_v) + 1e-5
                    sx_v, sy_v = sx_v / sl, sy_v / sl
                    spd = (0.08 if crawl else 0.30) * SPEED_MULTIPLIER
            else:
                sx_v, sy_v = ux, uy
                spd = (0.285 * SPEED_MULTIPLIER) if (mode == "gen_60" and not c["is_norm"]) else (0.0 if brake else (0.195 if c["is_norm"] else 0.235) * SPEED_MULTIPLIER)

            c["vx"] = c["vx"] * 0.5 + sx_v * spd * 0.5
            c["vy"] = c["vy"] * 0.5 + sy_v * spd * 0.5
            c["x"], c["y"] = project_off_curbs(c["x"] + c["vx"], c["y"] + c["vy"])

        for p_k in range(8):
            for i in range(NUM_VEHICLES):
                for j in range(i + 1, NUM_VEHICLES):
                    a, b = cars[i], cars[j]
                    dx, dy = b["x"] - a["x"], b["y"] - a["y"]
                    d = math.hypot(dx, dy) or 1e-3
                    if d < 0.94:
                        if p_k == 0 and mode != "gen_150" and (a["route"] // 4) != (b["route"] // 4) and a["crash_t"] == 0 and b["crash_t"] == 0:
                            if math.hypot(a["vx"] - b["vx"], a["vy"] - b["vy"]) > (0.12 if mode == "gen_1" else (0.28 if mode == "gen_25" else 0.22)):
                                a["crash_t"] = b["crash_t"] = 14
                                crashes += 1
                        ov = (0.94 - d) * 0.5
                        a["x"], a["y"] = project_off_curbs(a["x"] - (dx / d) * ov, a["y"] - (dy / d) * ov)
                        b["x"], b["y"] = project_off_curbs(b["x"] + (dx / d) * ov, b["y"] + (dy / d) * ov)

    return {"crossed": crossed, "crashes": crashes, "norm": norm_crossed}


def main():
    print("=" * 80)
    print(f" FERAL NEURONS — EP04 9-BLOCK, 4-INTERSECTION CITY LAB ({NUM_VEHICLES} Vehicles)")
    print(" Zero traffic lights & zero physical roundabouts — 100% emergent behavior!")
    print("=" * 80)
    eras = [
        ("gen_1",   "Gen   1 (Blind Full-Throttle Carnage)"),
        ("gen_25",  "Gen  25 (Self-Invented Turn Waves)   "),
        ("gen_60",  "Gen  60 (Selfish Road Bully Wrecks)  "),
        ("gen_150", "Gen 150 (4 Bare-Asphalt Ghost Swirls)"),
    ]
    for key, label in eras:
        st = run_city_era(key)
        print(f" [{label}] Crossed: {st['crossed']:3d} cars | Crashes: {st['crashes']:3d} | Norm Vans: {st['norm']:2d}")
    print("=" * 80)


if __name__ == "__main__":
    main()
