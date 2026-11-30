"""Per-machine app settings (theme, language) stored next to the store config."""
import json

from utils.store_config import get_config_path

DEFAULTS = {"theme": "blue", "language": "ar"}


def _read() -> dict:
    try:
        with get_config_path().open("r", encoding="utf-8-sig") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def get(key: str):
    return _read().get(key, DEFAULTS.get(key))


def set_value(key: str, value) -> None:
    data = _read()
    data[key] = value
    path = get_config_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
    except OSError:
        pass  # settings are a convenience; never block the cashier on a write error
