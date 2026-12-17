"""Enregistre un formulaire de dossier dans la table commune `dossier`."""

from database.database import save_dossier


def _selected_name(widget):
    if widget is None or not hasattr(widget, "currentItem"):
        return ""
    item = widget.currentItem()
    return item.text().strip() if item else ""


def save_collected_dossier(form):
    """Retourne (ok, message). Le numéro de dossier est obligatoire."""
    raw = form._collect_form_data()
    prefix = form.prefix
    payload = {
        key[len(prefix):]: value
        for key, value in raw.items()
        if key.startswith(prefix)
    }
    dossier_no = (payload.get("dossier_no") or "").strip()
    if not dossier_no:
        return False, "Indiquez un numéro de dossier avant d'enregistrer."

    partner = (payload.get("partner_nom") or "").strip()
    if not partner:
        partner = _selected_name(getattr(form, "supplier_list", None)) or _selected_name(
            getattr(form, "client_list", None)
        )
    table = getattr(form, "table_name", "") or ""
    is_export = table.startswith("export")
    is_air = "aerien" in table
    payload.update({
        "dossier_no": dossier_no,
        "partner_nom": partner,
        "partner_type": "client" if is_export else "fournisseur",
        "type_dossier": payload.get("type_dossier") or ("Export" if is_export else "Import"),
        "operation_type": table,
        "transport_type": "Aérien" if is_air else "Maritime",
        "transport_nom": payload.get("navire") or payload.get("avion") or "",
        "status": "en_cours",
    })
    dossier_id = save_dossier(payload, parent=form)
    if not dossier_id:
        return False, "L'enregistrement du dossier a échoué."
    return True, f"Dossier {dossier_no} enregistré."
