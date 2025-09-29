# ============================================================
# 📘 Script : RAG Agent avec FAISS et Ollama
#
# Objectif :
# - Récupérer des documents pertinents depuis un index FAISS
#   basé sur des embeddings HuggingFace.
# - Générer une réponse à partir d'une requête utilisateur
#   en combinant RAG (retrieval + LLM Ollama).
# ============================================================
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_ollama import ChatOllama
from langchain.chains import RetrievalQA
from langchain.chains.question_answering import load_qa_chain
import os
# ============================================================
# 1. Embeddings
# ============================================================
# Modèle HuggingFace pour transformer texte en vecteurs
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# ============================================================
# 2. Chargement de l'index FAISS
# ============================================================
def load_vector(diagram_type:str):
    """
    Charge l'index FAISS correspondant au type de diagramme.
    
    Paramètres :
    -----------
    diagram_type : str
        Type de diagramme pour lequel charger l'index (ex: "uml", "c4", "mindmap")
    
    Retour :
    -------
    FAISS
        Objet FAISS chargé prêt à l'emploi
    """
    index_path = os.path.join("storage", f"index_{diagram_type}")
    return FAISS.load_local(
    index_path,
    embeddings,
    allow_dangerous_deserialization=True
)
# Récupérateur
retriever = load_vector("uml").as_retriever(search_type="similarity", search_kwargs={"k": 5})

# ============================================================
# 3. Initialisation du LLM Ollama
# ============================================================
llm = ChatOllama(
    model="llama3.1",       # Modèle Ollama installé localement
    temperature=0
)

# ============================================================
# 4. Création de la chaîne RAG
# ============================================================
rag_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff", # type de chain "stuff" (concatène tous les docs)
    retriever=retriever,  # vecteur FAISS utilisé pour récupération
    return_source_documents=True # retourner également les documents sources
)


