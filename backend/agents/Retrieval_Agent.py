from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from typing import List
import os
import re

# ============================================================
# 📘 Script : Retrieval Agent pour la recherche de diagrammes
#
# Objectif :
# - Charger des index FAISS contenant des représentations vectorielles de diagrammes.
# - Effectuer une recherche de similarité (via embeddings HuggingFace).
# - Récupérer les documents les plus pertinents pour répondre à une requête structurée.
#
# Dépendances :
# - langchain_community (FAISS)
# - langchain_huggingface (HuggingFaceEmbeddings)
# - sentence-transformers/all-mpnet-base-v2 (modèle d'embedding)
#
# Auteur : Mohamed Sabbar
# ============================================================

# -------------------------
# 1. Chargement des embeddings
# -------------------------
# Modèle utilisé pour convertir les phrases/requêtes en vecteurs numériques
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")

def load_index(diagram_type: str):
    """
    Charge l'index FAISS correspondant au type de diagramme.
    
    Paramètres :
        diagram_type (str) : type de diagramme ("uml", "c4", "mindmap", ...)
    
    Retour :
        FAISS : objet vector store chargé
    """
    current_dir = os.path.dirname(__file__)  # dossier du script (agent/)
    project_root = os.path.dirname(current_dir)  # remonte à la racine
    index_path = os.path.join(project_root, "rag", "storage", f"index_{diagram_type}")
    return FAISS.load_local(index_path, embeddings, allow_dangerous_deserialization=True)

# -------------------------
# 2. Définir le Retrieval Agent
# -------------------------
def retrieval_agent(query_structure,k: int = 5, threshold: float = 0.65) -> List[str]:
    """
    Récupère les documents pertinents à partir d’une requête structurée.
    
    Paramètres :
        query_structure (object) : contient au moins :
            - diagram_type (str) : type de diagramme ("uml_class", "c4_context", ...)
            - subject (str)       : sujet principal de la requête
            - constraints (str)   : contraintes éventuelles
        k (int) : nombre de résultats à récupérer (par défaut = 5)
        threshold (float) : score minimum de similarité (non utilisé directement ici)
    
    Retour :
        List[str] : liste des contenus de documents pertinents
    """
    # Charger le vector store correspondant au type de diagramme
    
    print(query_structure.diagram_type.lower())
    match = (
    re.search(r'\buml(?=(_|$))', query_structure.diagram_type.lower(), re.IGNORECASE)
    or re.search(r'\bc4(?=(_|$))', query_structure.diagram_type.lower(), re.IGNORECASE)
    or re.search(r'\bmindmap(?=(_|$))', query_structure.diagram_type.lower(), re.IGNORECASE)
)
    

    diagram_type_clean = match.group(0)
    
    
     
    vector_store = load_index(diagram_type_clean)
    retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 5})

    # Construire la requête à partir de la structure de la requête
    search_query = f"{query_structure.diagram_type} {query_structure.subject} {query_structure.constraints}"

    # Récupérer les documents
    docs = retriever.get_relevant_documents(search_query)

    # Retourner le contenu des documents
    return [doc.page_content for doc in docs]

