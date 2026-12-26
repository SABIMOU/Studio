# Studio : partager une scène 3D par QR code

L'éditeur de Three.js, complété par un bouton de partage : la scène est envoyée à un petit serveur, qui affiche un QR code. On le scanne et la scène s'ouvre sur le téléphone, où on peut la tourner et zoomer.

![À gauche l'éditeur et son QR code, à droite la page ouverte par le lien](editor/backend/capture.jpg)

## Ce qui est à moi, ce qui ne l'est pas

Ce dépôt est une copie de [three.js](https://github.com/mrdoob/three.js) (r177dev, licence MIT, voir [LICENSE](LICENSE)). La bibliothèque, les exemples et l'éditeur sont l'œuvre de ses auteurs. Mon ajout tient dans ces fichiers :

| Fichier | Rôle |
|---|---|
| `editor/backend/main.py` | Serveur FastAPI : reçoit les scènes, produit les QR codes, sert l'éditeur |
| `editor/backend/static/viewer.html` | Page ouverte sur le téléphone |
| `editor/backend/test_main.py` | Tests du serveur |
| `editor/js/Share.js` | Export de la scène et affichage du QR code |
| `editor/js/Menubar.File.js` | Entrée « Partager (QR code) » du menu *File* |

## Lancer

Il faut Python 3.10 ou plus.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r editor/backend/requirements.txt
python editor/backend/main.py
```

Ouvrir http://localhost:8000, ajouter un objet avec le menu *Add*, puis choisir *File > Partager (QR code)*. Le téléphone doit être sur le même réseau Wi-Fi.

| Variable | Effet |
|---|---|
| `PUBLIC_URL` | Adresse mise dans le QR code, si le serveur est derrière un nom de domaine |
| `SHARE_DIR` | Dossier des scènes partagées, `partages/` par défaut |
| `PORT` | 8000 par défaut |

## Tests

```bash
pip install -r editor/backend/requirements-dev.txt
cd editor/backend && python -m pytest
```

## Limites

- Le serveur n'a pas de comptes : toute personne qui a le lien voit la scène, et toute personne du réseau peut en envoyer. Il accepte seulement des fichiers GLB, de 50 Mo au plus. Il n'est pas prévu pour être ouvert à tout Internet.
- Les scènes partagées ne sont pas supprimées automatiquement.
- L'éditeur charge un module depuis cdn.jsdelivr.net et a donc besoin d'Internet.
- Essayé dans Chrome, à la taille d'un écran de téléphone, pas encore sur un vrai téléphone.
