import os
import streamlit as st
from config import ONLINE
from core.chain import build_chain, build_llm
from core.personas import PERSONAS
from core.summarizer import maybe_summarize
from utils.storage import save_history, load_history, list_saved_conversations
from utils.tokens import count_tokens, count_prompt_tokens, estimate_session_total

st.set_page_config(page_title="Assistant LangChain", page_icon="💬", layout="centered")

# --- Initialisation de l'état de session ---
if "page" not in st.session_state:
    st.session_state.page = "accueil"

if "history" not in st.session_state:
    st.session_state.history = []

if "persona" not in st.session_state:
    st.session_state.persona = list(PERSONAS.keys())[0]

if "online" not in st.session_state:
    st.session_state.online = ONLINE

if "chain" not in st.session_state:
    st.session_state.chain = build_chain(
        PERSONAS[st.session_state.persona], online_override=st.session_state.online
    )

if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = 0


# =========================================================
# PAGE D'ACCUEIL
# =========================================================
def show_landing_page():
    st.title("💬 Assistant conversationnel LangChain")
    st.markdown(
        "Un assistant de chat qui **se souvient de la conversation**, "
        "fonctionne **en ligne ou hors ligne**, et s'adapte au rôle que tu lui donnes."
    )

    st.divider()

    st.subheader("✨ Fonctionnalités")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            "**🧠 Mémoire de conversation**\n\n"
            "L'assistant garde le contexte des échanges précédents pendant toute la session."
        )
        st.markdown(
            "**⚡ Réponses en streaming**\n\n"
            "Le texte s'affiche mot par mot, comme ChatGPT."
        )
        st.markdown(
            "**🌐 Mode en ligne / hors ligne**\n\n"
            "Bascule automatiquement entre Groq (cloud) et Ollama (local), "
            "selon ta connexion internet — et en cas d'erreur en cours de route."
        )
        st.markdown(
            "**🎭 Personas interchangeables**\n\n"
            "Change le rôle de l'assistant à la volée : professeur, coach, "
            "expert technique, ou généraliste."
        )

    with col2:
        st.markdown(
            "**💾 Sauvegarde des conversations**\n\n"
            "Enregistre l'historique sur disque et reprends-le plus tard."
        )
        st.markdown(
            "**🔢 Suivi des tokens**\n\n"
            "Estimation en temps réel des tokens consommés (system prompt "
            "+ historique + question), par message et pour la session."
        )
        st.markdown(
            "**🗜️ Résumé automatique**\n\n"
            "Les échanges anciens sont résumés automatiquement pour limiter "
            "la consommation de tokens sur les longues conversations."
        )

    st.divider()

    st.caption("Construit avec LangChain (LCEL), Groq, Ollama et Streamlit.")

    if st.button("🚀 Lancer l'assistant", type="primary", use_container_width=True):
        st.session_state.page = "chat"
        st.rerun()


# =========================================================
# PAGE CHAT
# =========================================================
def show_chat_page():
    st.title("💬 Assistant conversationnel LangChain")

    with st.sidebar:
        if st.button("⬅️ Retour à l'accueil"):
            st.session_state.page = "accueil"
            st.rerun()

        st.divider()

        # --- Statut du mode actuel ---
        if st.session_state.online:
            st.success("🌐 Mode EN LIGNE (Groq)")
        else:
            st.info("📴 Mode HORS LIGNE (Ollama)")

        st.header("⚙️ Paramètres")

        # --- Choix du persona (system prompt) à la volée ---
        persona_choice = st.selectbox(
            "Rôle de l'assistant",
            options=list(PERSONAS.keys()),
            index=list(PERSONAS.keys()).index(st.session_state.persona),
        )
        if persona_choice != st.session_state.persona:
            st.session_state.persona = persona_choice
            st.session_state.chain = build_chain(
                PERSONAS[persona_choice], online_override=st.session_state.online
            )
            st.rerun()

        st.divider()

        # --- Compteur de tokens ---
        st.subheader("🔢 Tokens consommés")
        st.metric("Total (session)", st.session_state.total_tokens)

        st.divider()

        # --- Sauvegarde de la conversation ---
        st.subheader("💾 Sauvegarde")
        if st.button("Sauvegarder la conversation"):
            if st.session_state.history:
                path = save_history(st.session_state.history)
                st.success(f"Sauvegardé : {path}")
            else:
                st.warning("Aucune conversation à sauvegarder pour l'instant.")

        # --- Chargement d'une conversation existante ---
        st.subheader("📂 Charger une conversation")
        saved = list_saved_conversations()
        if saved:
            selected_file = st.selectbox(
                "Fichiers disponibles", options=["-- Aucun --"] + saved
            )
            if selected_file != "-- Aucun --" and st.button("Charger"):
                path = os.path.join("conversations", selected_file)
                loaded_history = load_history(path)
                st.session_state.history = loaded_history
                st.session_state.total_tokens = estimate_session_total(
                    PERSONAS[st.session_state.persona], loaded_history
                )
                st.rerun()
        else:
            st.caption("Aucune conversation sauvegardée pour l'instant.")

        st.divider()
        if st.button("🔄 Nouvelle conversation"):
            st.session_state.history = []
            st.session_state.total_tokens = 0
            st.rerun()

    # --- Affichage de l'historique existant ---
    for role, content in st.session_state.history:
        with st.chat_message("user" if role == "human" else "assistant"):
            st.markdown(content)

    # --- Saisie utilisateur ---
    question = st.chat_input("Écris ton message...")

    if question:
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            placeholder = st.empty()
            reponse_complete = ""

            try:
                for chunk in st.session_state.chain.stream(
                    {"history": st.session_state.history, "question": question}
                ):
                    reponse_complete += chunk.content
                    placeholder.markdown(reponse_complete + "▌")
                placeholder.markdown(reponse_complete)

            except Exception as e:
                mode_actuel = "Groq" if st.session_state.online else "Ollama"
                st.warning(
                    f"⚠️ Erreur avec le mode actuel ({mode_actuel}) : {e}\n\n🔁 Tentative de bascule..."
                )

                try:
                    st.session_state.online = not st.session_state.online
                    st.session_state.chain = build_chain(
                        PERSONAS[st.session_state.persona],
                        online_override=st.session_state.online,
                    )
                    reponse_complete = ""
                    for chunk in st.session_state.chain.stream(
                        {"history": st.session_state.history, "question": question}
                    ):
                        reponse_complete += chunk.content
                        placeholder.markdown(reponse_complete + "▌")
                    placeholder.markdown(reponse_complete)

                except Exception as e2:
                    st.error(
                        f"❌ Impossible de contacter Groq ou Ollama : {e2}\n\n"
                        "Vérifie ta connexion internet, ta clé API (.env), "
                        "ou que Ollama tourne bien (`ollama serve`)."
                    )
                    st.stop()

            tokens_in = count_prompt_tokens(
                PERSONAS[st.session_state.persona], st.session_state.history, question
            )
            tokens_out = count_tokens(reponse_complete)
            message_tokens = tokens_in + tokens_out
            st.session_state.total_tokens += message_tokens

            st.caption(
                f"🔢 Prompt envoyé (system+historique+question) : {tokens_in} | "
                f"Réponse : {tokens_out} | Total pour ce message : {message_tokens}"
            )

        st.session_state.history += [("human", question), ("ai", reponse_complete)]

        # --- Résumé automatique si l'historique devient trop long ---
        try:
            summary_llm, _ = build_llm(online_override=st.session_state.online)
            st.session_state.history, summarized = maybe_summarize(
                summary_llm, st.session_state.history
            )
            if summarized:
                st.toast(
                    "🗜️ Historique résumé automatiquement pour économiser des tokens."
                )
        except Exception:
            pass  # le résumé est un bonus, on ne bloque pas la conversation s'il échoue

        st.rerun()


# =========================================================
# ROUTAGE
# =========================================================
if st.session_state.page == "accueil":
    show_landing_page()
else:
    show_chat_page()
