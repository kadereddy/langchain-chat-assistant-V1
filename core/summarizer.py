from langchain_core.messages import HumanMessage
import config


def summarize_history(llm, history) -> str:
    """Demande au modèle un résumé concis d'un extrait de conversation."""
    conversation_text = "\n".join(
        f"{'Utilisateur' if role == 'human' else 'Assistant'} : {content}"
        for role, content in history
    )

    prompt_text = (
        "Voici un extrait d'une conversation. Résume-le en conservant les informations "
        "importantes (noms, préférences, décisions, faits marquants), en 4-5 phrases "
        "maximum, de façon neutre et factuelle :\n\n" + conversation_text
    )

    result = llm.invoke([HumanMessage(content=prompt_text)])
    return result.content


def maybe_summarize(llm, history, max_turns: int = None, keep_recent: int = None):
    """
    Si l'historique dépasse `max_turns` échanges (question+réponse), résume les
    plus anciens et ne garde en clair que les `keep_recent` derniers échanges.
    Le résumé est injecté comme un message unique au début de l'historique.

    Retourne (nouvel_historique, resume_effectue: bool).
    """
    max_turns = max_turns if max_turns is not None else config.MAX_HISTORY_TURNS
    keep_recent = keep_recent if keep_recent is not None else config.KEEP_RECENT_TURNS

    nb_turns = len(history) // 2
    if nb_turns <= max_turns:
        return history, False

    split_index = len(history) - (keep_recent * 2)
    old_part = history[:split_index]
    recent_part = history[split_index:]

    summary = summarize_history(llm, old_part)
    new_history = [("ai", f"[Résumé des échanges précédents] {summary}")] + recent_part

    return new_history, True
