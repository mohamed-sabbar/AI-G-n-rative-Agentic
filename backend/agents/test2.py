from langchain.memory import ConversationBufferMemory
import spacy

# ===============================
# 1. Initialisation mémoire + NLP
# ===============================
memory = ConversationBufferMemory(memory_key="chat_history")
diagram_history = []

# Charger spaCy pour NLP
nlp = spacy.load("en_core_web_sm")

# ===============================
# 2. Types de diagrammes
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
    """Détecter le type de diagramme à partir de la requête"""
    q = query.lower()
   
    for type_name, keywords in DIAGRAM_TYPES.items():
        
        if any(k in q for k in keywords):
            return type_name
    return "inconnu"

# ===============================
# 3. Extraction des mots-clés
# ===============================
def extract_keywords(text: str):
    """Extraire noms, noms propres et verbes pour mots-clés"""
    doc = nlp(text)
    return [token.lemma_.lower() for token in doc if token.pos_ in ("NOUN", "PROPN", "VERB")]

# ===============================
# 4. Résolution des références
# ===============================
def resolve_reference(user_query: str):
    """Résout les références comme 'son diagramme', 'premier', 'deuxième'"""
    query_lower = user_query.lower()
    related_diagram = None

    if "premier" in query_lower and diagram_history:
        related_diagram = diagram_history[0]
    elif ("deuxieme" in query_lower or "deuxième" in query_lower) and len(diagram_history) > 1:
        related_diagram = diagram_history[1]
    elif "son" in query_lower or "sa" in query_lower:
        related_diagram = diagram_history[-1] if diagram_history else None

    return related_diagram

# ===============================
# 5. Traitement des requêtes
# ===============================
def process_query(user_query: str):
    related_diagram = resolve_reference(user_query)
    print(related_diagram)

    if not related_diagram:
        keywords = extract_keywords(user_query)
        print(keywords)
        diag_type = detect_type(user_query)
        new_diagram = {
            "query": user_query,
            "keywords": keywords,
            "type": diag_type
        }
        diagram_history.append(new_diagram)
        related_diagram = new_diagram

    memory.save_context({"input": user_query}, {"output": related_diagram["query"]})
    return related_diagram

# ===============================
# 6. Pipeline complet
# ===============================
def pipeline(user_query: str):
    related_diagram = process_query(user_query)
    print(f"\n🔎 Query: {user_query}")
    print(f"📝 Diagramme lié: {related_diagram['query']} ({related_diagram['type']})")
    print(f"✅ Réponse: [FAKE GENERATION] {related_diagram['query']}")

# ===============================
# 7. Exemple d'utilisation
# ===============================
if __name__ == "__main__":
    pipeline("Donne-moi un diagramme de classe pour une application de gestion de stock")
    print("#"*30)
    pipeline("Donne-moi son diagramme de séquence")
    print("#"*30)
    pipeline("Donne-moi un diagramme de sequence pour une application d'examens")
    print("#"*30)
    pipeline("Donne-moi son diagramme de classe")
    print("#"*30)
    pipeline("Donne-moi son diagramme de activation du premier diagramme")
    print("#"*30)
    pipeline("Donne-moi un diagramme de activation pour une application de jeu de cartes")
    print("#"*30)
    pipeline("Donne-moi son diagramme de classe")
    print("#"*30)
    pipeline("Donne-moi son diagramme de activation du deuxieme diagramme")
    pipeline("Donne-moi son diagramme de ksjksfjsjf du 9989 diagramme")
    
