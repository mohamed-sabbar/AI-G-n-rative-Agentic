from langchain_ollama import ChatOllama
from Query_Understanding_Agent import query_understading_agent
from Retrieval_Agent import retrieval_agent
from Reranker_Agent import reranker_agent
from Generation_Agent import generation_agent
llm = ChatOllama(
    model="deepseek-coder:6.7b",
    temperature=0
)
def refine_agent(code:str,user_requete:str)->str:
    prompt = f"""
Tu es un agent expert en génération et amélioration de diagrammes (PlantUML, Mermaid, UML, C4, Mindmap).

Contexte :
- Requête utilisateur : "{user_requete}"
- Diagramme généré (peut contenir des erreurs ou être hors-sujet) :
{code}

Règles strictes :
1. Vérifie si ce diagramme correspond vraiment à la requête.
   - S'il est incorrect → génère un diagramme entièrement nouveau.
   - S'il est correct mais imparfait → corrige et améliore-le.
2. Respecte absolument le langage demandé (PlantUML, Mermaid, etc.).
3. Complète les informations manquantes de manière cohérente avec la requête.
4. Ne renvoie **que le code du diagramme** dans un bloc markdown, sans texte, sans excuses.

⚠️ Format de sortie attendu :
```plantuml
@startuml
... ton diagramme corrigé ...
@enduml
"""
    response = llm.invoke(prompt)
    return response.content.strip()
if __name__=="__main__":
        # Requête utilisateur
    user_query = "donne moi diagramme de classe d'une application de jeu de cartes  de  avec PlantUML"

    # Étape 1 : Compréhension de la requête
    query_struct = query_understading_agent(user_query)

    # Étape 2 : Récupération de documents
    docs = retrieval_agent(query_struct)

    # Étape 3 : Reranking
    best_doc = reranker_agent(user_query, docs)

    # Étape 4 : Génération du diagramme final
    diagram_code = generation_agent(user_query, best_doc)
    the_new_code=refine_agent(diagram_code,user_query)
    print("#"*30)
    print(the_new_code)