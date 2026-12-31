"""Sector rules of the says-and-does screens: a stated focus or exclusion that the investor's purchases confirm
(VERIFIED_CRITERIA_SPEC_v1.md section 6: a focus when at least 80% of his purchases lie inside it, an exclusion when
at most 5% lie in it; checked on the GICS industry tables of the WRDS step eq_ind_v1, which stay private), translated
to SEC SIC ranges. Only confirmed rules are listed.

Not listed, with the reason: Kantesaria's stated exclusions (health care, technology hardware, energy, materials,
utilities, real estate, banks) could not be confirmed from the industry tables, which do not print small cells; the
frozen Kantesaria screen (screens/kan.py) applies them from his words alone. Nygren and Fitch state that no industry
is off limits. Robotti's fields (energy services, building materials, other cyclical industry) are not confirmed as
a focus by the rule of section 6.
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
            "ranges": [[6000, 6323, "Banks, lenders, brokers and insurers"], [6325, 6411, "Banks, lenders, brokers and insurers"],
                       [6710, 6726, "Financial holding companies"]]},
    # health plans (6324) left out on 2026-12-31 (V04_REGISTRATION A22 item 5; the note of 2026-12-23): the sector map
    # of screens/ver.py classes them as health care, so they were never ranked inside the financial sector
    # Version 2 of the reading (2026-12-23). Each industry below is one he names as a business he does not buy, and
    # each is confirmed as an exclusion by the rule of spec section 6. Named and not listed: traditional asset managers
    # (the industry table has no such line) and "discretionary" products (not an industry).
    # How the codes draw the line (ranges corrected after the independent check, before the screen ran on the site):
    #   insurance = companies that underwrite risk (6311 life, 6321 accident and health, 6331 property and casualty,
    #               6351 surety, 6361 title, 6399); health plans (6324) and insurance brokers (6411) stay in
    #   the car industry = car and truck makers (3711), parts (3714), tyres (3011), motorcycles (3751); makers of
    #               truck bodies, trailers and motor homes (3713, 3715, 3716) stay in
    #   retail = store and online retail (52xx-57xx, 59xx incl. 5961); restaurants (58xx) stay in
    #   airlines = scheduled and charter (4512, 4522); air couriers (4513) and airports (4581) stay in
    #   telephone carriers = 4812 and 4813: he says wireless, and the code does not separate it from other carriers
    #   electric and gas utilities = 4911, 4924-4939 and power producers (4991): he says utilities that burn fossil
    #               fuel, which the code cannot tell apart; gas pipelines (4922-4923) and water (4941) stay in
    "HOH": {"mode": "exclude", "label": "banking, insurance, the car industry, retail, airlines, telephone carriers "
                                         "or electric and gas utilities",
            "why": "He keeps a list of industries he does not buy and calls them bad businesses: banks (too much "
                   "debt), insurance, the car industry, retail, airlines, wireless telecom and utilities that burn "
                   "fossil fuel. Where the industry codes draw the line: insurers are the companies that underwrite "
                   "risk (health plans and insurance brokers stay in); the car industry is car and truck makers, "
                   "parts, tyres and motorcycles; retail includes online retail. The codes do not separate wireless "
                   "from other telephone carriers, or utilities that burn fossil fuel from the rest, so all telephone "
                   "carriers and all electric and gas utilities, power producers included, are left out.",
            "ranges": [[6020, 6036, "Banks"], [6311, 6323, "Insurance"], [6331, 6399, "Insurance"],
                       [3011, 3011, "Car industry"], [3711, 3711, "Car industry"], [3714, 3714, "Car industry"],
                       [3751, 3751, "Car industry"], [5200, 5799, "Retail"], [5900, 5999, "Retail"],
                       [4512, 4512, "Airlines"], [4522, 4522, "Airlines"], [4812, 4813, "Telephone carriers"],
                       [4911, 4911, "Electric and gas utilities"], [4924, 4939, "Electric and gas utilities"],
                       [4991, 4991, "Electric and gas utilities"]]},
}
