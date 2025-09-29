import json
import os
import re
from langchain.memory import ConversationBufferMemory
import spacy
import os



# ============================================================
# 📘 Script : Gestion de l'historique et traitement des requêtes pour diagrammes
#
# Objectif :
# - Charger et sauvegarder l'historique des diagrammes (memory.json).
# - Détecter le type de diagramme demandé (UML, C4, mindmap...).
# - Extraire les mots-clés avec spaCy pour mieux comprendre la requête.
# - Résoudre les références de l'utilisateur (ex: "le premier", "le deuxième", "ce diagramme").
# - Fournir le code associé à une requête précédente si nécessaire.
#
# Fichiers utilisés :
# - memory.json  → stockage de l'historique des requêtes et diagrammes générés
# - diagram.png  → rendu d’un diagramme (non utilisé directement ici mais pour cohérence projet)
#
# Auteur : Mohamed Sabbar
# ============================================================

# ----------------------------
# 📂 Gestion des chemins
# ----------------------------

# Obtenir le chemin absolu du dossier agents
current_file_dir = os.path.dirname(os.path.abspath(__file__))
AGENTS_DIR = current_file_dir

# Pour memory.json
MEMORY_PATH = os.path.join(AGENTS_DIR, "memory.json")

# Pour diagram.png
DIAGRAM_PATH = os.path.join(AGENTS_DIR, "diagram.png")
# ===============================
# 1. Initialisation
# ===============================
memory = ConversationBufferMemory(memory_key="chat_history")

# Charger spaCy pour NLP
nlp = spacy.load("en_core_web_sm")

# Emplacement du fichier JSON
MEMORY_FILE = MEMORY_PATH

# Charger l'historique depuis le JSON
def load_diagram_history():
    """
    Charge l’historique des diagrammes depuis memory.json.
    
    Retour :
        list : contenu JSON chargé, ou liste vide si fichier absent ou corrompu
    """
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []

# Sauvegarder l'historique dans le JSON
def save_diagram_history(diagram_history):
    """
    Sauvegarde l’historique des diagrammes dans memory.json.
    
    Paramètres :
        diagram_history (list) : liste des requêtes/diagrammes à stocker
    """
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(diagram_history, f, indent=4, ensure_ascii=False)

# Charger en mémoire
diagram_history = load_diagram_history()

# ===============================
# 2. Détection du type de diagramme
# ===============================
DIAGRAM_TYPES = {
    "uml_class": ["classe", "class"],
    "uml_sequence": ["séquence", "sequence"],
    "uml_activation": ["activation"],
    "uml_activity": ["activité", "activity"],
    "c4_context": ["c4 context", "context"],
    "c4_container": ["c4 container", "container"],
    "c4_component": ["c4 component", "component"],
    "mindmap": ["mindmap", "carte mentale"]
}

def detect_type(query: str) -> str:
    """
    Détecte le type de diagramme demandé dans une requête utilisateur.
    
    Paramètres :
        query (str) : texte fourni par l'utilisateur
    
    Retour :
        str : type détecté ("uml_class", "c4_context", "mindmap", ...) ou "inconnu"
    """
    q = query.lower()
    for type_name, keywords in DIAGRAM_TYPES.items():
        if any(k in q for k in keywords):
            return type_name
    return "inconnu"

# ===============================
# 3. Extraction des mots-clés
# ===============================
def extract_keywords(text: str):
    """
    Extrait les mots-clés (noms, verbes, noms propres) d’un texte avec spaCy.
    
    Paramètres :
        text (str) : texte fourni
    
    Retour :
        list[str] : liste des mots-clés en minuscules et lemmatisés
    """
    doc = nlp(text)
    return [token.lemma_.lower() for token in doc if token.pos_ in ("NOUN", "PROPN", "VERB")]

# ===============================
# 4. Fonction utilitaire pour éviter les sous-chaînes
# ===============================
def contains_word(text: str, word: str) -> bool:
    """
    Vérifie que 'word' apparaît comme mot entier dans 'text'.
    
    Exemple :
        contains_word("le premier diagramme", "premier") → True
    """
    return re.search(rf"\b{re.escape(word)}\b", text, flags=re.IGNORECASE) is not None

# ===============================
# 5. Résolution des références
# ===============================
def resolve_reference(user_query: str):
    """
    Résout une référence à un diagramme précédent (ex: "le premier", "ce diagramme").
    
    Paramètres :
        user_query (str) : requête utilisateur
    
    Retour :
        dict | None : dictionnaire d’un diagramme stocké ou None si pas trouvé
    """
    q = user_query.lower()
    related_diagram = None

    if contains_word(q, "premier") and diagram_history:
        related_diagram = diagram_history[0]
    elif (contains_word(q, "deuxieme") or contains_word(q, "deuxième")) and len(diagram_history) > 1:
        related_diagram = diagram_history[1]
    elif any(contains_word(q, w) for w in ["son", "sa", "ce", "cette"]):
        related_diagram = diagram_history[-1] if diagram_history else None

    return related_diagram

# ===============================
# 6. Traitement des requêtes
# ===============================
def process_query(user_query: str):
    """
    Traite une requête utilisateur et cherche un lien avec l’historique.
    
    Paramètres :
        user_query (str) : texte fourni par l’utilisateur
    
    Retour :
        dict : {
            "requete_liee": str,   # requête associée si trouvée
            "code_genere": str     # code du diagramme associé
        }
    """
    related_diagram = resolve_reference(user_query)

    if related_diagram:
        memory.save_context({"input": user_query}, {"output": related_diagram.get("requete", "")})
        # Retourne un dictionnaire JSON
        return {
            "requete_liee": related_diagram.get("requete", ""),
            "code_genere": related_diagram.get("code_genere", "")
        }

    return {
        "requete_liee": "",
        "code_genere": ""
    }

# ===============================
# 7. Pipeline complet
# ===============================
def pipeline(user_query: str) -> str:
    """
    Pipeline global de traitement :
    - Vérifie si la requête fait référence à un diagramme précédent
    - Retourne le code associé
    
    Paramètres :
        user_query (str) : texte fourni
    
    Retour :
        str : code du diagramme lié, ou chaîne vide si aucun trouvé
    """
    result = process_query(user_query)
    # Retour JSON
    response_json = json.dumps(result, ensure_ascii=False, indent=4)
    print(f"\n🔎 Query: {user_query}")
    if not result["requete_liee"]:
        print("❌ Aucun lien trouvé → '' ")
    else:
        print(f"📝 Requête liée: {result['requete_liee']}")
        print(f"💻 Code associé: {result['code_genere']}")
        print("#"*50)
        
    return result['code_genere']


