# three.js

**JavaScript 3D library**

L’objectif du projet est de créer une bibliothèque 3D légère, facile à utiliser, multiplateforme et compatible avec tous les navigateurs. Trois.js supporte principalement les renderers WebGL et WebGPU, avec aussi des addons pour SVG et CSS3D.

- [Exemples](https://threejs.org/examples/)
- [Documentation](https://threejs.org/docs/)
- [Manuel](https://threejs.org/manual/)
- [Wiki](https://github.com/mrdoob/three.js/wiki)
- [Guide de migration](https://github.com/mrdoob/three.js/wiki/Migration-Guide)
- [Questions StackOverflow](https://stackoverflow.com/questions/tagged/three.js)
- [Forum](https://discourse.threejs.org/)
- [Discord](https://discord.gg/56GBJwAnUS)

---

## Exemple d’utilisation

Ce code crée une scène avec une caméra et un cube, affiche le cube et l’anime.

```javascript
import * as THREE from 'three';

const width = window.innerWidth, height = window.innerHeight;

// Initialisation
const camera = new THREE.PerspectiveCamera(70, width / height, 0.01, 10);
camera.position.z = 1;

const scene = new THREE.Scene();

const geometry = new THREE.BoxGeometry(0.2, 0.2, 0.2);
const material = new THREE.MeshNormalMaterial();

const mesh = new THREE.Mesh(geometry, material);
scene.add(mesh);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(width, height);
renderer.setAnimationLoop(animate);
document.body.appendChild(renderer.domElement);

// Animation
function animate(time) {
    mesh.rotation.x = time / 2000;
    mesh.rotation.y = time / 1000;
    renderer.render(scene, camera);
}
Voir l’exemple en ligne

Cloner le dépôt three.js
Le dépôt complet pèse environ 2 Go. Pour limiter la taille, utilise la commande suivante pour cloner sans tout l’historique :

bash
Copier
Modifier
git clone --depth=1 https://github.com/mrdoob/three.js.git
Changelog
Consulte les releases officielles pour suivre les nouveautés.

Lancer le backend FastAPI localement
1. Installer les dépendances
Si ce n’est pas fait, crée un environnement virtuel Python et installe FastAPI, Uvicorn et qrcode :

bash
Copier
Modifier
python -m venv venv
# Sur Linux/Mac
source venv/bin/activate
# Sur Windows
venv\Scripts\activate

pip install fastapi uvicorn qrcode[pil]
2. Lancer le serveur
Dans le terminal, lance la commande suivante pour démarrer le serveur avec rechargement automatique :

bash
Copier
Modifier
uvicorn main:app --reload
main : nom du fichier Python (sans .py)

app : nom de l’instance FastAPI dans le fichier

--reload : rechargement automatique à chaque modification du code (utile en développement)

3. Accéder à l’API
Ouvre ton navigateur à l’adresse suivante pour accéder à la documentation interactive Swagger UI :

arduino
Copier
Modifier
http://127.0.0.1:8000/docs
Astuce : tu peux modifier l’adresse si tu changes le host ou le port dans la commande uvicorn.
