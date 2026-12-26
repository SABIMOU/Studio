"""Serveur de l'éditeur : partage une scène 3D par QR code.

Lancer depuis n'importe quel dossier :  python editor/backend/main.py
"""
import io
import ipaddress
import os
import socket
import uuid
from pathlib import Path

import qrcode
from fastapi import FastAPI, HTTPException, Request, Response, UploadFile
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[1]
PARTAGES = Path(os.environ.get("SHARE_DIR", RACINE / "partages"))
TAILLE_MAX = 50 * 1024 * 1024
MORCEAU = 1024 * 1024

app = FastAPI(title="Partage de scènes 3D")


def adresse_locale() -> str:
    """Adresse de cette machine sur le réseau local. Aucun paquet n'est envoyé."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


def est_locale(hote: str | None) -> bool:
    try:
        return ipaddress.ip_address(hote or "").is_loopback
    except ValueError:
        return hote == "localhost"


def adresse_publique(request: Request) -> str:
    """Adresse à mettre dans le QR code. « localhost » ne mènerait nulle part sur un téléphone."""
    if fixe := os.environ.get("PUBLIC_URL"):
        return fixe.rstrip("/")
    url = request.base_url
    if est_locale(url.hostname):
        url = url.replace(hostname=adresse_locale())
    return str(url).rstrip("/")


def chemin(modele: uuid.UUID) -> Path:
    fichier = PARTAGES / f"{modele}.glb"
    if not fichier.is_file():
        raise HTTPException(404, "Modèle introuvable")
    return fichier


@app.post("/api/models", status_code=201)
def envoyer(file: UploadFile, request: Request):
    if file.file.read(4) != b"glTF":
        raise HTTPException(415, "Seuls les fichiers GLB sont acceptés")
    file.file.seek(0)

    PARTAGES.mkdir(parents=True, exist_ok=True)
    modele = uuid.uuid4()
    provisoire = PARTAGES / f"{modele}.part"
    try:
        taille = 0
        with provisoire.open("wb") as sortie:
            while morceau := file.file.read(MORCEAU):
                taille += len(morceau)
                if taille > TAILLE_MAX:
                    raise HTTPException(413, f"Le modèle dépasse {TAILLE_MAX // MORCEAU} Mo")
                sortie.write(morceau)
        provisoire.rename(PARTAGES / f"{modele}.glb")
    finally:
        provisoire.unlink(missing_ok=True)

    return {
        "id": str(modele),
        "viewer_url": f"{adresse_publique(request)}/voir/{modele}",
        "qr_code_url": f"/api/models/{modele}/qr.png",
    }


@app.get("/api/models/{modele}")
def telecharger(modele: uuid.UUID):
    return FileResponse(chemin(modele), media_type="model/gltf-binary")


@app.get("/api/models/{modele}/qr.png")
def qr(modele: uuid.UUID, request: Request):
    chemin(modele)
    image = io.BytesIO()
    qrcode.make(f"{adresse_publique(request)}/voir/{modele}").save(image)
    return Response(image.getvalue(), media_type="image/png")


@app.get("/voir/{modele}")
def voir(modele: uuid.UUID):
    chemin(modele)
    return FileResponse(ICI / "static" / "viewer.html")


@app.get("/")
def accueil():
    return RedirectResponse("/editor/index.html")


# Le même serveur fournit l'éditeur et la page ouverte par le téléphone.
for dossier in ("editor", "build", "examples", "files"):
    app.mount(f"/{dossier}", StaticFiles(directory=RACINE / dossier), name=dossier)


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", 8000))
    print(f"Éditeur : http://localhost:{port}   Téléphone : http://{adresse_locale()}:{port}")
    uvicorn.run(app, host="0.0.0.0", port=port, log_level="warning")
