"""Devloper Suresh customization layer for the recovered engine.

Applied at runtime after mobile_bridge.init_engine():

- New guest accounts get Suresh-style nicknames with superscript digits:
    Nihal⁸³⁴ / Nihal⁸³⁴⁵ / Nihal³⁶⁹⁰¹²
  (game server accepts max 12 characters, so names stay within 9-12 chars)
- New guest passwords use the SURESH_PASS_ prefix.

This module only patches local name/password generation. It does not run any
extra network request or account bio update.
"""

import random

NAME_PART = "Nihal"
SUPERSCRIPT_DIGITS = "⁰¹²³⁴⁵⁶⁷⁸⁹"
PASSWORD_PREFIX = "Nihal"


def _sup(n):
    # First digit 1-9, rest 0-9, matching the Suresh superscript style.
    first = random.choice(SUPERSCRIPT_DIGITS[1:])
    rest = "".join(random.choices(SUPERSCRIPT_DIGITS, k=max(0, n - 1)))
    return first + rest


def make_suresh_name(*args, **kwargs):
    """Return a Suresh-style nickname within the game's 12-char name limit.

    Nihal = 6 chars, so 3-6 superscript digits keeps the total at 9-12 chars
    (longer two-part patterns are rejected by MajorRegister with
    BR_ACCOUNT_INVALID_NAME_LEN).
    """
    return NAME_PART + _sup(random.choice((3, 4, 5, 6)))


def apply(mb):
    """Install Suresh nickname + password prefix hooks on the loaded engine."""
    engine = getattr(mb, "engine", None)

    targets = []
    for mod in (
        getattr(mb, "account_creator", None),
        getattr(mb, "fast_creator", None),
        getattr(engine, "fast_creator", None),
    ):
        if mod is None:
            continue
        if any(mod is seen for seen in targets):
            continue
        targets.append(mod)
        if hasattr(mod, "_make_name"):
            mod._make_name = make_suresh_name
        if hasattr(mod, "NAME_PREFIX"):
            mod.NAME_PREFIX = NAME_PART
        if hasattr(mod, "PASSWORD_PREFIX"):
            mod.PASSWORD_PREFIX = PASSWORD_PREFIX
        if hasattr(mod, "GEN_NAME_PREFIX"):
            mod.GEN_NAME_PREFIX = NAME_PART

    if engine is not None:
        if hasattr(engine, "GEN_NAME_PREFIX"):
            engine.GEN_NAME_PREFIX = NAME_PART
        if hasattr(engine, "_gen_name"):
            engine._gen_name = make_suresh_name

    return {
        "name_prefix": NAME_PART,
        "password_prefix": PASSWORD_PREFIX,
    }
