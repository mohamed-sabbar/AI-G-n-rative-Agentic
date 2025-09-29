
# ============================================================
# 📘 Script : Query Understanding Agent
#
# Objectif :
# - Analyser la requête utilisateur et extraire :
#   1. Le type exact de diagramme (uml, c4, mindmap, etc.)
#   2. Le sujet principal du diagramme
#   3. Les contraintes ou précisions demandées
# - Retourne une structure JSON strictement définie (QueryStructure)
#
# Dépendances :
# - langchain_ollama.ChatOllama
# - langchain.prompts.ChatPromptTemplate
# - pydantic.BaseModel
# ============================================================

from langchain.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field
import json
import re
# ============================================================
# 1. Définir la structure attendue
# ============================================================
class QueryStructure(BaseModel):
    """
    Structure standardisée pour la sortie de l’agent de compréhension.

    Attributs :
    ----------
    diagram_type : str
        Type exact de diagramme (uml, c4, mindmap, ou sous-type comme uml_class)
    subject : str
        Sujet principal du diagramme (ex : SelectionManager, UserService)
    constraints : str
        Contraintes ou précisions demandées par l’utilisateur
    """
    diagram_type: str = Field(..., description="Type de diagramme (uml, c4, mindmap, etc.)")
    subject: str = Field(..., description="Le sujet principal du diagramme (ex: SelectionManager, UserService)")
    constraints: str = Field(..., description="Contraintes ou précisions demandées par l’utilisateur")

# ============================================================
# 2. Initialiser le LLM Ollama
# ============================================================
llm = ChatOllama(
    model="llama3.1:latest",
    temperature=0
)


# ============================================================
# 3. Prompt pour analyser la requête
# ============================================================
prompt = ChatPromptTemplate.from_template("""
Tu es un agent qui analyse des requêtes utilisateur et qui décide le type exact de diagramme demandé.

Règles :
1. Le diagramme doit être l'un des types suivants : ["uml", "c4", "mindmap"]     
Si il est de type uml:
  -en type de diagramme fait uml_catrgorie par exemple si un diagramme de classe faire uml_class                               
2. Ne change pas la requête de l'utilisateur selon ce que tu penses, choisis exactement le type demandé
3. Extrais le sujet principal et les contraintes et en contraints 
4. Réponds STRICTEMENT en JSON, rien d'autre

Format JSON attendu :
{{"diagram_type": "...", "subject": "...", "constraints": "..."}}

Requête utilisateur : "{user_query}"
""")


# ============================================================
# 4. Fonction Agent
# ============================================================
def query_understading_agent(user_query: str) -> QueryStructure:
    """
    Analyse la requête utilisateur et retourne une QueryStructure.

    Paramètres :
    ----------
    user_query : str
        Requête complète de l’utilisateur (ex: "Génère un diagramme UML de classe...")

    Retour :
    -------
    QueryStructure
        Objet contenant diagram_type, subject et constraints

    ⚠️ Exceptions :
    ----------------
    - ValueError si le JSON n’est pas trouvé dans la réponse du LLM.
    """
    final_prompt = prompt.format_messages(user_query=user_query)
    response = llm.invoke(final_prompt)
    content = response.content

    # Extraire le JSON entre accolades
    match = re.search(r'\{.*\}', content, re.DOTALL)
    if not match:
        raise ValueError(f"Impossible de trouver le JSON dans la réponse : {content}")

    data = json.loads(match.group())
    print(QueryStructure(**data))
    print(QueryStructure(**data).constraints)
    # Retourne un objet Pydantic QueryStructure
    return QueryStructure(**data)


    
   
