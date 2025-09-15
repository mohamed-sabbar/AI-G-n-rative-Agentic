# orchestrator_langgraph.py

from langgraph.graph import StateGraph, END
from typing import TypedDict, List
from Query_Understanding_Agent import QueryStructure
# ---- 1. Définition de l'état partagé ----
class DiagramState(TypedDict):
    user_query: str
    query_structure: QueryStructure
    retrieved_docs: List[str]
    best_doc: str
    generated_code: str
    is_valid: bool


# ---- 2. Importer tes agents ----
from Query_Understanding_Agent import query_understading_agent
from Retrieval_Agent import retrieval_agent
from Reranker_Agent import reranker_agent
from Generation_Agent import generation_agent
from validation_agent import validate_and_generate_diagram


# ---- 3. Fonctions adaptées à LangGraph ----
def query_step(state: DiagramState):
    qs = query_understading_agent(state["user_query"])
    state["query_structure"] = qs
    print(state["query_structure"])
    return state

def retrieval_step(state: DiagramState):
    print("#"*50)
    print(state["user_query"])
    docs = retrieval_agent(state["query_structure"])
    state["retrieved_docs"] = docs
    return state

def rerank_step(state: DiagramState):
    best = reranker_agent( state["user_query"],state["retrieved_docs"])
    state["best_doc"] = best
    return state

def generation_step(state: DiagramState):
    code = generation_agent(state["query_structure"], state["best_doc"])
    state["generated_code"] = code
    return state

def validation_step(state: DiagramState):
    ok = validate_and_generate_diagram(state["generated_code"])
    state["is_valid"] = ok
    return state



# ---- 4. Construction du graphe LangGraph ----
workflow = StateGraph(DiagramState)

workflow.add_node("query", query_step)
workflow.add_node("retrieval", retrieval_step)
workflow.add_node("rerank", rerank_step)
workflow.add_node("generation", generation_step)
workflow.add_node("validation", validation_step)


# transitions
workflow.set_entry_point("query")
workflow.add_edge("query", "retrieval")
workflow.add_edge("retrieval", "rerank")
workflow.add_edge("rerank", "generation")
workflow.add_edge("generation", "validation")





# ---- 5. Compiler le graphe ----
app = workflow.compile()

# ---- 6. Exemple d’exécution ----
if __name__ == "__main__":
    initial_state = {
        "user_query": "diagramme de classe SelectionManager avec PlantUML",
        "query_structure": {},
        "retrieved_docs": [],
        "best_doc": "",
        "generated_code": "",
        "is_valid": False,
       
    }

    final_state = app.invoke(initial_state)
    print("✅ Code généré :")
    print(final_state['generated_code'])
