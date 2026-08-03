import os
from config import ONLINE
from core.chain import build_chain, build_llm
from core.personas import PERSONAS
from core.summarizer import maybe_summarize
from utils.storage import save_history, load_history, list_saved_conversations
from utils.tokens import count_tokens, count_prompt_tokens, estimate_session_total


def choose_persona() -> str:
    personas_list = list(PERSONAS.keys())
    print("Choisis un persona pour l'assistant :")
    for i, name in enumerate(personas_list, start=1):
        print(f"  {i}. {name}")

    choice = input("Ton choix (numéro, ou Entrée pour le défaut) : ").strip()
    if choice == "":
        return personas_list[0]

    try:
        return personas_list[int(choice) - 1]
    except (ValueError, IndexError):
        print("Choix invalide, persona généraliste utilisé par défaut.\n")
        return personas_list[0]


def choose_conversation():
    conversations = list_saved_conversations()
    if not conversations:
        return []

    print("\nConversations sauvegardées :")
    print("  0. Nouvelle conversation")
    for i, name in enumerate(conversations, start=1):
        print(f"  {i}. {name}")

    choice = input(
        "Charger une conversation (numéro, ou Entrée pour nouvelle) : "
    ).strip()
    if choice in ("", "0"):
        return []

    try:
        path = os.path.join("conversations", conversations[int(choice) - 1])
        history = load_history(path)
        print(f"✅ Conversation chargée depuis : {path}\n")
        return history
    except (ValueError, IndexError):
        print("Choix invalide, nouvelle conversation démarrée.\n")
        return []


def main():
    persona_name = choose_persona()
    system_message = PERSONAS[persona_name]

    current_online = ONLINE
    chain = build_chain(system_message)

    history = choose_conversation()

    print(f"Assistant prêt en mode '{persona_name}'. Tape 'exit' pour quitter.\n")

    total_tokens = estimate_session_total(system_message, history)
    if total_tokens > 0:
        print(
            f"🔢 Tokens déjà comptabilisés dans la conversation chargée : {total_tokens}\n"
        )

    try:
        while True:
            q = input("Vous : ")
            if q.lower() in ("quit", "exit"):
                break

            reponse_complete = ""
            try:
                print("Assistant : ", end="", flush=True)
                for chunk in chain.stream({"history": history, "question": q}):
                    texte = chunk.content
                    print(texte, end="", flush=True)
                    reponse_complete += texte
                print()
            except Exception as e:
                mode_actuel = "Groq" if current_online else "Ollama"
                print(f"\n⚠️  Erreur avec le mode actuel ({mode_actuel}) : {e}")
                print("🔁 Tentative de bascule vers l'autre mode...\n")

                try:
                    current_online = not current_online
                    chain = build_chain(system_message, online_override=current_online)
                    reponse_complete = ""
                    print("Assistant : ", end="", flush=True)
                    for chunk in chain.stream({"history": history, "question": q}):
                        texte = chunk.content
                        print(texte, end="", flush=True)
                        reponse_complete += texte
                    print()
                except Exception as e2:
                    print(f"\n❌ Impossible de contacter Groq ou Ollama : {e2}")
                    print(
                        "   Vérifie ta connexion internet, ta clé API (.env), ou que Ollama tourne bien (`ollama serve`).\n"
                    )
                    continue

            tokens_in = count_prompt_tokens(system_message, history, q)
            tokens_out = count_tokens(reponse_complete)
            total_tokens += tokens_in + tokens_out

            print(
                f"🔢 Tokens — prompt envoyé (system+historique+question) : {tokens_in} | réponse : {tokens_out} | total session : {total_tokens}\n"
            )

            history += [("human", q), ("ai", reponse_complete)]

            # --- Résumé automatique si l'historique devient trop long ---
            try:
                summary_llm, _ = build_llm(online_override=current_online)
                history, summarized = maybe_summarize(summary_llm, history)
                if summarized:
                    print(
                        "🗜️  Historique résumé automatiquement pour économiser des tokens.\n"
                    )
            except Exception:
                # Le résumé est un bonus : s'il échoue, on continue sans bloquer la conversation
                pass
    finally:
        if history:
            path = save_history(history)
            print(f"\n💾 Conversation sauvegardée dans : {path}")


if __name__ == "__main__":
    main()
