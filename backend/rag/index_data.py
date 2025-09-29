
# ============================================================
# 📘 Script : Indexation FAISS des datasets de diagrammes
#
# Objectif :
# - Charger des datasets JSON contenant des codes de diagrammes (UML, C4, Mindmap)
# - Transformer chaque entrée en Document LangChain
# - Construire un index FAISS pour chaque type de diagramme
# - Sauvegarder les index localement pour utilisation dans le pipeline RAG
# ============================================================

import os
import json
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.docstore.document import Document

# ============================================================
# 1. Charger les variables d'environnement
# ============================================================
load_dotenv()

# ============================================================
# 2. Configuration des chemins
# ============================================================
DATASET_PATHS = {
    "uml": "dataset/UML/dataset_UML.json",
    "c4": "dataset/C4/plantuml_c4_dataset.json",
    "mindmap": "dataset/mindmap/mindmap_dataset.json"
}
INDEX_DIR = "storage"

# ============================================================
# 3. Embeddings
# ============================================================
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")

# ============================================================
# 4. Fonctions utilitaires
# ============================================================
def load_dataset(file_path: str):
    """
    Charge un dataset JSON et retourne une liste de dictionnaires.
    
    Paramètres :
    -----------
    file_path : str
        Chemin vers le fichier JSON du dataset.
    
    Retour :
    -------
    List[dict] : liste d’entrées du dataset
    """
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def safe_to_str(value):
    """
    Transforme n'importe quelle valeur en string propre.
    
    - Les listes et dicts sont convertis en JSON string
    - None devient une chaîne vide
    """
    if value is None:
        return ""
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def build_documents(data):
    """
    Transforme les entrées JSON en objets Document de LangChain.
    
    Paramètres :
    -----------
    data : list
        Liste de dictionnaires représentant le dataset
    
    Retour :
    -------
    List[Document] : liste de documents prêts pour FAISS
    """
    documents = []
    for entry in data:
        # Contenu principal
        code = entry.get("code", "")
        content = safe_to_str(code)

        metadata = {
            "prompt": safe_to_str(entry.get("prompt", "")),
            "langage": safe_to_str(entry.get("langage", "")),
            "type": safe_to_str(entry.get("type", "")),
            "tags": safe_to_str(entry.get("tags", [])),
            "description": safe_to_str(entry.get("description", "")),
            "source": safe_to_str(entry.get("source", "")),
        }

        documents.append(Document(page_content=content, metadata=metadata))
    return documents


def index_dataset(dataset_name, dataset_path):
    """
    Construit et sauvegarde un index FAISS pour un dataset donné.
    
    Paramètres :
    -----------
    dataset_name : str
        Nom du dataset (uml, c4, mindmap)
    dataset_path : str
        Chemin vers le fichier JSON du dataset
    """
    print(f"\n📂 Indexation du dataset: {dataset_name}")
    data = load_dataset(dataset_path)
    documents = build_documents(data)

    # Construire l’index
    vector_store = FAISS.from_documents(documents, embeddings)

    # Sauvegarder
    index_path = os.path.join(INDEX_DIR, f"index_{dataset_name}")
    os.makedirs(INDEX_DIR, exist_ok=True)
    vector_store.save_local(index_path)

    print(f"✅ Index sauvegardé : {index_path} ({len(documents)} documents)")


