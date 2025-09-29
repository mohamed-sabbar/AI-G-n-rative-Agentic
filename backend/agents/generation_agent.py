# generation_agent.py

from langchain_ollama import ChatOllama

import re
# ============================================================
# 1. Initialiser le LLM
# ============================================================
# On utilise le modèle LLaMA 3.1 (version locale via Ollama).
# Ce LLM sera spécialisé pour générer du code de diagrammes.
llm = ChatOllama(
    model="llama3.1:latest",
    temperature=0
)

# ============================================================
# 2. Définir le Generation Agent
# ============================================================



def generation_agent(user_query: str, best_doc: str) -> str:
    """
    Agent de génération de diagrammes.

    ⚡ Rôle :
    ------------------
    - Prend la requête utilisateur (user_query) et le document sélectionné
      comme pertinent (best_doc).
    - Génère un code de diagramme complet (PlantUML, Mermaid, C4, etc.)
      en respectant strictement la syntaxe.
    
    ⚡ Entrées :
    ------------------
    - user_query (str) : La question ou la demande initiale de l’utilisateur.
    - best_doc (str)   : Le document le plus pertinent trouvé par le Reranker.

    ⚡ Sortie :
    ------------------
    - (str) : Le code du diagramme généré (texte brut).
    """

    # =========================
    # Construire le prompt LLM
    # =========================
    prompt = f"""
Tu es un agent spécialisé en génération de diagrammes (PlantUML, Mermaid, C4, etc.).

Requête utilisateur :
{user_query}

Document pertinent sélectionné :
{best_doc}

⚠️ RÈGLES STRICTES (OBLIGATOIRES) :
- Tu dois TOUJOURS produire un code de diagramme, jamais une réponse vide
- Génère uniquement le code complet du diagramme correspondant.
- Respecte la syntaxe exacte du type demandé (PlantUML, Mermaid, etc.).
- Ne retourne rien d'autre que le code du diagramme.

"""
     # =========================
    # Appeler le modèle LLM
    # =========================
    response = llm.invoke(prompt)
    # La réponse contient directement le code du diagramme

    return response

