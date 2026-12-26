import pytest
from fastapi.testclient import TestClient

import main

GLB = b"glTF" + bytes(40)


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "PARTAGES", tmp_path)
    monkeypatch.setattr(main, "adresse_locale", lambda: "192.168.1.20")
    monkeypatch.delenv("PUBLIC_URL", raising=False)
    return TestClient(main.app, base_url="http://localhost:8000")


def envoyer(client, contenu=GLB):
    return client.post("/api/models", files={"file": ("scene.glb", contenu)})


def test_un_modele_envoye_se_retrouve_avec_sa_page_et_son_qr_code(client):
    reponse = envoyer(client)
    assert reponse.status_code == 201
    partage = reponse.json()
    assert client.get(f"/api/models/{partage['id']}").content == GLB
    assert client.get(f"/voir/{partage['id']}").status_code == 200
    assert client.get(partage["qr_code_url"]).content.startswith(b"\x89PNG")


def test_le_lien_du_qr_code_marche_depuis_un_telephone(client, monkeypatch):
    assert envoyer(client).json()["viewer_url"].startswith("http://192.168.1.20:8000/voir/")
    monkeypatch.setenv("PUBLIC_URL", "https://exemple.fr/")
    assert envoyer(client).json()["viewer_url"].startswith("https://exemple.fr/voir/")


def test_un_autre_type_de_fichier_est_refuse(client, tmp_path):
    assert envoyer(client, b"<script>").status_code == 415
    assert list(tmp_path.iterdir()) == []


def test_un_fichier_trop_gros_est_refuse_sans_laisser_de_trace(client, tmp_path, monkeypatch):
    monkeypatch.setattr(main, "TAILLE_MAX", 10)
    assert envoyer(client).status_code == 413
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("nom", ["..%2F..%2Fmain.py", "abc", "00000000-0000-0000-0000-000000000000"])
def test_seuls_les_modeles_partages_sont_lisibles(client, nom):
    assert client.get(f"/api/models/{nom}").status_code in (404, 422)


def test_l_editeur_et_three_js_sont_servis(client):
    assert client.get("/").url.path == "/editor/index.html"
    assert client.get("/build/three.module.js").status_code == 200
