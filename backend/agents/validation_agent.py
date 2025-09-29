import requests
import re
import os

# ============================================================
# 📘 Script : Détection et génération de diagrammes (Mermaid / PlantUML)
#
# Objectif :
# - Détecter automatiquement le type de code de diagramme fourni (Mermaid ou PlantUML).
# - Générer une image via l’API Kroki (https://kroki.io).
# - Sauvegarder l’image dans le dossier `agents/` en tant que diagram.png.
#
# Fichiers utilisés :
# - memory.json  → fichier de données du projet
# - diagram.png  → image générée du diagramme
#
# Auteur : Toi 😉
# ============================================================

# ----------------------------
# 📂 Gestion des chemins
# ----------------------------

# Récupérer le chemin absolu du répertoire contenant ce fichier Python

# Récupérer le chemin absolu du répertoire contenant ce fichier Python
current_file_dir = os.path.dirname(os.path.abspath(__file__))
AGENTS_DIR = current_file_dir

# Chemin complet vers memory.json
MEMORY_PATH = os.path.join(AGENTS_DIR, "memory.json")


# Répertoire de travail (où se trouvent memory.json et diagram.png)
DIAGRAM_PATH = os.path.join(AGENTS_DIR, "diagram.png")

# ----------------------------
# 🔍 Détection du type de code
# ----------------------------
def know_type_of_code(texte: str) -> str:
    '''
    Détecte le type de code fourni.
    
    Paramètres :
        texte (str) : le contenu du diagramme (PlantUML ou Mermaid)
    
    Retour :
        str : "mermaid", "plantuml" ou "unknown"
    
    Logique :
    - Vérifie si c’est un bloc Mermaid en markdown (```mermaid ... ```).
    - Vérifie si c’est du Mermaid brut (mots-clés : graph, flowchart, mindmap, gantt, pie).
    - Vérifie si c’est un diagramme PlantUML (@startuml ... @enduml).
    '''

     # ✅ Détection Mermaid en bloc markdown
    # Regex Mermaid bloc markdown
    pattern_mermaid_block = r"```mermaid\s+([\s\S]*?)```"
    if re.search(pattern_mermaid_block, texte, re.DOTALL | re.IGNORECASE):

        return "mermaid"

    # Détection Mermaid brut (mots-clés Mermaid)
    pattern_mermaid_keywords = r"\b(graph|flowchart|mindmap|gantt|pie)\b"
    if re.search(pattern_mermaid_keywords, texte, re.IGNORECASE):
        return "mermaid"

    # Regex PlantUML
    pattern_plantuml = r"@startuml[\s\S]*?@enduml"
    if re.search(pattern_plantuml, texte, re.DOTALL | re.IGNORECASE):
        return "plantuml"
      # ❌ Rien trouvé → inconnu
    return "unknown"



def validate_and_generate_diagram(diagram_code: str, output_file: str = None, format: str = "png") -> bool:
    """
    Valide et génère un diagramme en utilisant l'API Kroki.
    
    Paramètres :
        diagram_code (str) : le code du diagramme (Mermaid ou PlantUML)
        output_file (str)  : chemin du fichier de sortie (par défaut `diagram.png` dans agents/)
        format (str)       : format du rendu ("png", "svg", "pdf", ...)
    
    Retour :
        bool : True si le rendu a réussi et a été sauvegardé, False sinon.
    
    Étapes :
    1. Détecte le type de diagramme (mermaid / plantuml).
    2. Construit l’URL Kroki correspondante.
    3. Envoie une requête POST avec le code du diagramme.
    4. Si succès → écrit le fichier en local.
    5. Sinon → affiche l’erreur.
    """
    if output_file is None:
        output_file = DIAGRAM_PATH  # Utiliser le chemin précis
    
    diagram_type = know_type_of_code(diagram_code)
    print(diagram_type)
   
   
    url = f"https://kroki.io/{diagram_type}/{format}"
    headers = {"Content-Type": "text/plain"}

    try:
        response = requests.post(url, data=diagram_code.encode("utf-8"), headers=headers)
        if response.status_code == 200:
            with open(output_file, "wb") as f:
                f.write(response.content)
            print(f"✅ Diagramme sauvegardé: {output_file}")
            return True
        else:
             # ❌ Erreur côté serveur ou code invalide
            print("❌ Erreur Kroki :", response.status_code, response.text)
            return False
    except Exception as e:
         # ❌ Problème de connexion ou autre
        print("❌ Exception :", e)
        return False
    
