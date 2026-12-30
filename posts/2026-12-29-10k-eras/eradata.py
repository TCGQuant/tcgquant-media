"""Dec 29: '$10,000 into each Pokemon era in January 2026'. TCG Quant booster box market price history (dashboard, pulled Dec 29 2026).
START = the reading closest to Jan 1 2026 (XY: Jan 8 2026, Sun & Moon: Dec 30 2025, Sword & Shield: Dec 31 2025, Scarlet & Violet: Dec 29 2025).
END = latest reading (XY: Dec 15, Sun & Moon: Dec 1, Sword & Shield: Dec 28 (Base Set Dec 23), Scarlet & Violet: Dec 28).
Booster boxes only (no ETBs or blisters), and only boxes that were already out on Jan 1 2026. $10,000 split equally across the era's boxes.
Mega Evolution era (added at Grayson's request): only two boxes were out before 2026, and our tracking of them starts later than January,
so they are priced from their FIRST tracked reading: Mega Evolution Jan 12 2026, Phantasmal Flames Feb 16 2026. END = Dec 28."""
ERAS = {
 "XY": dict(name="XY Era", years="2014-2016", boxes=[
  ("XY Base Set", 3225, 5265.44), ("Flashfire", 7819.68, 8057.07), ("Furious Fists", 5485.22, 4949.89), ("Phantom Forces", 8550, 22343.34),
  ("Primal Clash", 3084.04, 4988.03), ("Roaring Skies", 3345.43, 5257.16), ("Ancient Origins", 5848.07, 8451.07), ("BREAKthrough", 2601.75, 5001.67),
  ("BREAKpoint", 2299.67, 4650), ("Fates Collide", 2229.32, 4513.63), ("Steam Siege", 1181.62, 1508.58), ("Evolutions", 1692.9, 3524.55)]),
 "SM": dict(name="Sun & Moon Era", years="2017-2019", boxes=[
  ("Sun & Moon Base", 690.71, 910.04), ("Guardians Rising", 1162.5, 1483.25), ("Burning Shadows", 1015.3, 1436.57), ("Crimson Invasion", 541.5, 805.66),
  ("Ultra Prism", 1382.48, 1818.7), ("Forbidden Light", 1324.5, 1600), ("Celestial Storm", 1940.83, 3209.66), ("Lost Thunder", 1433.33, 2692.5),
  ("Team Up", 10083.33, 13661.7), ("Unbroken Bonds", 2353.97, 3190.69), ("Unified Minds", 2407, 3511.59), ("Cosmic Eclipse", 3502.76, 4742.22)]),
 "SWSH": dict(name="Sword & Shield Era", years="2020-2022", boxes=[
  ("Sword & Shield Base", 622.67, 754.91), ("Rebel Clash", 479.04, 478.47), ("Darkness Ablaze", 328.23, 348.63), ("Vivid Voltage", 248.98, 327.98),
  ("Battle Styles", 232.48, 274.22), ("Chilling Reign", 466.41, 478.37), ("Evolving Skies", 2183.87, 2285.28), ("Fusion Strike", 840.68, 974.29),
  ("Brilliant Stars", 542.38, 635.27), ("Astral Radiance", 390.34, 407.59), ("Lost Origin", 671.47, 794.34), ("Silver Tempest", 430.2, 508.76)]),
 "SV": dict(name="Scarlet & Violet Era", years="2023-2025", boxes=[
  ("Scarlet & Violet Base", 217.8, 300.31), ("Paldea Evolved", 394.6, 476.44), ("Obsidian Flames", 291.35, 375.86), ("Paradox Rift", 235.65, 284.75),
  ("Temporal Forces", 252.95, 327.07), ("Twilight Masquerade", 290.91, 349.96), ("Stellar Crown", 250.77, 299.27), ("Surging Sparks", 245.9, 306.83),
  ("Journey Together", 228.02, 222.66), ("Destined Rivals", 395.66, 365.39)]),
 "MEGA": dict(name="Mega Evolution Era", years="2025", jl="JAN-FEB 2026", boxes=[("Mega Evolution", 235.73, 275.95), ("Phantasmal Flames", 295.25, 339.66)]),
}
STAKE = 10000
for k, e in ERAS.items():
    r = [(n, b / a - 1) for n, a, b in e["boxes"]]; e["n"] = len(r); e["ret"] = sum(x for _, x in r) / len(r); e["val"] = STAKE * (1 + e["ret"])
    e["best"] = max(r, key=lambda t: t[1]); e["worst"] = min(r, key=lambda t: t[1]); e["k"] = k; e["rets"] = sorted(r, key=lambda t: -t[1])
ORDER = sorted(ERAS.values(), key=lambda e: -e["val"])
for i, e in enumerate(ORDER): e["rank"] = i + 1
if __name__ == "__main__":
    for e in ORDER:
        print(e["rank"], e["name"], e["n"], f"${e['val']:,.0f}", f"{e['ret']*100:+.1f}%", "best", e["best"][0], f"{e['best'][1]*100:+.1f}%", "worst", e["worst"][0], f"{e['worst'][1]*100:+.1f}%")
        print("   ", ", ".join(f"{n} {x*100:+.0f}%" for n, x in e["rets"]))
