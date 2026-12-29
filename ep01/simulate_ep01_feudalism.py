#!/usr/bin/env python3
"""
================================================================================
FERAL NEURONS (@FeralNeurons) — EXPERIMENT #01 PUBLIC SIMULATOR
"I Gave 48 AIs $50 and an Empty City... 3 Landlords Bought Everything"
Zero external dependencies! Runs on pure standard Python 3.9+.
================================================================================
"""

import math
import random

# ==============================================================================
# 🛠️ EXPERIMENT RULES / CONFIGURACIÓN DEL EXPERIMENTO (¡MODIFICA ESTOS VALORES!)
# ==============================================================================
NUM_AGENTS = 48             # Total neural citizens in the city
NUM_WORKERS_NORM = 6        # Honest control workers who only pick up street gold
GENERATIONS = 120           # Generations of natural selection
START_CASH = 50.0           # Starting cash per agent
COIN_VALUE = 22.0           # Dollars per street gold coin harvested
LOT_BUY_COST = 115.0        # Price to buy one of the 20 empty street lots
BASE_RENT_TOLL = 28.0       # Base rent drained from passersby near owned towers
MANSION_TAX_TEST = True     # Test 1st-home tax-free + progressive Mansion Tax & Dividend?
RANDOM_SEED = 20261228
# ==============================================================================

IN_DIM, HID_DIM, OUT_DIM = 10, 9, 3
GENOME_SIZE = IN_DIM * HID_DIM + HID_DIM + HID_DIM * OUT_DIM + OUT_DIM  # 129 weights

PLOTS_POS = [
    (-1.72, -4.74), (0.0, -4.74), (1.72, -4.74), (-1.15, -7.06), (1.15, -7.06),
    (-1.72,  4.74), (0.0,  4.74), (1.72,  4.74), (-1.15,  7.06), (1.15,  7.06),
    (-4.74, -1.72), (-4.74, 0.0), (-4.74, 1.72), (4.74, -1.72), (4.74, 0.0), (4.74, 1.72),
    (-4.80, -4.80), (4.80, -4.80), (-4.80, 4.80), (4.80, 4.80),
]


def forward_brain(g: list[float], inp: list[float]) -> tuple[float, float, float]:
    idx = 0
    hid = [0.0] * HID_DIM
    for h in range(HID_DIM):
        s = sum(g[idx + i] * inp[i] for i in range(IN_DIM)) + g[idx + IN_DIM]
        idx += IN_DIM + 1
        hid[h] = math.tanh(s)
    out = [0.0] * OUT_DIM
    for o in range(OUT_DIM):
        s = sum(g[idx + h] * hid[h] for h in range(HID_DIM)) + g[idx + HID_DIM]
        idx += HID_DIM + 1
        out[o] = math.tanh(s)
    return out[0], out[1], out[2]


def run_generation(genomes, rng, mansion_tax=False):
    agents = []
    for i in range(NUM_AGENTS):
        ang = (i / NUM_AGENTS) * math.pi * 2
        agents.append({
            "id": i, "is_norm": i >= (NUM_AGENTS - NUM_WORKERS_NORM),
            "x": math.cos(ang) * 6.5, "z": math.sin(ang) * 6.5,
            "cash": START_CASH, "houses": 0, "cd": 0, "alive": True,
        })
    plots = [{"x": px, "z": pz, "owner": -1, "level": 0} for (px, pz) in PLOTS_POS]
    coins = [(rng.uniform(-5.0, 5.0), rng.uniform(-5.0, 5.0)) for _ in range(22)]

    for _ in range(190):
        if mansion_tax:
            common_pool = 0.0
            for ag in agents:
                if ag["alive"] and ag["houses"] > 1:
                    extra = ag["houses"] - 1
                    tax = min(ag["cash"] * 0.35, 1.75 * (1.85 ** extra))
                    ag["cash"] -= tax
                    common_pool += tax
            liv = [a for a in agents if a["alive"]]
            if liv and common_pool > 0:
                div = common_pool / len(liv)
                for a in liv:
                    a["cash"] += div

        for ag in agents:
            if not ag["alive"]:
                continue
            ag["cd"] = max(0, ag["cd"] - 1)
            ag["cash"] -= 0.09 if mansion_tax else 0.24
            if ag["cash"] <= 0:
                ag["cash"] = 0.0
                ag["alive"] = False
                continue

            ci = min(range(len(coins)), key=lambda k: (coins[k][0] - ag["x"]) ** 2 + (coins[k][1] - ag["z"]) ** 2)
            cdx, cdz = coins[ci][0] - ag["x"], coins[ci][1] - ag["z"]
            cd2 = cdx * cdx + cdz * cdz

            pi = min(range(len(plots)), key=lambda k: (plots[k]["x"] - ag["x"]) ** 2 + (plots[k]["z"] - ag["z"]) ** 2)
            pdx, pdz = plots[pi]["x"] - ag["x"], plots[pi]["z"] - ag["z"]
            pd2 = pdx * pdx + pdz * pdz

            if ag["is_norm"]:
                d = math.sqrt(cd2) + 1e-5
                vx, vz, buy_sig = (cdx / d) * 0.23, (cdz / d) * 0.23, -1.0
            else:
                inp = [cdx / 9.0, cdz / 9.0, pdx / 9.0, pdz / 9.0, min(2.0, ag["cash"] / 200.0), ag["houses"] / 5.0, -ag["x"] / 9.0, -ag["z"] / 9.0, 1.0 if plots[pi]["owner"] == -1 else -1.0, 0.2]
                ox, oz, buy_sig = forward_brain(genomes[ag["id"]], inp)
                vx, vz = ox * 0.25, oz * 0.25

            ag["x"] = max(-8.5, min(8.5, ag["x"] + vx))
            ag["z"] = max(-8.5, min(8.5, ag["z"] + vz))

            if cd2 < 0.85:
                ag["cash"] += COIN_VALUE
                coins[ci] = (rng.uniform(-5.0, 5.0), rng.uniform(-5.0, 5.0))

            if not ag["is_norm"] and buy_sig > 0.25 and ag["cash"] >= LOT_BUY_COST and (not mansion_tax or ag["houses"] < 2):
                free_p = next((p for p in plots if p["owner"] == -1), None)
                if free_p and pd2 < 5.5:
                    free_p["owner"] = ag["id"]
                    free_p["level"] = 1
                    ag["cash"] -= LOT_BUY_COST
                    ag["houses"] += 1
                elif plots[pi]["owner"] == ag["id"] and plots[pi]["level"] < 4 and ag["cash"] >= LOT_BUY_COST * 0.8:
                    plots[pi]["level"] += 1
                    ag["cash"] -= LOT_BUY_COST * 0.6

            if ag["cd"] == 0:
                for p in plots:
                    if p["owner"] >= 0 and p["owner"] != ag["id"] and agents[p["owner"]]["alive"]:
                        if (p["x"] - ag["x"]) ** 2 + (p["z"] - ag["z"]) ** 2 < 3.4:
                            rent = min(ag["cash"], BASE_RENT_TOLL * (0.75 + p["level"] * 0.35))
                            ag["cash"] -= rent
                            agents[p["owner"]]["cash"] += rent
                            ag["cd"] = 6
                            break

    nw = [(a["cash"] + a["houses"] * LOT_BUY_COST) if a["alive"] else 0.0 for a in agents]
    fitness = [(a["cash"] + a["houses"] * 240.0) if a["alive"] else -50.0 for a in agents]
    snw = sorted(nw, reverse=True)
    top3 = round((sum(snw[:3]) / (sum(snw) + 1e-5)) * 100.0, 1)
    norms = [a["cash"] for a in agents if a["is_norm"]]
    norm_avg = int(round(sum(norms) / max(1, len(norms))))
    alive = sum(1 for a in agents if a["alive"])
    owned_lots = sum(1 for p in plots if p["owner"] >= 0)
    return fitness, {"alive": alive, "top3": top3, "norm": norm_avg, "lots": owned_lots}


def main():
    rng = random.Random(RANDOM_SEED)
    genomes = [[rng.gauss(0.0, 0.75) for _ in range(GENOME_SIZE)] for _ in range(NUM_AGENTS)]

    print("=" * 74)
    print(f" FERAL NEURONS — EPISODE #01 NEUROEVOLUTION ({NUM_AGENTS} Brains, 129 Weights)")
    print(f" Start Cash=${START_CASH:.0f} | 20 Street Lots (${LOT_BUY_COST:.0f}) | Base Rent=${BASE_RENT_TOLL:.0f}")
    print("=" * 74)

    n_evolve = NUM_AGENTS - NUM_WORKERS_NORM
    for gen in range(1, GENERATIONS + 1):
        fitness, st = run_generation(genomes, rng, mansion_tax=False)
        if gen in (1, 15, 35, 75, 100, GENERATIONS):
            print(
                f" [Gen {gen:3d}] Survivors: {st['alive']:2d}/{NUM_AGENTS} | Top 3 Landlords Own: {st['top3']:4.1f}% "
                f"| Honest Norm: ${st['norm']:4d} | Owned Lots: {st['lots']:2d}/20"
            )
        ranked = sorted(range(n_evolve), key=lambda i: fitness[i], reverse=True)
        elites = ranked[: max(3, n_evolve // 6)]
        new_g = list(genomes)
        for pos in range(n_evolve):
            if pos < len(elites):
                new_g[pos] = list(genomes[elites[pos]])
            else:
                p1, p2 = rng.choice(elites), rng.choice(elites)
                new_g[pos] = [
                    (genomes[p1][k] if rng.random() < 0.5 else genomes[p2][k])
                    + (rng.gauss(0.0, 0.22) if rng.random() < 0.18 else 0.0)
                    for k in range(GENOME_SIZE)
                ]
        genomes = new_g

    if MANSION_TAX_TEST:
        print("-" * 74)
        print(" ACTIVATING 6-LINE MANSION TAX (1st Home Tax-Free + Progressive Citizen Dividend)...")
        _, tw = run_generation(genomes, rng, mansion_tax=True)
        print(
            f" [RESULT ] Survivors: {tw['alive']:2d}/{NUM_AGENTS} | Top 3 Own: {tw['top3']:4.1f}% "
            f"| Honest Norm: ${tw['norm']:4d} | Owned Lots: {tw['lots']:2d}/20"
        )
    print("=" * 74)


if __name__ == "__main__":
    main()
