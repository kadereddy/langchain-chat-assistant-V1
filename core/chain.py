from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama
from config import ONLINE, FORCE_MODE, GROQ_MODEL, OLLAMA_MODEL, TEMPERATURE
from core.prompts import build_prompt


def build_llm(online_override: bool = None):
    """
    Construit le modèle (Groq ou Ollama). online_override permet de forcer
    un mode précis (utilisé pour la bascule automatique en cas d'erreur,
    ou pour les appels de résumé qui n'ont pas besoin de tout reconstruire).
    """
    online = ONLINE if online_override is None else online_override

    if online_override is None:
        mode_info = (
            " (forcé via .env)"
            if FORCE_MODE != "auto"
            else " (détecté automatiquement)"
        )
    else:
        mode_info = " (bascule automatique)"

    if online:
        print(f"🌐 Mode EN LIGNE{mode_info} : utilisation de Groq\n")
        llm = ChatGroq(model=GROQ_MODEL, temperature=TEMPERATURE)
    else:
        print(f"📴 Mode HORS LIGNE{mode_info} : utilisation d'Ollama (local)\n")
        llm = ChatOllama(model=OLLAMA_MODEL, temperature=TEMPERATURE)

    return llm, online


def build_chain(
    system_message: str = "Tu es un assistant clair et pédagogue.",
    online_override: bool = None,
):
    llm, _ = build_llm(online_override)
    prompt = build_prompt(system_message)
    chain = prompt | llm
    return chain
