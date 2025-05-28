# Importation des modules nécessaires de FastAPI et des bibliothèques standard
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os
import uuid
import qrcode

# Création de l'application FastAPI
app = FastAPI()

# Ajout d'un middleware CORS pour permettre les requêtes venant de n'importe quelle origine (utile pour le front-end distant)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Autorise toutes les origines
    allow_credentials=True,
    allow_methods=["*"],  # Autorise toutes les méthodes HTTP
    allow_headers=["*"],  # Autorise tous les headers
)

# Montre le dossier "static" à l'URL "/static" (contient par exemple viewer.html et autres ressources front)
app.mount("/static", StaticFiles(directory="static", html=True), name="static")

# Définition des répertoires pour les fichiers uploadés et les QR codes
UPLOAD_DIR = "uploads"
QR_DIR = "qr_codes"

# Création des dossiers si ils n'existent pas encore
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(QR_DIR, exist_ok=True)

# Route POST pour uploader un modèle (fichier 3D, PDF, etc.)
@app.post("/upload-model")
async def upload_model(file: UploadFile = File(...)):
    # Récupère l'extension du fichier (ex: .glb, .obj)
    ext = file.filename.split('.')[-1]

    # Génère un identifiant unique pour éviter les collisions de nom
    file_id = str(uuid.uuid4())

    # Crée un nom de fichier unique avec l'extension
    filename = f"{file_id}.{ext}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    # Écrit le fichier uploadé dans le dossier "uploads"
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # Crée l'URL pour visionner le fichier via viewer.html
    viewer_url = f"http://127.0.0.1:8000/static/viewer.html?modelId={filename}"

    # Génére un QR code pointant vers l'URL du viewer
    qr = qrcode.make(viewer_url)
    qr_path = os.path.join(QR_DIR, f"{file_id}.png")
    qr.save(qr_path)

    # Retourne les informations du modèle et du QR code
    return {
        "model_filename": filename,
        "viewer_url": viewer_url,
        "qr_code_url": f"/qr/{file_id}.png"  # URL pour récupérer le QR code
    }

# Route GET pour récupérer un QR code en fonction de son nom
@app.get("/qr/{qr_code_name}")
async def get_qr(qr_code_name: str):
    return FileResponse(os.path.join(QR_DIR, qr_code_name))

# Route GET pour télécharger un fichier uploadé
@app.get("/download/{filename}")
async def download_model(filename: str):
    return FileResponse(os.path.join(UPLOAD_DIR, filename))

# Route GET pour servir manuellement le fichier viewer.html (utile si on veut y accéder directement)
@app.get("/viewer.html")
async def serve_viewer():
    return FileResponse(os.path.join("static", "viewer.html")) 
