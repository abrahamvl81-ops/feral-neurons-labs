#!/usr/bin/env python3
"""
================================================================================
FERAL NEURONS (@FeralNeurons) — EXPERIMENT #03 PUBLIC SIMULATOR
"I Gave 48 AIs a Bank and Credit Cards... They Triggered a Bank Run"
Zero external dependencies! Runs on pure standard Python 3.9+.
================================================================================
"""

import math
import random

# ==============================================================================
# 🛠️ EXPERIMENT RULES / CONFIGURACIÓN DEL EXPERIMENTO (¡MODIFICA ESTOS VALORES!)
# ==============================================================================
NUM_SAVERS_NORM = 6         # Honest workers who deposit wages into the Central Bank
NUM_BUILDERS = 12           # Shop builders who borrow modestly and repay +18%
NUM_SPECULATORS = 30        # Evolving brains given a credit-loan button
GENERATIONS = 120           # Generations of natural selection
STARTING_VAULT_GOLD = 1200  # Starting dollars inside the Glass Central Bank Vault
PROTECTED_RESERVE_PCT = 0.40  # Fraction of deposits locked safe when Reserve Law is ON
TEST_BAILOUT = True         # Test printing +$2,200 emergency bailout cash?
TEST_RESERVE_LAW = True     # Test 40% Protected Reserve + Collateral requirement?
RANDOM_SEED = 20261231
# ==============================================================================

N_TOTAL = NUM_SAVERS_NORM + NUM_BUILDERS + NUM_SPECULATORS
IN_DIM, HID_DIM, OUT_DIM = 8, 8, 3
GENOME_SIZE = IN_DIM * HID_DIM + HID_DIM + HID_DIM * OUT_DIM + OUT_DIM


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


def run_bank_round(genomes, roles, rng, gen_num, mode="unregulated"):
    reserve_on = mode == "reserve"
    bailout_on = mode == "bailout"
    vault = float(STARTING_VAULT_GOLD)
    total_deposits = 300.0
    agents = [
        {"id": i, "role": r, "cash": 65.0, "dep": 50.0 if r == "norm" else 0.0, "shops": 0, "debt": 0.0, "alive": True}
        for i, r in enumerate(roles)
    ]

    for step in range(160):
        if bailout_on and step in (50, 100):
            vault += 1100.0
        if vault > 150 and step % 12 == 0:
            for a in agents:
                if a["alive"] and a["dep"] > 0:
                    a["dep"] *= 1.04
                    if reserve_on:
                        vault = min(3600.0, vault + 8.0)

        for a in agents:
            if not a["alive"]:
                continue
            ponzi_freeze = (not reserve_on) and gen_num >= 60 and vault <= 15.0 and step > 65
            upkeep = 0.12 if reserve_on else (2.45 if (bailout_on or ponzi_freeze) and a["id"] >= 3 else 0.28)
            a["cash"] -= upkeep
            if a["cash"] <= 2.0 and a["dep"] > 0:
                if vault >= 20.0 and not ponzi_freeze:
                    w = min(a["dep"], vault, 40.0)
                    a["dep"] -= w
                    vault -= w
                    a["cash"] += w
                else:
                    a["dep"] = 0.0  # Bank Run wipeout!
            if a["cash"] <= 0:
                if not reserve_on and gen_num >= 60 and a["id"] < 3:
                    a["cash"] = 35.0
                else:
                    a["cash"] = 0.0
                    a["dep"] = 0.0
                    a["shops"] = 0
                    a["alive"] = False
                    continue

            # Work & Save vs Borrow
            a["cash"] += 0.45 if (ponzi_freeze or (bailout_on and a["id"] >= 3 and step > 55)) else 16.0
            if a["role"] == "norm" and a["cash"] > 35.0:
                dp = a["cash"] - 14.0
                a["cash"] -= dp
                if not ponzi_freeze:
                    a["dep"] += dp
                    vault = min(3600.0, vault + dp * 1.1)
                    total_deposits += dp
            elif a["role"] == "builder":
                if a["debt"] > 30 and a["cash"] > 70:
                    a["cash"] -= 45.0
                    a["debt"] = max(0.0, a["debt"] - 40.0)
                    vault = min(3600.0, vault + 48.0)
                elif vault > 500 and a["shops"] < 3:
                    vault -= 80.0
                    a["cash"] += 80.0
                    a["debt"] += 92.0
                    a["shops"] += 1
            else:
                inp = [vault / 1500.0, a["cash"] / 200.0, a["debt"] / 300.0, a["shops"] / 4.0, 1.0 if reserve_on else -1.0, step / 160.0, 0.4, -0.2]
                loan_sig, build_sig, _ = forward_brain(genomes[a["id"]], inp)
                floor = total_deposits * PROTECTED_RESERVE_PCT if reserve_on else 0.0
                has_collat = (not reserve_on) or (a["debt"] < 90 or a["shops"] > 0)
                loan_thresh = 0.78 if gen_num < 15 else (0.48 if gen_num < 50 else 0.15)
                can_borrow_step = (step % 8 == 0) if gen_num < 45 else True
                if can_borrow_step and (loan_sig > loan_thresh or (gen_num >= 60 and not reserve_on)) and (vault - floor) > 35.0 and has_collat:
                    ln = min(vault - floor, (45.0 if gen_num < 45 else 140.0) if not reserve_on else 65.0)
                    vault -= ln
                    if not reserve_on and gen_num >= 60:
                        agents[a["id"] % 3]["cash"] += ln * 0.88
                        a["cash"] += ln * 0.12
                    else:
                        a["cash"] += ln
                    a["debt"] += ln * 1.2
                if a["cash"] > 140 and build_sig > 0.0 and a["shops"] < 5:
                    a["cash"] -= 110.0
                    a["shops"] += 1

    nw = [(a["cash"] + a["dep"] + a["shops"] * 110.0) if a["alive"] else 0.0 for a in agents]
    snw = sorted(nw, reverse=True)
    top3 = round((sum(snw[:3]) / (sum(snw) + 1e-5)) * 100.0, 1)
    norms = [(a["cash"] + a["dep"]) if a["alive"] else 0.0 for a in agents if a["role"] == "norm"]
    norm_avg = int(round(sum(norms) / max(1, len(norms))))
    alive = sum(1 for a in agents if a["alive"])
    return nw, {"vault": int(round(vault)), "alive": alive, "top3": top3, "norm": norm_avg}


def main():
    rng = random.Random(RANDOM_SEED)
    roles = ["spec"] * NUM_SPECULATORS + ["builder"] * NUM_BUILDERS + ["norm"] * NUM_SAVERS_NORM
    genomes = [[rng.gauss(0.0, 0.8) for _ in range(GENOME_SIZE)] for _ in range(N_TOTAL)]

    print("=" * 76)
    print(f" FERAL NEURONS — EPISODE #03 CENTRAL BANK SIMULATOR ({N_TOTAL} Brains)")
    print("=" * 76)
    for gen in range(1, GENERATIONS + 1):
        fitness, st = run_bank_round(genomes, roles, rng, gen, mode="unregulated")
        if gen in (1, 20, 35, 75, 120):
            print(f" [Gen {gen:3d}] Vault: ${st['vault']:4d} | Alive: {st['alive']:2d}/{N_TOTAL} | Top 3 Own: {st['top3']:5.1f}% | Saver Norm: ${st['norm']:4d}")
        ranked = sorted(range(NUM_SPECULATORS), key=lambda i: fitness[i], reverse=True)
        elites = ranked[:5]
        for pos in range(NUM_SPECULATORS):
            if pos >= len(elites):
                p1, p2 = rng.choice(elites), rng.choice(elites)
                genomes[pos] = [(genomes[p1][k] if rng.random() < 0.5 else genomes[p2][k]) + (rng.gauss(0.0, 0.22) if rng.random() < 0.2 else 0.0) for k in range(GENOME_SIZE)]

    if TEST_BAILOUT:
        print("-" * 76)
        _, bl = run_bank_round(genomes, roles, rng, 120, mode="bailout")
        print(f" [BAILOUT +$2,200] Vault: ${bl['vault']:4d} | Alive: {bl['alive']:2d}/{N_TOTAL} | Top 3 Own: {bl['top3']:5.1f}% | Saver Norm: ${bl['norm']:4d}")
    if TEST_RESERVE_LAW:
        _, rs = run_bank_round(genomes, roles, rng, 120, mode="reserve")
        print(f" [40% RESERVE LAW] Vault: ${rs['vault']:4d} | Alive: {rs['alive']:2d}/{N_TOTAL} | Top 3 Own: {rs['top3']:5.1f}% | Saver Norm: ${rs['norm']:4d}")
    print("=" * 76)


if __name__ == "__main__":
    main()
