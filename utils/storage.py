import json
import os
from datetime import datetime

HISTORY_DIR = "conversations"


def save_history(history, filename: str = None) -> str:
    """Sauvegarde l'historique (liste de tuples (role, content)) dans un fichier JSON."""
    os.makedirs(HISTORY_DIR, exist_ok=True)

    if filename is None:
        filename = f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    path = os.path.join(HISTORY_DIR, filename)

    serializable = [{"role": role, "content": content} for role, content in history]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(serializable, f, ensure_ascii=False, indent=2)

    return path


def load_history(path: str):
    """Recharge un historique depuis un fichier JSON, sous forme de liste de tuples."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [(item["role"], item["content"]) for item in data]


def list_saved_conversations():
    """Liste les fichiers de conversations sauvegardées, du plus récent au plus ancien."""
    os.makedirs(HISTORY_DIR, exist_ok=True)
    files = os.listdir(HISTORY_DIR)
    return sorted(files, reverse=True)
