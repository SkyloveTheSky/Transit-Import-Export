import uuid
from src.database import (
    fetch_clients, save_client, delete_client,
    fetch_fournisseurs, save_fournisseur,
    fetch_transitaires, save_transitaire,
    fetch_entreprise, save_entreprise,
)


def unique(name: str) -> str:
    return f"TEST_{name}_{uuid.uuid4().hex[:8]}"


def test_client_crud():
    name = unique("CLIENT")
    save_client(name, "Addr")
    rows = fetch_clients()
    assert any(r["nom"] == name for r in rows)
    delete_client(name)
    rows2 = fetch_clients()
    assert not any(r["nom"] == name for r in rows2)


def test_fournisseur_crud():
    name = unique("FRNS")
    save_fournisseur(name, "AddrF")
    rows = fetch_fournisseurs()
    assert any(r["nom"] == name for r in rows)


def test_transitaire_crud():
    name = unique("TRANS")
    save_transitaire(name, "AdrT", nif="NIF1", stat="STAT1")
    rows = fetch_transitaires()
    assert any(r["nom"] == name for r in rows)


def test_entreprise_save_and_fetch():
    data = {
        "nom": unique("ENT"),
        "adresse": "AdrEnt",
        "telephone": "111",
        "commune": "C",
        "region": "R",
        "responsable": "Res",
        "nif_stat": "NS"
    }
    save_entreprise(data)
    row = fetch_entreprise()
    assert row is not None
    assert row["nom"] == data["nom"]
