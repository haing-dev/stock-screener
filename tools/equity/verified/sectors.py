"""Sector rules of the says-and-does screens: a stated focus or exclusion that the investor's purchases confirm
(VERIFIED_CRITERIA_SPEC_v1.md section 6: a focus when at least 80% of his purchases lie inside it, an exclusion when
at most 5% lie in it; checked on the GICS industry tables of the WRDS step eq_ind_v1, which stay private), translated
to SEC SIC ranges. Only confirmed rules are listed.

Not listed, with the reason: Kantesaria's stated exclusions (health care, technology hardware, energy, materials,
utilities, real estate, banks) could not be confirmed from the industry tables, which do not print small cells; the
frozen Kantesaria screen (screens/kan.py) applies them from his words alone.
"""
RULES = {
    "ZLA": {"mode": "focus", "label": "semiconductors and technology hardware",
            "why": "His field is hard technology: semiconductors, the machines that make them, networking and other "
                   "hardware. He does not buy software or internet companies.",
            "ranges": [[3559, 3559, "Semiconductor equipment"], [3570, 3579, "Computers, storage and networking"],
                       [3660, 3679, "Communications equipment, components and semiconductors"],
                       [3820, 3825, "Electronic instruments"], [3827, 3829, "Electronic instruments"],
                       [5045, 5045, "Technology distributors"], [5065, 5065, "Electronics distributors"]]},
    "PIL": {"mode": "focus", "label": "financial companies",
            "why": "He invests in financial companies only: banks, insurers, lenders, brokers and asset managers.",
            "ranges": [[6000, 6411, "Banks, lenders, brokers and insurers"], [6710, 6726, "Financial holding companies"]]},
}
