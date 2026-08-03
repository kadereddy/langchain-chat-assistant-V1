import tiktoken

# cl100k_base est utilisé comme estimateur générique (compatible OpenAI/Groq/Llama en approximation)
_encoding = tiktoken.get_encoding("cl100k_base")


def count_tokens(text: str) -> int:
    """Retourne une estimation du nombre de tokens contenus dans le texte."""
    if not text:
        return 0
    return len(_encoding.encode(text))


def count_prompt_tokens(system_message: str, history, question: str) -> int:
    """
    Estime le nombre de tokens du prompt COMPLET réellement envoyé au modèle
    à chaque appel : system prompt + tout l'historique + la nouvelle question.
    C'est ce total qui reflète le mieux la consommation réelle, car l'historique
    entier est renvoyé à chaque tour (pas juste la dernière question).
    """
    parts = [system_message]
    for _, content in history:
        parts.append(content)
    parts.append(question)

    full_text = "\n".join(parts)
    return count_tokens(full_text)


def estimate_session_total(system_message: str, history) -> int:
    """
    Recalcule le total de tokens qu'aurait consommé une conversation déjà existante,
    en rejouant tour par tour l'historique (comme si chaque échange avait eu lieu
    en direct). Utile quand on recharge une conversation sauvegardée : le compteur
    doit refléter tout ce qui a déjà été échangé, pas repartir de zéro.
    """
    total = 0
    running_history = []

    i = 0
    while i < len(history) - 1:
        _, question = history[i]
        _, answer = history[i + 1]

        tokens_in = count_prompt_tokens(system_message, running_history, question)
        tokens_out = count_tokens(answer)
        total += tokens_in + tokens_out

        running_history += [history[i], history[i + 1]]
        i += 2

    return total
