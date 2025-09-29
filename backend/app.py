# ============================================================
# 📘 Script : backend Flask pour génération de diagrammes
#
# Objectif :
# - Recevoir les requêtes utilisateur via API REST.
# - Passer la requête à l'orchestrateur LangGraph pour générer le diagramme.
# - Servir l'image générée et le code raffiné via endpoints HTTP.
#
# Dépendances :
# - Flask
# - Flask-CORS
# - Agents LangGraph
# ============================================================
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
from agents.Orchestrator import app as langgraph_app
from agents.Orchestrator import DiagramState
# ============================================================
# 1. Initialisation Flask
# ============================================================
app = Flask(__name__)
CORS(app)  # Autoriser les requêtes cross-origin (utile pour frontend JS)


# Chemin absolu vers le dossier agents
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
AGENTS_DIR = os.path.join(BACKEND_DIR, "agents")
IMAGE_DIR = AGENTS_DIR  # Les images sont sauvegardées dans le dossier agents

@app.route("/generate", methods=["POST"])
def generate_diagram():
    """
    Point d'entrée API pour générer un diagramme à partir d'une requête utilisateur.

    Entrée :
    --------
    JSON { "request": "<texte de l'utilisateur>" }

    Sortie :
    --------
    JSON contenant :
    - refined_code : code final du diagramme (PlantUML, Mermaid, C4...)
    - imag"""
    data = request.get_json()
    user_query = data.get("request") if data else None
    print("Requête reçue:", user_query)

    initial_state: DiagramState = {
        "user_query": user_query,
        "query_structure": {},
        "retrieved_docs": [],
        "best_doc": "",
        "generated_code": "",
        "refined_code": "",
        "is_valid": False,
        "is_found": False
    }

    final_state = langgraph_app.invoke(initial_state)
    
    # Le diagramme est généré dans le dossier agents
    image_filename = "diagram.png"
    image_path = os.path.join(AGENTS_DIR, image_filename)
    
    # Vérifier si l'image a été créée
    if os.path.exists(image_path):
        print(f"Image générée avec succès: {image_path}")
    else:
        print(f"ATTENTION: Image non trouvée à l'emplacement: {image_path}")
        # Lister les fichiers dans le dossier agents pour debug
        try:
            files_in_agents = os.listdir(AGENTS_DIR)
            print(f"Fichiers dans agents/: {files_in_agents}")
        except Exception as e:
            print(f"Erreur lors de la lecture du dossier agents: {e}")

    return jsonify({
        "refined_code": final_state["refined_code"],
        "image_url": f"http://127.0.0.1:5000/get-image/{image_filename}"
    })

# ============================================================
# 3. Endpoint pour servir les images
# ============================================================
@app.route("/get-image/<filename>")
def get_image(filename):
    return send_from_directory(IMAGE_DIR, filename)


if __name__ == "__main__":
    print(f"Dossier backend: {BACKEND_DIR}")
    print(f"Dossier agents: {AGENTS_DIR}")
    print(f"Dossier image: {IMAGE_DIR}")
    
    # Vérifier l'existence du dossier agents
    if os.path.exists(AGENTS_DIR):
        print("✓ Dossier agents trouvé")
        files = os.listdir(AGENTS_DIR)
        print(f"Fichiers dans agents: {files}")
    else:
        print("✗ Dossier agents non trouvé")
    
    app.run(debug=True)