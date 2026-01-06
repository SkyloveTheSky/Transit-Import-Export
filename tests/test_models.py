import pytest
from src.Models import Client, Fournisseur, Transitaire, Entreprise


def test_models_dataclasses_instantiation():
    c = Client(nom="C1", adresse="Adr1")
    assert c.nom == "C1"
    assert c.adresse == "Adr1"

    f = Fournisseur(nom="F1", adresse="AdrF")
    assert f.nom == "F1"
    assert f.adresse == "AdrF"

    t = Transitaire(nom="T1", adresse="AdrT", nif="123", stat="456")
    assert t.nom == "T1"
    assert t.nif == "123"

    e = Entreprise(nom="E1", adresse="AdrE", telephone="000")
    assert e.nom == "E1"
    assert e.telephone == "000"
