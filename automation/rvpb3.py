"""Raw vs PSA 10 vs BGS 10 Black Label reel #2 (Dec 7 2026), same two-part format as rvpb2.
raw = TCGplayer market (SV) / PriceCharting ungraded (SWSH, SM); psa / bl = most recent completed sale on Alt (Dec 7 2026; pending, unpaid,
relisted and listing-price-only best offers excluded); blpop = BGS Black Label pop on Alt. python3 rvpb3.py out.mp4 [--preview]"""
import sys
import rvpb1 as V1, rvpb2 as V2
CARDS = [
    dict(pid="m_sylex", name="Sylveon ex (SIR)", tag="Prismatic Evolutions · 156/131", era="2025",
         p=("2025 POKEMON PRE EN-PRISMATIC EVOLUTIONS", "SPECIAL ILLUSTRATION RARE", "SYLVEON EX", "156"),
         b=("2025 POKEMON SCARLET & VIOLET", "PRISMATIC EVOLUTIONS", "#156 SYLVEON EX SIR"), raw=338.12, psa=985.00, bl=21054.00, blpop=2),
    dict(pid="m_lugv", name="Lugia V (Alt Art)", tag="Silver Tempest · 186/195", era="2022",
         p=("2022 POKEMON SWSH SILVER TEMPEST", "LUGIA V", "", "186"),
         b=("2022 POKEMON SWORD & SHIELD", "SILVER TEMPEST", "#186 LUGIA V"), raw=385.00, psa=1080.00, bl=27286.00, blpop=21),
    dict(pid="m_umbvmax", name="Umbreon VMAX (Alt Art)", tag="Evolving Skies · 215/203", era="2021",
         p=("2021 POKEMON SWSH EVOLVING SKIES", "UMBREON VMAX", "", "215"),
         b=("2021 POKEMON SWORD & SHIELD", "EVOLVING SKIES", "#215 UMBREON VMAX"), raw=1762.50, psa=3400.00, bl=29400.00, blpop=142),
    dict(pid="m_genvmax", name="Gengar VMAX (Alt Art)", tag="Fusion Strike · 271/264", era="2021",
         p=("2021 POKEMON SWSH FUSION STRIKE", "GENGAR VMAX", "", "271"),
         b=("2021 POKEMON SWORD & SHIELD", "FUSION STRIKE", "#271 GENGAR VMAX"), raw=750.46, psa=2613.00, bl=36000.00, blpop=12),
    dict(pid="m_lati", name="Latias & Latios GX (Alt Art)", tag="Team Up · 170/181", era="2019",
         p=("2019 POKEMON SUN & MOON TEAM UP", "FULL ART/LATIAS & LATIOS GX", "", "170"),
         b=("2019 POKEMON SUN & MOON", "TEAM UP", "#170 LATIAS & LATIOS GX"), raw=2999.00, psa=11100.00, bl=76200.00, blpop=18),
]
V1.CARDS_ = V2.CARDS_ = CARDS; V1.HC = V2.HC = CARDS[-1]
if __name__ == "__main__":
    out = sys.argv[1]; Rr = V2.R()
    if "--preview" in sys.argv:
        b = out.rsplit(".", 1)[0]
        Rr.hook(2.5).convert("RGB").save(b + "_cover.jpg", quality=92)
        for tt in (2.8, 6.4): Rr.seg_frame(1, tt).convert("RGB").save(f"{b}_s{tt}.jpg", quality=88)
        Rr.seg_frame(4, 8.4).convert("RGB").save(b + "_fin.jpg", quality=88)
        Rr.end_frame(3).convert("RGB").save(b + "_end.jpg", quality=88)
    else: V2.encode(Rr.frames(), out)
