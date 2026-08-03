import os
import socket
from dotenv import load_dotenv

load_dotenv()


# --- Détection automatique de connexion internet ---
def is_online(host="8.8.8.8", port=53, timeout=2):
    try:
        socket.setdefaulttimeout(timeout)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((host, port))
        return True
    except OSError:
        return False


# --- Forçage manuel du mode (auto / online / offline) ---
FORCE_MODE = os.getenv("FORCE_MODE", "auto").lower()

if FORCE_MODE == "online":
    ONLINE = True
elif FORCE_MODE == "offline":
    ONLINE = False
else:
    ONLINE = is_online()

# --- Configuration des modèles ---
GROQ_MODEL = "llama-3.3-70b-versatile"
OLLAMA_MODEL = "llama3.2"
TEMPERATURE = 0.7

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# --- Résumé automatique de l'historique ---
# Au-delà de MAX_HISTORY_TURNS échanges, les plus anciens sont résumés
# automatiquement pour limiter la consommation de tokens sur les longues
# conversations. Les KEEP_RECENT_TURNS derniers échanges restent en clair.
MAX_HISTORY_TURNS = 6
KEEP_RECENT_TURNS = 4
