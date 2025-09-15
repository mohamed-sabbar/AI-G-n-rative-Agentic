# retrieval_hybrid_agent.py
from rank_bm25 import BM25Okapi
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from typing import List
import numpy as np
import os, re

# -------------------------
# 1. Initialisation des embeddings
# -------------------------
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")

def load_index(diagram_type: str):
    """
    Charge l'index FAISS correspondant au type de diagramme
    """
    current_dir = os.path.dirname(__file__)  # dossier du script (agent/)
    project_root = os.path.dirname(current_dir)  # remonte à la racine
    index_path = os.path.join(project_root, "rag", "storage", f"index_{diagram_type}")
    return FAISS.load_local(index_path, embeddings, allow_dangerous_deserialization=True)

# -------------------------
# 2. Retrieval Hybride
# -------------------------
def retrieval_hybrid_agent(query_structure, k: int = 5, alpha: float = 0.5) -> List[str]:
    """
    Recherche hybride BM25 + embeddings.
    """
    # ---- 1. Charger FAISS ----
    diagram_type = query_structure.diagram_type.lower()
    match = re.search("uml|c4|mermaid|mindmap", diagram_type)
    if not match:
        raise ValueError(f"Type de diagramme non reconnu: {diagram_type}")
    diagram_type_clean = match.group(0)

    vector_store = load_index(diagram_type_clean)
    retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": k})
    
    # Construire la requête
    search_query = f"{query_structure.diagram_type} {query_structure.subject} {query_structure.constraints}"
    
    # ---- 2. Recherche embeddings via FAISS ----
    docs = retriever.get_relevant_documents(search_query)
    doc_texts = [doc.page_content for doc in docs]
    
    if not doc_texts:
        return []
    
    # ---- 3. BM25 ----
    tokenized_docs = [d.lower().split() for d in doc_texts]
    bm25 = BM25Okapi(tokenized_docs)
    tokenized_query = search_query.lower().split()
    bm25_scores = bm25.get_scores(tokenized_query)
    
    # ---- 4. Scores embeddings ----
    # Ici, FAISS a déjà retourné les documents, donc on simule en donnant score=1.0 (tous proches)
    emb_scores = np.linspace(1.0, 0.5, num=len(doc_texts))  # tu peux raffiner avec distance réelle
    
    # ---- 5. Fusion des scores ----
    combined_scores = alpha * bm25_scores + (1 - alpha) * emb_scores
    
    # ---- 6. Trier ----
    ranked_indices = np.argsort(combined_scores)[::-1][:k]
    results = [doc_texts[i] for i in ranked_indices]
    return results

# -------------------------
# 3. Exemple d’utilisation
# -------------------------
if __name__ == "__main__":
    from Query_Understanding_Agent import query_understading_agent

    user_query = "donne moi diagramme de classe d'une application de jeu de cartes  de  avec PlantUML"
    
    query_struct = query_understading_agent(user_query)
    print("Structure de requête :", query_struct.model_dump())

    results = retrieval_hybrid_agent(query_struct, k=3, alpha=0.6)
    print("\nDocuments pertinents (hybride) :")
    for i, doc in enumerate(results, 1):
        print(f"[Doc{i}] {doc}...\n")
