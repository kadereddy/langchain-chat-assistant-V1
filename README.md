# 💬 Assistant conversationnel LangChain

Un assistant de chat construit avec **LangChain (LCEL)**, qui se souvient du contexte de la conversation, répond en streaming mot par mot, et fonctionne aussi bien **en ligne (Groq)** qu'**hors ligne (Ollama)**.

Disponible en version **ligne de commande** et en version **interface web (Streamlit)**.

## ✨ Fonctionnalités

- 🧠 **Mémoire de conversation** — le contexte des échanges précédents est conservé
- ⚡ **Streaming mot par mot** — les réponses s'affichent progressivement, comme ChatGPT
- 🌐 **Bascule automatique en ligne / hors ligne** — utilise Groq si une connexion internet est détectée, sinon bascule sur Ollama en local (aucune clé requise)
- 🎭 **Personas interchangeables** — change le rôle de l'assistant à la volée (généraliste, professeur, coach, expert technique)
- 💾 **Sauvegarde et chargement de conversations** — l'historique est enregistré sur disque au format JSON
- 🔢 **Suivi des tokens consommés** — estimation via `tiktoken`, par message et pour la session entière
- 🖥️ **Interface Streamlit** — page d'accueil de présentation, puis interface de chat avec sidebar de contrôle

## 📁 Structure du projet

```
langchain-chat-assistant/
├── .env                  # clés API et config (non versionné, à créer soi-même)
├── .env.example           # modèle de configuration à copier
├── .gitignore
├── README.md
├── requirements.txt
├── main.py                 # point d'entrée CLI
├── app.py                  # point d'entrée Streamlit
├── config.py                # détection en ligne/hors ligne, config des modèles
├── core/
│   ├── chain.py              # construction de la chaîne LangChain (LCEL)
│   ├── prompts.py            # template de prompt (system + historique + question)
│   ├── personas.py           # rôles disponibles pour l'assistant
|   ├── summarizer.py         # resume automatique des echanges
├── utils/
│   ├── storage.py             # sauvegarde / chargement des conversations
│   └── tokens.py               # estimation du nombre de tokens
└── conversations/               # historiques sauvegardés (non versionnés)
```

## 🚀 Installation

**1. Cloner le projet et se placer dedans**

```bash
git clone https://github.com/kadereddy/langchain-chat-assistant-V1.git
cd langchain-chat-assistant
```

**2. Créer et activer un environnement virtuel**

```bash
python3 -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\Activate.ps1       # Windows PowerShell
```

**3. Installer les dépendances**

```bash
pip install -r requirements.txt
```

**4. Configurer les variables d'environnement**

Copie le fichier modèle puis renseigne ta propre clé :

```bash
cp .env.example .env
```

Édite `.env` et ajoute ta clé API Groq (obtenue sur https://console.groq.com/keys) :

```
GROQ_API_KEY=ta_cle_ici
FORCE_MODE=auto
```

**5. (Optionnel) Installer Ollama pour le mode hors ligne**

Télécharge Ollama sur https://ollama.com/download, puis récupère un modèle local :

```bash
ollama pull llama3.2
```

## ▶️ Lancer le projet

**Version ligne de commande :**

```bash
python main.py
```

**Version interface web (Streamlit) :**

```bash
streamlit run app.py
```

## ⚙️ Configuration du mode en ligne / hors ligne

La variable `FORCE_MODE` dans `.env` accepte trois valeurs :

| Valeur    | Comportement                                               |
| --------- | ---------------------------------------------------------- |
| `auto`    | Détecte automatiquement la connexion internet (par défaut) |
| `online`  | Force l'utilisation de Groq                                |
| `offline` | Force l'utilisation d'Ollama en local                      |

## 🔒 Sécurité

- Le fichier `.env` (contenant ta vraie clé API) est **exclu du dépôt Git** via `.gitignore` — ne le commit jamais.
- Le dossier `conversations/` (historiques de chat personnels) est également ignoré par Git.
- Utilise `.env.example` comme référence pour savoir quelles variables renseigner, sans jamais y mettre de vraies clés.

## 🛠️ Stack technique

- [LangChain](https://python.langchain.com/) (LCEL)
- [Groq](https://groq.com/) — inférence rapide en ligne
- [Ollama](https://ollama.com/) — modèles locaux hors ligne
- [Streamlit](https://streamlit.io/) — interface web
- [tiktoken](https://github.com/openai/tiktoken) — estimation du nombre de tokens
