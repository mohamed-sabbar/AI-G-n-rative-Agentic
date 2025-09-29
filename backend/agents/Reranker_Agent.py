# ============================================================
# 📘 Script : Reranker Agent
#
# Objectif :
# - Utiliser un LLM (ici DeepSeek-Coder via Ollama) pour classer/reranker
#   une liste de documents récupérés par un Retrieval Agent.
# - Retourner le document le plus pertinent par rapport à une requête utilisateur.
#
# Dépendances :
# - langchain_ollama (ChatOllama)
# - re (pour l’extraction du numéro de document choisi)
#
# Auteur : Mohamed Sabbar
# ============================================================

from langchain_ollama import ChatOllama
from typing import List, Tuple

# -------------------------
# 1. Définition du LLM pour le reranking
# -------------------------
# On utilise DeepSeek-Coder (6.7B paramètres) via Ollama,
# avec température = 0 pour maximiser la cohérence et réduire l’aléatoire.
llm = ChatOllama(
    model="deepseek-coder:6.7b",
    temperature=0
)

# -------------------------
# 2. Définir le Reranker Agent
# -------------------------
def reranker_agent(user_query: str, documents: List[str]) -> str:
    """
    Classe/rerank une liste de documents et retourne le plus pertinent.
    
    Paramètres :
        user_query (str) : la requête utilisateur
        documents (List[str]) : liste de documents textuels à comparer
    
    Retour :
        str : contenu du document jugé le plus pertinent
    """
    # Construire le prompt pour le LLM
    # 👉 On liste les documents récupérés et on demande au LLM
    #    de renvoyer uniquement le numéro du plus pertinent.
    prompt = f"""
Tu es un agent qui choisit le document le plus pertinent pour une requête utilisateur.
Requête : "{user_query}"

Voici les documents récupérés : 
{chr(10).join([f"Doc{i+1}: {doc}..." for i, doc in enumerate(documents)])}

Tâche : Retourne **uniquement le numéro** du document le plus pertinent (ex: Doc1, Doc2, ...).
"""

    # Appel LLM
    response = llm.invoke(prompt)
    content = response.content.strip()

    # Extraire le numéro du document
    import re
    match = re.search(r'Doc(\d+)', content)
    if not match:
        # ⚠️ Si le LLM ne donne pas de numéro clair → fallback : premier document
        return documents[0]
    
    doc_index = int(match.group(1)) - 1
    return documents[doc_index]


