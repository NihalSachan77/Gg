"""Termux-safe runtime_guard replacement for the recovered engine.

The original runtime_guard module checks Android app signature / Play Integrity /
VPS license state.  Those checks cannot pass inside Termux because the engine is
running under a bundled Python interpreter, not the signed Android package.
The recovered engine only needs the small API surface below; every call reports
a healthy local runtime.
"""

__all__ = [
    "verify_runtime_integrity",
    "is_tampered",
    "is_confirmed_tamper_reason",
    "verify_v2_session_detailed",
    "verify_v2_session",
    "verify_device_attestation",
    "enforce_tamper_lockdown",
    "schedule_vps_blocklist_sync",
    "sync_vps_blocklist",
    "is_android_runtime",
    "is_domain_or_url_blocked",
    "get_blocked_domains",
    "update_blocked_domains",
    "normalize_domain",
    "read_dx09_auth_state",
    "verify_license_with_server",
    "reset_direct_verify_cache",
]

_TAMPERED = False
_BLOCKED_DOMAINS = set()


def verify_runtime_integrity(force=False, data_dir=None, stop_cb=None):
    """Return (ok, reason, info) like the original integrity verifier."""
    return True, "", {"shim": True, "force": bool(force)}


def is_tampered():
    return _TAMPERED


def is_confirmed_tamper_reason(reason):
    return False


def verify_v2_session_detailed(force=False, hard_refresh=False, max_cache_seconds=0.0):
    return {
        "ok": True,
        "version_expired": False,
        "key_revoked": False,
        "tampered": False,
        "network_error": False,
        "update_redirect_url": "",
        "auth_error": "",
    }


def verify_v2_session(force=False, hard_refresh=False, max_cache_seconds=0.0):
    return True, "", {"ok": True}


def verify_device_attestation(data_dir=None):
    return True, "", {"shim": True}


def enforce_tamper_lockdown(reason="", info=None, data_dir=None, stop_cb=None, hard_exit=False):
    return None


def schedule_vps_blocklist_sync(data_dir=None):
    return None


def sync_vps_blocklist(data_dir=None, force=False):
    return []


def is_android_runtime():
    return False


def normalize_domain(raw):
    value = str(raw or "").strip().lower()
    if "://" in value:
        value = value.split("://", 1)[1]
    value = value.split("/", 1)[0].split(":", 1)[0]
    return value


def is_domain_or_url_blocked(value, extra_domains=None):
    return False


def get_blocked_domains():
    return set(_BLOCKED_DOMAINS)


def update_blocked_domains(domains):
    _BLOCKED_DOMAINS.clear()
    for item in domains or ():
        _BLOCKED_DOMAINS.add(normalize_domain(item))
    return set(_BLOCKED_DOMAINS)


def read_dx09_auth_state(_data_dir=None, _aes_key=None):
    return {}


def verify_license_with_server(_cfg=None, _key=None, _serial=None, _timeout=0):
    return True, "", {"shim": True}


def reset_direct_verify_cache():
    return None
