"""Committee -> industry map v1 (2026-11-28). JUDGEMENT, not law: which SEC SIC codes fall inside what a committee
(or Appropriations subcommittee) oversees, so a member's trade in such a company is flagged "committee-relevant".
Edit freely; bump VERSION and note it in congress/CHANGES.md. Codes = congress-legislators thomas_id (subcommittee =
parent + two digits). Ranges are inclusive SIC ranges."""

VERSION = "jurisdiction-1.0.0"

DEFENSE = [(3480, 3489), (3720, 3729), (3730, 3732), (3760, 3769), (3795, 3795), (3812, 3812), (8711, 8711)]
CYBER = [(7370, 7379), (3570, 3579), (3670, 3679)]
FINANCE = [(6000, 6799)]
HEALTH = [(2830, 2836), (3841, 3851), (8000, 8099), (6324, 6324), (5122, 5122), (5912, 5912)]
TELECOM = [(4800, 4899)]
ENERGY = [(1000, 1499), (2900, 2999), (4911, 4991), (4610, 4619), (4920, 4925), (3533, 3533)]
TRANSPORT = [(4000, 4799), (3710, 3716), (3740, 3743)]
AGRI = [(100, 999), (2000, 2099), (2870, 2879), (3523, 3523), (5150, 5159), (6200, 6221)]
INFRA = [(1600, 1629), (3530, 3537), (3240, 3241), (4941, 4941), (4950, 4959)]
SPACE = [(3760, 3769), (3720, 3729), (3663, 3663)]
TECH = [(7370, 7379), (3570, 3579), (3670, 3679), (4800, 4899)]
CHINA = [(3670, 3679), (3570, 3579), (7370, 7379), (3720, 3729), (3760, 3769), (2830, 2836)]

# code: (short name, sectors overseen)
MAP = {
    # House
    "HSAS": ("House Armed Services", DEFENSE),
    "HLIG": ("House Intelligence", DEFENSE + CYBER),
    "HSHM": ("House Homeland Security", DEFENSE + CYBER),
    "HSBA": ("House Financial Services", FINANCE),
    "HSIF": ("House Energy and Commerce", HEALTH + TELECOM + ENERGY + TECH),
    "HSAG": ("House Agriculture", AGRI),
    "HSPW": ("House Transportation and Infrastructure", TRANSPORT + INFRA),
    "HSII": ("House Natural Resources", ENERGY),
    "HSSY": ("House Science, Space, and Technology", SPACE + TECH),
    "HSWM": ("House Ways and Means (health and trade parts)", HEALTH),
    "HSZS": ("House Select Committee on the CCP", CHINA),
    "HSAP02": ("House Appropriations: Defense", DEFENSE),
    "HSAP15": ("House Appropriations: Homeland Security", DEFENSE + CYBER),
    "HSAP10": ("House Appropriations: Energy and Water", ENERGY),
    "HSAP07": ("House Appropriations: Labor, Health and Human Services", HEALTH),
    "HSAP01": ("House Appropriations: Agriculture", AGRI),
    "HSAP20": ("House Appropriations: Transportation and Housing", TRANSPORT + INFRA),
    "HSAP23": ("House Appropriations: Financial Services", FINANCE),
    # Senate
    "SSAS": ("Senate Armed Services", DEFENSE),
    "SLIN": ("Senate Intelligence", DEFENSE + CYBER),
    "SSGA": ("Senate Homeland Security and Governmental Affairs", DEFENSE + CYBER),
    "SSBK": ("Senate Banking", FINANCE),
    "SSCM": ("Senate Commerce, Science, and Transportation", TELECOM + TRANSPORT + TECH + SPACE),
    "SSEG": ("Senate Energy and Natural Resources", ENERGY),
    "SSEV": ("Senate Environment and Public Works", INFRA + ENERGY),
    "SSHR": ("Senate HELP", HEALTH),
    "SSFI": ("Senate Finance (health and trade parts)", HEALTH),
    "SSAF": ("Senate Agriculture", AGRI),
    "SSAP02": ("Senate Appropriations: Defense", DEFENSE),
    "SSAP14": ("Senate Appropriations: Homeland Security", DEFENSE + CYBER),
    "SSAP22": ("Senate Appropriations: Energy and Water", ENERGY),
    "SSAP18": ("Senate Appropriations: Labor, Health and Human Services", HEALTH),
    "SSAP01": ("Senate Appropriations: Agriculture", AGRI),
    "SSAP24": ("Senate Appropriations: Transportation and Housing", TRANSPORT + INFRA),
    "SSAP23": ("Senate Appropriations: Financial Services", FINANCE),
}


def covers(code, sic):
    """True if committee `code` oversees SIC `sic` (int)."""
    if sic is None or code not in MAP:
        return False
    return any(lo <= sic <= hi for lo, hi in MAP[code][1])
