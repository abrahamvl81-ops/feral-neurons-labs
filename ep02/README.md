# 🧠 Feral Neurons — Experiment #02 Public Simulation Kit
## "I Gave 48 AIs a STEAL Button and Police… The Guards Invented the Mafia"
*(Instrucciones en Español más abajo ⬇️)*

Welcome to the official open-source simulation pack for **@FeralNeurons Episode #02**! Everything in this folder runs **100% offline with zero external libraries** so you can reproduce our 120-generation neuroevolution experiment and test your own laws.

### 🚀 Option 1: Zero-Install Interactive Visual Board (Recommended — 5 Seconds!)
1. Double-click **`tablero_interactivo_ep02.html`** to open it in any web browser (Chrome, Edge, Firefox, Safari).
2. Watch the **48 evolving brains** live on the Manhattan city board (`🟢👷 Honest Workers`, `🔴🦹 Masked Thieves`, `🔵🚓 Police`, `🟡🕴️ Mafia Bosses`).
3. Use the live controls on the right to:
   - Toggle **Internal Affairs (`ON / OFF`)** in real time and watch the police blockade shatter!
   - Change the **Number of Police Guards (`0` to `24`)**, **Robbery Loot %**, or **Corruption Penalty (`-$55`)**.
   - Click **"⚡ Train 120 Generations"** to evolve a brand-new civilization from scratch!

### 🐍 Option 2: Pure Python Neuroevolution Terminal Simulator
1. Make sure you have standard **Python 3.9+** installed (zero `pip install` needed!).
2. Run in your terminal:
   ```bash
   python simulador_ep02_mafia.py
   ```
3. Open `simulador_ep02_mafia.py` in any text editor and tweak the **EXPERIMENT RULES** block at the very top (lines 18–28) to invent your own society!

### 🏆 3 Viewer Challenges (Post Your Results in the YouTube Comments!)
- **Challenge #1 (Defund vs. Flood):** Set `NUM_GUARDS = 2` vs `NUM_GUARDS = 24` without Internal Affairs. At what exact number of guards does the Mafia emerge?
- **Challenge #2 (Weak Internal Affairs):** What happens if the corruption fine `EXTORTION_PENALTY` is only `-$10` instead of `-$55`? Do corrupt cops still profit?
- **Challenge #3 (Robin Hood Mode):** Set `ARREST_BOUNTY = 80` and `STEAL_FRACTION = 0.75`—who wins Generation 120?

---

## 🇪🇸 Instrucciones Paso a Paso en Español

¡Bienvenido al kit oficial de simulación del **Episodio #02 de @FeralNeurons**! No necesitas instalar ninguna librería pesada.

### 🚀 Opción 1: Tablero Visual Interactivo sin instalar nada (¡Doble clic!)
1. Haz doble clic en **`tablero_interactivo_ep02.html`** para abrirlo en tu navegador.
2. Observa en directo a los **48 cerebros** moviéndose por las calles y la mina central (`🟢👷 Obreros Norm`, `🔴🦹 Ladrones`, `🔵🚓 Policías`, `🟡🕴️ Capos de la Mafia`).
3. Usa los controles en pantalla para activar o desactivar **Asuntos Internos**, cambiar el número de policías o pulsar **«⚡ Entrenar 120 Generaciones»** desde cero.

### 🐍 Opción 2: Simulador Evolutivo en Python Puro
1. Con cualquier versión de **Python 3.9+** instalada (sin `pip install`), abre una terminal en esta carpeta y ejecuta:
   ```bash
   python simulador_ep02_mafia.py
   ```
2. Abre `simulador_ep02_mafia.py` con cualquier editor de texto y modifica las variables del bloque **`CONFIGURACIÓN DEL EXPERIMENTO`** (líneas 18–28): cambia el número de policías, la multa por corrupción o el botín por robo, ¡y comparte en los comentarios del vídeo de YouTube qué sociedad han inventado tus redes neuronales!
