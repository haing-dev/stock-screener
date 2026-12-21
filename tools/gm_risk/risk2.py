"""gm-3.1.0-risk2: F1 and F3 without the cost ceiling (gm/CHANGES.md, first entry "risk version gm-3.1.0-risk2",
registered 2026-12-21 with the referee's corrections, docs/research/weakness_check/checks/REFEREE_RISK2_NO_CEILING.md).

Item 1: RISK2 = gm.config.variant(gm.config.A1_INCUMBENT, name="gm-3.1.0-risk2", vol_floor = deep copy of
tools.gm_risk.risk.VOL_FLOOR, gross_weights = deep copy of tools.gm_risk.risk.GROSS_WEIGHTS), no cost_ceiling key.
Item 2: gm/, tools/gm_risk/risk.py and tools/gm_risk/run.py are not edited; RISK2 runs through risk.py's own wrappers
(risk.installed(); the keys are read from the config). F1 (vol_floor) acts through the wrapped gm.vol.estimate and
family_positions exactly as for gm-3.0.0-risk; F2 is absent, so the wrappers mask no score (the exclusion record is an
all-False frame and 'f2_h' is None); F3 is the plain engine key gross_weights.

Nothing here computes a number: this module only defines the config and checks its definition (no data is read).
"""
import copy
import json

from tools.gm_risk import risk as RK

VERSION = "gm-3.1.0-risk2, code 1.0.0"
NAME = "gm-3.1.0-risk2"
CODE_VERSION = "1.0.0"
RUNNING_COUNT = 13          # entry item 12: rule changes made after a result, from this entry


def _config():
    from gm import config as CF
    return CF.variant(CF.A1_INCUMBENT, name=NAME, vol_floor=copy.deepcopy(RK.VOL_FLOOR),
                      gross_weights=copy.deepcopy(RK.GROSS_WEIGHTS))


RISK2 = _config()


def config_hash(cfg=None):
    from gm import config as CF
    return CF.cfg_hash(RISK2 if cfg is None else cfg)


def check_definition(cfg=None):
    """-> list of problems (empty = cfg is RISK2 exactly as item 1 writes it): the incumbent's keys unchanged, the name,
    no cost_ceiling key, vol_floor equal to (and a copy of) risk.VOL_FLOOR, gross_weights equal to (and a copy of)
    risk.GROSS_WEIGHTS, and the config passes risk.check_supported."""
    from gm import config as CF
    c = RISK2 if cfg is None else cfg
    inc = CF.A1_INCUMBENT
    out = []
    if c.get("name") != NAME:
        out.append("name %r is not %r" % (c.get("name"), NAME))
    if "cost_ceiling" in c:
        out.append("a cost_ceiling key is present (F2 must be absent)")
    if c.get("vol_floor") != RK.VOL_FLOOR:
        out.append("vol_floor differs from tools.gm_risk.risk.VOL_FLOOR")
    elif c.get("vol_floor") is RK.VOL_FLOOR:
        out.append("vol_floor is the same object as risk.VOL_FLOOR (a deep copy is registered)")
    if c.get("gross_weights") != RK.GROSS_WEIGHTS:
        out.append("gross_weights differ from tools.gm_risk.risk.GROSS_WEIGHTS")
    elif c.get("gross_weights") is RK.GROSS_WEIGHTS:
        out.append("gross_weights is the same object as risk.GROSS_WEIGHTS (a deep copy is registered)")
    keys = set(c) | set(inc)
    for k in sorted(keys - {"name", "vol_floor", "gross_weights"}):
        if c.get(k) != inc.get(k) or ((k in c) != (k in inc)):
            out.append("key %s differs from gm.config.A1_INCUMBENT" % k)
    for k in ("vol_floor", "gross_weights"):
        if k in inc:
            out.append("A1_INCUMBENT already holds %s (variant would merge, not set)" % k)
    try:
        RK.check_supported(c)
    except NotImplementedError as e:
        out.append("risk.check_supported refuses it: %s" % e)
    return out


def validate_names(cfg, columns):
    """risk.validate_config (F1 groups vs the panel columns) plus the check risk.py applies only to names starting
    with gm-3.0.0-risk: gross_weights written in full for exactly these columns (item 1: 'F3 exactly item 4')."""
    out = RK.validate_config(cfg, columns)
    gw = cfg.get("gross_weights")
    if gw is not None and set(gw) != set(columns):
        out.append("gross_weights not written in full for these columns (missing %s, extra %s)" % (
            sorted(set(columns) - set(gw))[:5], sorted(set(gw) - set(columns))[:5]))
    return out


def describe(cfg=None):
    """One printable line: name, hash, keys (as run.py's CONFIG lines)."""
    c = RISK2 if cfg is None else cfg
    gw = c.get("gross_weights")
    return "%-28s hash %s | vol_floor %s | cost_ceiling %s | gross_weights %s" % (
        c["name"], config_hash(c), "yes" if c.get("vol_floor") else "no",
        json.dumps(c["cost_ceiling"]) if "cost_ceiling" in c else "no",
        "written in full (%d columns, not 1.0: %s)" % (len(gw), ", ".join(
            "%s %.1f" % (k, v) for k, v in gw.items() if v != 1.0)) if gw else "no")
