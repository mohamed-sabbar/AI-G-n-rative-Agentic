# ============================================================
# 📘 Script : Orchestrator LangGraph
#
# Objectif :
# - Orchestrer les différents agents (compréhension, retrieval,
#   reranking, génération, raffinement, validation, mémoire).
# - Construire un pipeline LangGraph piloté par un état partagé
#   (DiagramState) qui circule entre les étapes.
#
# Composants utilisés :
# - LangGraph (StateGraph, END)
# - Agents maison (Query, Retrieval, Reranker, Generation,
#   Refinement, Validation, Memory)
#
# Auteur : Mohamed Sabbar
# ============================================================

from langgraph.graph import StateGraph, END
from typing import TypedDict, List
from agents.Query_Understanding_Agent import QueryStructure
import re

# ---- 1. Définition de l'état partagé ----
class DiagramState(TypedDict):
    """
    Structure de l'état global qui circule entre les étapes du graphe.
    """
    is_found: bool # Indique si une version existe déjà en mémoire
    user_query: str  # Requête utilisateur brute
    query_structure: QueryStructure # Représentation structurée de la requête
    retrieved_docs: List[str] # Documents récupérés via RAG
    best_doc: str # Document sélectionné après reranking
    generated_code: str # Code produit par le générateur
    refined_code: str # Code corrigé/raffiné
    is_valid: bool # Résultat de la validation (Kroki ok ?)


def extrait_type(text:str):
    """
    Détecte si le code contient un mot-clé de type de diagramme
    (plantuml ou mermaid).
    """
    if match:=(re.search(r"\bplantuml\b", text, re.IGNORECASE) or re.search(r"\bmermaid\b", text, re.IGNORECASE)):
      return match.group(0).lower()
    


# ---- 2. Importer tes agents ----
from agents.Query_Understanding_Agent import query_understading_agent
from agents.Retrieval_Agent import retrieval_agent
from agents.Reranker_Agent import reranker_agent
from agents.Generation_Agent import generation_agent
from agents.validation_agent import validate_and_generate_diagram
from agents.Memory_Agent import search_if_exist, memory_agent
from agents.Refinement_Agent import refine_agent

# ---- 3. Fonctions adaptées à LangGraph ----
def query_step(state: DiagramState):
    """
    Étape 1 : Analyse la requête utilisateur et produit une QueryStructure.
    """
    qs = query_understading_agent(state["user_query"])
    state["query_structure"] = qs

    return state

def retrieval_step(state: DiagramState):
    """
    Étape 2 : Récupère des documents pertinents depuis la base RAG.
    """
    docs = retrieval_agent(state["query_structure"])
    state["retrieved_docs"] = docs
    return state

def rerank_step(state: DiagramState):
    """
    Étape 3 : Classe les documents et conserve le plus pertinent.
    """
    best = reranker_agent(state["user_query"], state["retrieved_docs"])
    state["best_doc"] = best
    return state

def generation_step(state: DiagramState):
    """
    Étape 4 : Génère un premier code de diagramme basé sur le document retenu.
    """
    code = generation_agent(state["query_structure"], state["best_doc"])
    state["generated_code"] = code
    return state

def refine_step(state: DiagramState):
    """
    Étape 5 : Raffine ou corrige le code généré
    (ou celui existant en mémoire si trouvé).
    """
   
    refine_code = refine_agent(state["generated_code"] or state['is_found'][1] , state["user_query"])
    state["refined_code"] = refine_code
    return state

def validation_step(state: DiagramState):
    """
    Étape 6 : Valide le code avec Kroki (vérifie que le rendu est possible).
    """
    candidate_code = state["refined_code"] or state["generated_code"]
    
    ok = validate_and_generate_diagram(candidate_code)
    state["is_valid"] = ok
    return state

def search_in_memory_step(state: DiagramState):
    """
    Étape 0 : Recherche si un diagramme existe déjà en mémoire
    pour éviter un recalcul inutile.
    """
    is_found = search_if_exist(state["user_query"])
    state["is_found"] = is_found
    return state

def save_memory(state: DiagramState):
    """
    Étape finale : Sauvegarde en mémoire le code validé
    (ou le code généré si raffinement échoue).
    """
    def extract_text(code):
        if hasattr(code, "content"):
            return code.content
        return code  # si c'est déjà une chaîne

    code_to_save = extract_text(state["refined_code"]) if state["is_valid"] else extract_text(state["generated_code"])

    memory_agent(
        state["user_query"],
        code_to_save
    )
    return state


# ---- 4. Construction du graphe LangGraph ----
workflow = StateGraph(DiagramState)

workflow.add_node("query", query_step)
workflow.add_node("retrieval", retrieval_step)
workflow.add_node("rerank", rerank_step)
workflow.add_node("generation", generation_step)
workflow.add_node("refinement", refine_step)
workflow.add_node("validation", validation_step)
workflow.add_node("exist", search_in_memory_step)
workflow.add_node("save_memory", save_memory)

# Point d'entrée
workflow.set_entry_point("exist")

# ---- 5. Transitions ----
# Toutes les requêtes passent par refinement agent
workflow.add_conditional_edges(
    "exist",
    lambda state: "refinement" if state["is_found"][0] else "query",
    {"refinement": "refinement", "query": "query"}
)

# Pipeline normal
workflow.add_edge("query", "retrieval")
workflow.add_edge("retrieval", "rerank")
workflow.add_edge("rerank", "generation")
workflow.add_edge("generation", "refinement")
workflow.add_edge("refinement", "validation")
workflow.add_edge("validation", "save_memory")
workflow.add_edge("save_memory", END)
# ---- 6. Compiler le graphe ----
app = workflow.compile()


