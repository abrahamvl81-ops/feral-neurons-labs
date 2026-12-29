#!/usr/bin/env python3
"""
================================================================================
FERAL NEURONS (@FeralNeurons) — EXPERIMENT #04 PUBLIC SIMULATOR
"I Taught 100 AIs to Drive With ZERO Traffic Laws... They Invented Roundabouts"
Zero external dependencies! Runs on pure standard Python 3.9+.
================================================================================
"""

import math
import random

# ==============================================================================
# 🛠️ EXPERIMENT RULES / CONFIGURACIÓN DEL EXPERIMENTO (¡MODIFICA ESTOS VALORES!)
# ==============================================================================
NUM_ACTIVE_VEHICLES = 36    # Simultaneous vehicles on the 4-way crossroads
NUM_POLITE_NORM_VANS = 8    # Cautious delivery vans that brake for cross-traffic
SPEED_MULTIPLIER = 1.0      # Global speed limit multiplier (try 1.5 for autobahn!)
SIM_STEPS = 320             # Ticks per traffic evaluation round
COMPARE_TRAFFIC_LIGHTS = True
COMPARE_ROUNDABOUT = True
# ==============================================================================

CURBS = [(-6.1, -6.1, 3.45, 3.45), (6.1, -6.1, 3.45, 3.45), (-6.1, 6.1, 3.45, 3.45), (6.1, 6.1, 3.45, 3.45)]
LANES = [
    (-1.2, -8.9, -1.2,  9.2, 0.0),
    ( 1.2,  8.9,  1.2, -9.2, math.pi),
    (-8.9,  1.2,  9.2,  1.2, math.pi / 2),
    ( 8.9, -1.2, -9.2, -1.2, -math.pi / 2),
]


def project_road(x: float, z: float, has_island: bool) -> tuple[float, float]:
    x, z = max(-9.2, min(9.2, x)), max(-9.2, min(9.2, z))
    if has_island:
        rc = math.hypot(x, z)
        if rc < 1.12:
            x, z = (1.12, 0.0) if rc < 1e-4 else ((x / rc) * 1.12, (z / rc) * 1.12)
    for bx, bz, hw, hd in CURBS:
        dx, dz = x - bx, z - bz
        if abs(dx) < hw and abs(dz) < hd:
            if hw - abs(dx) < hd - abs(dz):
                x = bx + (hw if dx >= 0 else -hw)
            else:
                z = bz + (hd if dz >= 0 else -hd)
    return x, z


def run_traffic_test(mode: str) -> dict:
    has_island = mode == "roundabout"
    has_lights = mode == "lights"
    cars = []
    for i in range(NUM_ACTIVE_VEHICLES):
        is_norm = i >= (NUM_ACTIVE_VEHICLES - NUM_POLITE_NORM_VANS)
        d = i % 4
        q = i // 4
        sh = ((q % 2) - 0.5) * 0.82
        sx, sz, tx, tz, byaw = LANES[d]
        cars.append({
            "id": i, "is_norm": is_norm, "dir": d, "sh": sh,
            "x": max(-9.1, min(9.1, (sx + sh) if d < 2 else (sx + q * 1.35 * (1 if d == 2 else -1)))),
            "z": max(-9.1, min(9.1, (sz + q * 1.35 * (1 if d == 0 else -1)) if d < 2 else (sz + sh))),
            "tx": (tx + sh) if d < 2 else tx,
            "tz": tz if d < 2 else (tz + sh),
            "vx": 0.0, "vz": 0.0, "crash_t": 0,
        })

    crossed, crashes, norm_trips = 0, 0, 0
    for step in range(SIM_STEPS):
        cyc = step % 96
        ns_grn, ew_grn = cyc < 36, (48 <= cyc < 84)
        for c in cars:
            if c["crash_t"] > 0:
                c["crash_t"] -= 1
                if c["crash_t"] == 0:
                    sx, sz, _, _, _ = LANES[c["dir"]]
                    c["x"] = (sx + c["sh"]) if c["dir"] < 2 else sx
                    c["z"] = sz if c["dir"] < 2 else (sz + c["sh"])
                continue
            dx, dz = c["tx"] - c["x"], c["tz"] - c["z"]
            dg = math.hypot(dx, dz)
            if dg < 0.85:
                crossed += 1
                if c["is_norm"]:
                    norm_trips += 1
                sx, sz, _, _, _ = LANES[c["dir"]]
                c["x"] = (sx + c["sh"]) if c["dir"] < 2 else sx
                c["z"] = sz if c["dir"] < 2 else (sz + c["sh"])
                continue
            ux, uz = dx / dg, dz / dg
            rc = math.hypot(c["x"], c["z"])
            brake = False
            for o in cars:
                if o["id"] == c["id"]:
                    continue
                odx, odz = o["x"] - c["x"], o["z"] - c["z"]
                ahead = odx * ux + odz * uz
                side = abs(odx * (-uz) + odz * ux)
                same = o["dir"] == c["dir"] or (rc < 2.6 and mode in ("gen_120", "roundabout"))
                if same and 0.0 < ahead < 1.38 and side < 0.62 and mode != "gen_1":
                    brake = True
                    break
                if c["is_norm"] and mode == "gen_35" and not o["is_norm"] and 2.3 < rc < 3.9 and math.hypot(o["x"], o["z"]) < 2.9:
                    brake = True
                    break
            if has_lights:
                red = (not ns_grn) if c["dir"] < 2 else (not ew_grn)
                app = (c["dir"] == 0 and -8.2 < c["z"] < -2.35) or (c["dir"] == 1 and 2.35 < c["z"] < 8.2) or (c["dir"] == 2 and -8.2 < c["x"] < -2.35) or (c["dir"] == 3 and 2.35 < c["x"] < 8.2)
                if red and app:
                    brake = True

            base_spd = (0.185 if c["is_norm"] else (0.235 if mode in ("gen_35", "gen_1") else 0.215)) * SPEED_MULTIPLIER
            if mode == "gen_1":
                w = math.sin(step * 0.15 + c["id"] * 1.9) * 0.42
                sx_v, sz_v = ux * math.cos(w) - uz * math.sin(w), ux * math.sin(w) + uz * math.cos(w)
                spd = (0.05 * SPEED_MULTIPLIER) if (c["is_norm"] and brake) else base_spd
            elif mode in ("gen_120", "roundabout"):
                if rc < 3.05:
                    rr = max(0.4, rc)
                    tx_v, tz_v = c["z"] / rr, -c["x"] / rr
                    ring_r = 1.78 if has_island else 1.58
                    rx_v, rz_v = tx_v + (c["x"] / rr) * (ring_r - rr) * 0.52, tz_v + (c["z"] / rr) * (ring_r - rr) * 0.52
                    w_ex = 0.80 if (c["x"] * ux + c["z"] * uz) > -0.15 else 0.28
                    sx_v, sz_v = rx_v * (1 - w_ex) + ux * w_ex, rz_v * (1 - w_ex) + uz * w_ex
                    sl = math.hypot(sx_v, sz_v) + 1e-5
                    sx_v, sz_v = sx_v / sl, sz_v / sl
                else:
                    sx_v, sz_v = ux, uz
                spd = (0.04 if brake else (0.35 if has_island else 0.27)) * SPEED_MULTIPLIER
            else:
                sx_v, sz_v = ux, uz
                if mode == "gen_35" and not c["is_norm"]:
                    spd = 0.265 * SPEED_MULTIPLIER
                else:
                    spd = 0.0 if brake else base_spd
            c["vx"] = c["vx"] * 0.52 + sx_v * spd * 0.48
            c["vz"] = c["vz"] * 0.52 + sz_v * spd * 0.48
            c["x"], c["z"] = project_road(c["x"] + c["vx"], c["z"] + c["vz"], has_island)

        for p in range(5):
            for i in range(len(cars)):
                for j in range(i + 1, len(cars)):
                    a, b = cars[i], cars[j]
                    dx, dz = b["x"] - a["x"], b["z"] - a["z"]
                    d = math.hypot(dx, dz) or 1e-4
                    if d < 0.96:
                        if p == 0 and a["dir"] != b["dir"] and mode in ("gen_1", "gen_35", "gen_120") and a["crash_t"] == 0 and b["crash_t"] == 0:
                            rv = math.hypot(a["vx"] - b["vx"], a["vz"] - b["vz"])
                            if rv > (0.11 if mode == "gen_1" else (0.24 if mode == "gen_35" else 0.42)):
                                a["crash_t"] = b["crash_t"] = 14
                                crashes += 1
                        ov = (0.96 - d) * 0.5
                        a["x"], a["z"] = project_road(a["x"] - (dx / d) * ov, a["z"] - (dz / d) * ov, has_island)
                        b["x"], b["z"] = project_road(b["x"] + (dx / d) * ov, b["z"] + (dz / d) * ov, has_island)

    return {"crossed": crossed, "crashes": crashes, "norm": norm_trips}


def main():
    print("=" * 76)
    print(f" FERAL NEURONS — EPISODE #04 TRAFFIC SIMULATOR (Speed={SPEED_MULTIPLIER}x)")
    print("=" * 76)
    modes = [
        ("gen_1",   "Gen   1 (Blind Full-Throttle Chaos)"),
        ("gen_35",  "Gen  35 (Road Bully Intimidation)  "),
        ("gen_120", "Gen 120 (Emergent AI Vortex!)      "),
    ]
    if COMPARE_TRAFFIC_LIGHTS:
        modes.append(("lights",     "Human 4-Way Red/Green Lights       "))
    if COMPARE_ROUNDABOUT:
        modes.append(("roundabout", "Guided Central Roundabout Island   "))

    for key, label in modes:
        st = run_traffic_test(key)
        print(f" [{label}] Crossed: {st['crossed']:3d} cars | Crashes: {st['crashes']:3d} | Polite Norm Trips: {st['norm']:2d}")
    print("=" * 76)


if __name__ == "__main__":
    main()
