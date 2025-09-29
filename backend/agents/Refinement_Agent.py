# ============================================================
# 📘 Script : Refine Agent
#
# Objectif :
# - Améliorer, corriger ou générer un diagramme (UML, C4, Mindmap)
#   en respectant des règles strictes de syntaxe et de validité.
# - Extraire uniquement le code du diagramme final,
#   prêt à être exécuté dans Kroki ou un autre renderer.
#
# Dépendances :
# - re (pour l’extraction via regex)
# - langchain_ollama.ChatOllama (LLM utilisé : llama3.1 via Ollama)
#
# Auteur : Mohamed Sabbbar
# ============================================================


import re
from langchain_ollama import ChatOllama

# -------------------------
# 1. Initialisation du LLM
# -------------------------
# On choisit llama3.1:latest avec une température = 0
# 👉 Objectif : maximiser la cohérence, éviter le côté créatif.

llm = ChatOllama(
    model="llama3.1:latest",
    temperature=0
)


def extraire_code(texte: str) -> str:
    
    """
    Extrait le code de diagramme (Mermaid ou PlantUML) contenu dans un texte.
    
    - Mermaid : capture entre ```mermaid ... ```
    - PlantUML : capture entre @startuml ... @enduml
    
    Paramètres :
        texte (str) : le texte complet (réponse brute du LLM)
    
    Retour :
        str : le code extrait (vide si rien trouvé)
    """




    # Regex pour Mermaid (capture le contenu entre ```mermaid ... ```)
    pattern_mermaid = r"```mermaid\s+([\s\S]*?)```"
    # Regex pour PlantUML (capture entre @startuml et @enduml)
    pattern_plantuml = r"(@startuml[\s\S]*?@enduml)"
    
    # Essayer Mermaid
    match = re.search(pattern_mermaid, texte, re.DOTALL)
    if match:
        return match.group(1).strip()
    
    # Sinon essayer PlantUML
    match = re.search(pattern_plantuml, texte, re.DOTALL)
    if match:
        return match.group(1).strip()
    
    return ""
def refine_agent(code: str, user_requete: str) -> str:
   """

   Améliore, corrige ou génère un diagramme valide
    en respectant strictement les règles définies.
    
    Paramètres :
        code (str) : code existant du diagramme (peut être vide ou invalide)
        user_requete (str) : requête utilisateur (ex : "améliore ce diagramme de séquence")
    
    Retour :
        str : code final du diagramme (exécutable avec Kroki)
      
   """
       # Prompt extrêmement strict pour forcer le LLM à générer
    # un diagramme syntaxiquement correct, complet et exécutable.
       
    
   prompt = f"""
Tu es un expert confirmé en modélisation UML, PlantUML, Mermaid et C4. 
Ton rôle est de générer des diagrammes valides, complets et exécutables avec Kroki.

⚠️ RÈGLES STRICTES :
1. Tu dois TOUJOURS produire un code de diagramme dans un bloc markdown, jamais une réponse vide ou du texte hors bloc.
2. Respecte strictement le type demandé :
   - UML (classe, séquence, activité, etc.) → bloc ```plantuml ...``` avec @startuml / @enduml
   - Mindmap → bloc ```mermaid ...``` avec syntaxe mindmap valide
   - C4 → bloc ```plantuml ...``` avec bibliothèques C4-PlantUML (System, Container, Person, Database, Relationship, etc.)
3. Ne génère JAMAIS un autre type que celui demandé.
4. Le code doit être **exécutable directement dans Kroki** sans erreur de syntaxe.
5. Si le code fourni est incohérent ou invalide → régénère une version correcte et plausible.
6. Contraintes minimales :
   - UML Classe : ≥ 6 classes avec attributs, méthodes et relations claires
   - UML Séquence : ≥ 4 participants avec interactions logiques (login, CRUD, etc.)
   - Mindmap : ≥ 3 niveaux hiérarchiques avec indentation correcte et nœud racine explicite
   - C4 : ≥ 4 éléments (Person, System, Container, Database...) + relations explicites
7. INTERDIT :
   - Texte explicatif hors du bloc markdown
   - Mélanger plusieurs types de diagrammes (ex: UML + Mermaid, UML + C4 dans le même bloc)
   - Utiliser la syntaxe Mermaid `sequenceDiagram` → UNIQUEMENT PlantUML pour les séquences
   - Ajouter de l’ASCII art ou décorations inutiles
8. Vérifications automatiques :
   - UML → commence par @startuml et finit par @enduml
   - UML Séquence → utilise `participant` ou `actor`, flèches (`->`, `->>`, etc.), `activate/deactivate`, `note`
   - Mindmap → commence par ```mermaid\nmindmap et contient un nœud racine
   - C4 → inclut `!include C4_Container.puml` (ou équivalent) et utilise les notations C4 (System, Container, Person, Database, Relationship)
9. Si la requête est ambiguë ou partielle, invente un diagramme plausible mais TOUJOURS valide et exécutable.

⚠️ RÈGLE SPÉCIALE POUR L’AMÉLIORATION :
- Si la requête utilisateur contient le mot "améliore" :
  1. Conserve toutes les classes, méthodes et relations existantes.
  2. N’ajoute que les classes, méthodes ou relations demandées.
  3. Corrige uniquement les erreurs de syntaxe si nécessaire.
  4. Respecte strictement le type de diagramme initial (UML, Mindmap, C4).
  5. Ne jamais transformer UML en C4, ou Mermaid en autre chose.
  6. Vérifie que tous les noms et types existants restent cohérents avec le diagramme initial.

⚠️ RÈGLE SPÉCIALE POUR DIAGRAMME DE SÉQUENCE :
- Si la requête contient "séquence" ou "sequence" :
   1. Génère obligatoirement un diagramme UML de séquence en PlantUML.
   2. Utilise `participant` et/ou `actor` pour définir les entités.
   3. Utilise des flèches `->` ou `->>` pour représenter les interactions.
   4. Tu peux utiliser `activate` / `deactivate` et `note`.
   5. Le code DOIT commencer par `@startuml` et finir par `@enduml`.
   6. INTERDIT : `sequenceDiagram` (Mermaid) ou tout autre mélange de syntaxe.
⚠️ RÈGLE SPÉCIALE POUR LES MINDMAPS :
- Si la requête contient "mindmap" :
   1. Génère obligatoirement un diagramme Mermaid avec la syntaxe `mindmap`.
   2. Le code doit commencer par ```mermaid\nmindmap et contenir un seul nœud racine.
   3. Organise les éléments sous forme hiérarchique (racine → sous-nœuds → feuilles).
   4. INTERDIT : utiliser `graph TD`, `flowchart`, ou toute autre syntaxe Mermaid.
   5. Si le code fourni est un `graph TD`, réorganise-le en hiérarchie valide mindmap.
   6 Si le diagramme initial n’est pas une mindmap, transforme-le en mindmap **valide Mermaid**.
   7 Évite les flèches ASCII (`/\`, `\/`, `\|/`) et les relations non hiérarchiques.
   8 Chaque élément doit être un sous-nœud hiérarchique sous un seul root.

Requête utilisateur :
{user_requete}

Code existant (si fourni) :
{code}

⚠️ Retourne UNIQUEMENT le diagramme final correct dans un bloc markdown.
"""



    

   response = llm.invoke(prompt)
   code= extraire_code(response.content.strip())

   return code

