import inspect
import json
import sys
import time
import traceback
import app_payload.android_engine as m

if sys.__stdout__ is not None:
    sys.stdout = sys.__stdout__
if sys.__stderr__ is not None:
    sys.stderr = sys.__stderr__


def _patch_tracked_squad_restart():
    for mod_name in ("mobile_bridge", "engine.mobile_bridge", "main", "engine.main"):
        mod = sys.modules.get(mod_name)
        if not mod:
            continue
        engine = getattr(mod, "engine", None)
        for target in (mod, engine):
            if target is None:
                continue
            for attr in dir(target):
                if "squad_restart" not in attr:
                    continue
                fn = getattr(target, attr, None)
                if callable(fn) and not getattr(fn, "_patched_relogin", False):
                    def _wrap(*args, _orig=fn, **kwargs):
                        try:
                            sig = inspect.signature(_orig)
                            has_varkw = any(
                                p.kind == inspect.Parameter.VAR_KEYWORD
                                for p in sig.parameters.values()
                            )
                            if not has_varkw:
                                kwargs = {k: v for k, v in kwargs.items() if k in sig.parameters}
                        except Exception:
                            kwargs.pop("relogin", None)
                        return _orig(*args, **kwargs)
                    _wrap._patched_relogin = True
                    try:
                        setattr(target, attr, _wrap)
                    except Exception:
                        pass


def _tune_engine_delays(non_match=610, new_match=610, start_interval=610):
    for mod_name in ("main", "engine.main"):
        em = sys.modules.get(mod_name)
        if not em:
            continue
        em.NON_MATCH_RECONNECT_DELAY = non_match
        em.NEW_MATCH_DELAY = new_match
        em.START_MATCH_INTERVAL = start_interval


def parse_json(raw):
    try:
        return json.loads(raw)
    except Exception:
        return raw


def extract_logs(obj):
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        for key in ("logs", "items", "entries", "lines"):
            if isinstance(obj.get(key), list):
                return obj[key]
    return None


def fmt(val):
    if isinstance(val, (dict, list)):
        return json.dumps(val, ensure_ascii=False)
    return str(val)


def show_status():
    print("\n--- ACCOUNT COUNT ---")
    print(m.account_count())
    print("\n--- STATUS ---")
    data = parse_json(m.status_json())
    print(json.dumps(data, indent=2, ensure_ascii=False) if isinstance(data, (dict, list)) else data)


def show_accounts():
    print("\n--- ACCOUNTS ---")
    data = parse_json(m.accounts_json())
    print(json.dumps(data, indent=2, ensure_ascii=False) if isinstance(data, (dict, list)) else data)


def watch_logs(interval=1.5):
    print("\nLive logs chalu hain (menu par wapas jaane ke liye Ctrl+C dabayein)...\n")
    last_items = []
    last_raw = None
    last_status = None
    try:
        while True:
            _patch_tracked_squad_restart()
            _tune_engine_delays()
            raw_logs = m.logs_json()
            items = extract_logs(parse_json(raw_logs))
            if items is not None:
                if items != last_items:
                    overlap = 0
                    for k in range(min(len(last_items), len(items)), 0, -1):
                        if last_items[-k:] == items[:k]:
                            overlap = k
                            break
                    for entry in items[overlap:]:
                        print(fmt(entry))
                    last_items = list(items)
            elif raw_logs != last_raw:
                print(raw_logs)
                last_raw = raw_logs

            raw_status = m.status_json()
            if raw_status != last_status:
                print(f"[STATUS] {raw_status}")
                last_status = raw_status

            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nLog view band hua. Background task rokne ke liye option 4 (Stop) use karein.")


def menu():
    _patch_tracked_squad_restart()
    _tune_engine_delays()
    while True:
        try:
            count = m.account_count()
        except Exception as e:
            count = f"error: {e}"

        print("\n=== GuildGloryVPS CLI (android_engine) ===")
        print(f"ROOT: {m.ROOT} | Accounts: {count}")
        print("1. Status dekhein")
        print("2. Start engine (guild_id, region)")
        print("3. Generate bots (count, prefix, region, guild_id)")
        print("4. Stop engine")
        print("5. Live logs dekhein")
        print("6. Accounts JSON dekhein")
        print("7. Clear logs")
        print("8. Delete ALL bots")
        print("0. Exit")
        choice = input("\nOption choose karein: ").strip()

        try:
            if choice == "1":
                show_status()
            elif choice == "2":
                guild_id = input("Guild ID: ").strip()
                if not guild_id:
                    print("Guild ID khali nahi ho sakta.")
                    continue
                region = (input("Region [IND]: ").strip() or "IND").upper()
                _patch_tracked_squad_restart()
                _tune_engine_delays()
                ok = m.start(guild_id=guild_id, region=region)
                print(f"start() -> {ok}")
                if ok:
                    watch_logs()
            elif choice == "3":
                count_raw = input("Count [4]: ").strip() or "4"
                if not count_raw.isdigit() or int(count_raw) <= 0:
                    print("Count valid positive number hona chahiye.")
                    continue
                prefix = input("Prefix [Anurag]: ").strip() or "Anurag"
                region = (input("Region [IND]: ").strip() or "IND").upper()
                guild_id = input("Guild ID (optional, blank chhod sakte hain): ").strip()
                ok = m.generate(count=int(count_raw), prefix=prefix, region=region, guild_id=guild_id)
                print(f"generate() -> {ok}")
                if ok:
                    watch_logs()
            elif choice == "4":
                print(f"stop() -> {m.stop()}")
            elif choice == "5":
                watch_logs()
            elif choice == "6":
                show_accounts()
            elif choice == "7":
                m.clear_logs()
                print("Logs clear ho gaye.")
            elif choice == "8":
                confirm = input("Saare saved bots delete honge. Confirm karne ke liye YES likhein: ").strip()
                if confirm == "YES":
                    print(f"delete_all_bots() -> {m.delete_all_bots()}")
                else:
                    print("Cancel kar diya.")
            elif choice == "0":
                print("Exiting...")
                break
            else:
                print("Galat option.")
        except Exception:
            traceback.print_exc()


if __name__ == "__main__":
    menu()
