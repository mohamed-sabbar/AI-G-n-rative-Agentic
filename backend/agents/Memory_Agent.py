from langchain.memory import ConversationBufferMemory
from langchain_ollama import ChatOllama
from agents.Understand_Context import pipeline
import json
import os 
import os
# ============================================================
# 1. Gestion des chemins et fichiers
# ============================================================

# Obtenir le chemin absolu du dossier contenant ce fichier (agents/)

current_file_dir = os.path.dirname(os.path.abspath(__file__))
AGENTS_DIR = current_file_dir

# Pour memory.json
MEMORY_PATH = os.path.join(AGENTS_DIR, "memory.json")

# Pour diagram.png
DIAGRAM_PATH = os.path.join(AGENTS_DIR, "diagram.png")
# ============================================================
# 2. Memory Agent (sauvegarde en mémoire)
# ============================================================
def memory_agent(user_input: str, generated_diagram: str) -> None:
    """
    Ajoute une nouvelle entrée dans la mémoire persistante (memory.json).

    ⚡ Rôle :
    ------------------
    - Stocke chaque requête utilisateur et son diagramme généré.
    - Conserve l’historique pour réutilisation ou amélioration future.

    ⚡ Entrées :
    ------------------
    - user_input (str)        : La requête utilisateur.
    - generated_diagram (str) : Le code du diagramme généré par l’agent.

    ⚡ Sortie :
    ------------------
    - None (sauvegarde uniquement dans memory.json)
    """
    json_file = MEMORY_PATH

    # Si le fichier existe, charger son contenu, sinon liste vide
    if os.path.exists(json_file):
        with open(json_file, "r", encoding="utf-8") as f:
            try:
                memory_data = json.load(f)
            except json.JSONDecodeError:
                memory_data = []
    else:
        memory_data = []

    # Nouvelle entrée
    new_entry = {
        "requete": user_input,
        "code_genere": generated_diagram
    }

    # Ajouter l’entrée
    memory_data.append(new_entry)

    # Sauvegarder
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(memory_data, f, indent=4, ensure_ascii=False)

    print("💾 Mémoire mise à jour.")
    
# ============================================================
# 3. Recherche en mémoire
# ============================================================

def search_if_exist(query: str) :
    """
    Vérifie si une requête similaire existe déjà dans la mémoire.

    ⚡ Rôle :
    ------------------
    - Appelle le pipeline de compréhension de contexte (Understand_Context).
    - Retourne un booléen et un résultat associé.

    ⚡ Entrée :
    ------------------
    - query (str) : Requête utilisateur à rechercher.

    ⚡ Sortie :
    ------------------
    - (bool, result) :
        → True + résultat si une correspondance est trouvée
        → False + valeur brute sinon
    """
    status = pipeline(query)
    
    return bool(status),status  # True si result non vide, sinon False


    
 


