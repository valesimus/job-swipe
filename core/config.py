# Настройки из config.json (в корне проекта) поверх значений по умолчанию. Вместо правки кода: меняй config.json.
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT = {
    "loop_minutes": 30, "sources": {}, "min_score_show": 30, "max_age_days": 30,
    "alive_check": True, "telegram": False, "min_score_notify": 50, "max_notify_per_run": 10,
}


def load():
    cfg = dict(DEFAULT)
    try:
        with open(os.path.join(ROOT, "config.json"), encoding="utf-8") as f:
            cfg.update(json.load(f))
    except Exception:
        pass
    return cfg
