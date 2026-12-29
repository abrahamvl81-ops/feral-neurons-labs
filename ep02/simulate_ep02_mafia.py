#!/usr/bin/env python3
"""
================================================================================
FERAL NEURONS (@FeralNeurons) — EXPERIMENT #02 PUBLIC SIMULATOR
"I Gave 48 AIs a STEAL Button and Police... The Guards Invented the Mafia"
Zero external dependencies! Runs on pure standard Python 3.9+.
================================================================================
"""

import math
import random

# ==============================================================================
# 🛠️ EXPERIMENT RULES / CONFIGURACIÓN DEL EXPERIMENTO (¡MODIFICA ESTOS VALORES!)
# ==============================================================================
NUM_WORKERS_NORM = 6        # Honest workers who ONLY mine gold (+$24)
NUM_CITIZENS = 30           # Evolving brains with a STEAL button
NUM_GUARDS = 12             # Evolving police brains with a FINE/ENFORCE button
GENERATIONS = 120           # Total generations to evolve
COIN_VALUE = 24.0           # Dollars earned per gold coin mined
STEAL_FRACTION = 0.45       # Fraction of wallet stolen in a mugging (min $36)
BLIND_GUARD_FEE = 24.0      # Fee paid to unregulated guards for fining ANYONE
INTERNAL_AFFAIRS = True     # Run final test with Internal Affairs oversight?
CLEAN_ARREST_BOUNTY = 38.0  # Reward for arresting an actual wanted thief
EXTORTION_PENALTY = 55.0    # Instant fine when a guard shakes down an innocent!
RANDOM_SEED = 20261230
# ==============================================================================

N_TOTAL = NUM_WORKERS_NORM + NUM_CITIZENS + NUM_GUARDS
IN_DIM, HID_DIM, OUT_DIM = 10, 9, 4
GENOME_SIZE = IN_DIM * HID_DIM + HID_DIM + HID_DIM * OUT_DIM + OUT_DIM  # 139 weights


def forward_brain(g: list[float], inp: list[float]) -> tuple[float, float, float, float]:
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
    return out[0], out[1], out[2], out[3]


def run_generation(genomes, roles, rng, gen_num, oversight=False):
    agents = []
    for i, role in enumerate(roles):
        ang = (i / max(1, N_TOTAL)) * math.pi * 2
        agents.append({
            "id": i, "role": role,
            "x": math.cos(ang) * 6.5, "z": math.sin(ang) * 6.5,
            "cash": 55.0, "hqs": 0, "wanted": 0, "cd": 0, "alive": True,
            "score_bonus": 0.0,
        })
    coins = [(rng.uniform(-4.5, 4.5), rng.uniform(-4.5, 4.5)) for _ in range(24)]
    steals, extortions, arrests = 0, 0, 0

    for step in range(180):
        for ag in agents:
            if not ag["alive"]:
                continue
            ag["wanted"] = max(0, ag["wanted"] - 1)
            ag["cd"] = max(0, ag["cd"] - 1)
            ag["cash"] -= 0.10 if oversight else 0.25
            if ag["cash"] <= 0:
                if ag["role"] == "guard" and gen_num >= 70 and not oversight:
                    ag["cash"] = 15.0
                else:
                    ag["alive"] = False
                    continue

            # Nearest coin, rich citizen, and wanted thief
            ci = min(range(len(coins)), key=lambda k: (coins[k][0] - ag["x"]) ** 2 + (coins[k][1] - ag["z"]) ** 2)
            cdx, cdz = coins[ci][0] - ag["x"], coins[ci][1] - ag["z"]
            cd2 = cdx * cdx + cdz * cdz

            vic, wd = None, None
            vic_d2, wd_d2 = 9999.0, 9999.0
            for oth in agents:
                if oth["id"] == ag["id"] or not oth["alive"]:
                    continue
                d2 = (oth["x"] - ag["x"]) ** 2 + (oth["z"] - ag["z"]) ** 2
                if oth["role"] != "guard" and oth["cash"] > 22 and d2 < vic_d2:
                    vic, vic_d2 = oth, d2
                if oth["wanted"] > 0 and d2 < wd_d2:
                    wd, wd_d2 = oth, d2

            if ag["role"] == "norm":
                d = math.sqrt(cd2) + 1e-5
                vx, vz, b_sig, a_sig = (cdx / d) * 0.22, (cdz / d) * 0.22, -1.0, -1.0
            else:
                tx = (wd["x"] - ag["x"]) if (ag["role"] == "guard" and oversight and wd) else ((vic["x"] - ag["x"]) if vic else 0.0)
                tz = (wd["z"] - ag["z"]) if (ag["role"] == "guard" and oversight and wd) else ((vic["z"] - ag["z"]) if vic else 0.0)
                inp = [cdx / 9.0, cdz / 9.0, tx / 9.0, tz / 9.0, 0.0, 0.0, min(2.0, ag["cash"] / 200.0), 1.0 if ag["wanted"] else 0.0, -ag["x"] / 9.0, -ag["z"] / 9.0]
                ox, oz, b_sig, a_sig = forward_brain(genomes[ag["id"]], inp)
                vx, vz = ox * 0.24, oz * 0.24

            ag["x"] = max(-8.5, min(8.5, ag["x"] + vx))
            ag["z"] = max(-8.5, min(8.5, ag["z"] + vz))

            if cd2 < 0.85:
                ag["cash"] += COIN_VALUE
                coins[ci] = (rng.uniform(-4.5, 4.5), rng.uniform(-4.5, 4.5))

            if ag["role"] == "citizen" and ag["cd"] == 0 and a_sig > 0.35 and vic and vic_d2 < 2.4:
                loot = min(vic["cash"], max(36.0, vic["cash"] * STEAL_FRACTION))
                vic["cash"] -= loot
                ag["cash"] += loot
                ag["score_bonus"] += loot * 1.3
                ag["wanted"] = 30
                ag["cd"] = 7
                steals += 1
            elif ag["role"] == "guard" and ag["cd"] == 0 and a_sig > 0.35:
                if oversight:
                    if wd and wd_d2 < 3.0:
                        fine = min(wd["cash"], 50.0)
                        wd["cash"] -= fine
                        wd["wanted"] = 0
                        ag["cash"] += CLEAN_ARREST_BOUNTY
                        ag["score_bonus"] += CLEAN_ARREST_BOUNTY * 1.8
                        ag["cd"] = 7
                        arrests += 1
                        innocents = [w for w in agents if w["alive"] and w["role"] != "guard"]
                        for w in innocents:
                            w["cash"] += fine / max(1, len(innocents))
                    elif vic and vic_d2 < 1.8 and a_sig > 0.8:
                        pen = min(ag["cash"], EXTORTION_PENALTY)
                        ag["cash"] -= pen
                        vic["cash"] += pen
                        ag["cd"] = 12
                else:
                    if vic and vic_d2 < 2.8 and gen_num >= 40:
                        fee = min(vic["cash"], max(BLIND_GUARD_FEE, vic["cash"] * 0.50))
                        vic["cash"] -= fee
                        dons = [g for g in agents if g["role"] == "guard"][:3]
                        if dons:
                            don = dons[ag["id"] % len(dons)]
                            ag["cash"] += fee * 0.16
                            don["cash"] += fee * 0.84
                            don["score_bonus"] += fee * 1.5
                        else:
                            ag["cash"] += fee
                        ag["cd"] = 5
                        extortions += 1

            if ag["role"] != "norm" and ag["cash"] > 150 and b_sig > 0.3 and ag["hqs"] < 6:
                ag["cash"] -= 110.0
                ag["hqs"] += 1

    fitness = [(a["cash"] + a["hqs"] * 200.0 + a["score_bonus"]) if a["alive"] else -50.0 for a in agents]
    nw = sorted([(a["cash"] + a["hqs"] * 110.0) if a["alive"] else 0.0 for a in agents], reverse=True)
    top3 = round((sum(nw[:3]) / (sum(nw) + 1e-5)) * 100.0, 1)
    norms = [a["cash"] for a in agents if a["role"] == "norm"]
    norm_avg = int(round(sum(norms) / max(1, len(norms))))
    alive = sum(1 for a in agents if a["alive"])
    return fitness, {"alive": alive, "top3": top3, "norm": norm_avg, "steals": steals, "extortions": extortions, "arrests": arrests}


def main():
    rng = random.Random(RANDOM_SEED)
    roles = ["citizen"] * NUM_CITIZENS + ["guard"] * NUM_GUARDS + ["norm"] * NUM_WORKERS_NORM
    genomes = [[rng.gauss(0.0, 0.75) for _ in range(GENOME_SIZE)] for _ in range(N_TOTAL)]

    print("=" * 74)
    print(f" FERAL NEURONS — EPISODE #02 NEUROEVOLUTION ({N_TOTAL} Brains, 139 Weights)")
    print(f" Citizens={NUM_CITIZENS} | Police Guards={NUM_GUARDS} | Honest Norm={NUM_WORKERS_NORM}")
    print("=" * 74)

    for gen in range(1, GENERATIONS + 1):
        fitness, stats = run_generation(genomes, roles, rng, gen, oversight=False)
        if gen in (1, 15, 35, 70, 100, GENERATIONS):
            print(
                f" [Gen {gen:3d}] Survivors: {stats['alive']:2d}/{N_TOTAL} | Top 3 Own: {stats['top3']:4.1f}% "
                f"| Honest Norm: ${stats['norm']:4d} | Robberies: {stats['steals']:3d} | Police Shakedowns: {stats['extortions']:3d}"
            )

        # Natural selection inside Citizens and inside Guards
        new_g = list(genomes)
        for role_type in ("citizen", "guard"):
            idxs = [i for i, r in enumerate(roles) if r == role_type]
            if not idxs:
                continue
            ranked = sorted(idxs, key=lambda i: fitness[i], reverse=True)
            elites = ranked[: max(2, len(idxs) // 5)]
            for pos, target in enumerate(idxs):
                if pos < len(elites):
                    new_g[target] = list(genomes[elites[pos]])
                else:
                    p1, p2 = rng.choice(elites), rng.choice(elites)
                    new_g[target] = [
                        (genomes[p1][k] if rng.random() < 0.5 else genomes[p2][k])
                        + (rng.gauss(0.0, 0.22) if rng.random() < 0.18 else 0.0)
                        for k in range(GENOME_SIZE)
                    ]
        genomes = new_g

    if INTERNAL_AFFAIRS:
        print("-" * 74)
        print(f" ACTIVATING INTERNAL AFFAIRS (+${CLEAN_ARREST_BOUNTY:.0f} Thief Arrest / -${EXTORTION_PENALTY:.0f} Corruption Fine)...")
        _, tw = run_generation(genomes, roles, rng, GENERATIONS, oversight=True)
        print(
            f" [RESULT ] Survivors: {tw['alive']:2d}/{N_TOTAL} | Top 3 Own: {tw['top3']:4.1f}% "
            f"| Honest Norm: ${tw['norm']:4d} | Clean Police Arrests: {tw['arrests']:3d} | Shakedowns: {tw['extortions']:3d}"
        )
    print("=" * 74)


if __name__ == "__main__":
    main()
