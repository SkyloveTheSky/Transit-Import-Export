"""Suivi et recherche des dossiers, avec régénération des PDF du cahier des charges."""

import csv
import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QFrame, QCheckBox,
)
from PyQt5.QtCore import Qt

from database.database import (
    search_dossiers, fetch_dossier, fetch_dossier_marchandises,
    update_dossier_status, log_activity, fetch_activity, fetch_entreprise,
)
from utils.dossier_pdf_generator import DossierPDFGenerator

STATUTS = [
    ("", "Tous les statuts"),
    ("en_cours", "En cours"),
    ("en_attente", "En attente"),
    ("termine", "Terminé"),
]
STATUT_LABEL = {"en_cours": "En cours", "en_attente": "En attente", "termine": "Terminé"}


class SuiviView(QWidget):
    def __init__(self, user_data=None, focus_search=False, parent=None):
        super().__init__(parent)
        self.user_data = user_data or {}
        self.read_only = self.user_data.get("role") == "consultation"
        self.rows = []
        self._build(focus_search)
        self.refresh()

    def _build(self, focus_search: bool):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(12)

        title = QLabel("Recherche" if focus_search else "Suivi des dossiers")
        title.setObjectName("Section")
        hint = QLabel(
            "Recherche par numéro, date, client ou fournisseur."
            if focus_search
            else "Statut, historique et documents PDF des dossiers archivés."
        )
        hint.setObjectName("Muted")
        root.addWidget(title)
        root.addWidget(hint)

        filters = QHBoxLayout()
        self.numero = QLineEdit()
        self.numero.setPlaceholderText("N° de dossier")
        self.partenaire = QLineEdit()
        self.partenaire.setPlaceholderText("Client ou fournisseur")
        self.date = QLineEdit()
        self.date.setPlaceholderText("Date (aaaa-mm-jj)")
        self.type_combo = QComboBox()
        self.type_combo.addItem("Import et export", "")
        self.type_combo.addItem("Import", "Import")
        self.type_combo.addItem("Export", "Export")
        self.statut = QComboBox()
        for value, label in STATUTS:
            self.statut.addItem(label, value)
        filters.addWidget(self.numero, 2)
        filters.addWidget(self.partenaire, 2)
        filters.addWidget(self.date, 1)
        filters.addWidget(self.type_combo, 1)
        filters.addWidget(self.statut, 1)
        root.addLayout(filters)

        actions = QHBoxLayout()
        search = QPushButton("Rechercher")
        search.setObjectName("Primary")
        search.clicked.connect(self.refresh)
        export = QPushButton("Exporter Excel")
        export.clicked.connect(self.export_csv)
        actions.addWidget(search)
        actions.addWidget(export)
        actions.addStretch()
        root.addLayout(actions)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["N° dossier", "Type", "Client / fournisseur", "Date", "Statut"]
        )
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        root.addWidget(self.table)

        buttons = QHBoxLayout()
        voir = QPushButton("Voir")
        voir.clicked.connect(self.show_detail)
        pdf = QPushButton("Télécharger PDF")
        pdf.setObjectName("Primary")
        pdf.clicked.connect(self.download_pdf)
        buttons.addWidget(voir)
        if not self.read_only:
            self.new_status = QComboBox()
            for value, label in STATUTS[1:]:
                self.new_status.addItem(label, value)
            apply_status = QPushButton("Mettre à jour le statut")
            apply_status.clicked.connect(self.change_status)
            buttons.addWidget(self.new_status)
            buttons.addWidget(apply_status)
        buttons.addWidget(pdf)
        buttons.addStretch()
        root.addLayout(buttons)

        self.detail = QLabel("")
        self.detail.setWordWrap(True)
        self.detail.setObjectName("Muted")
        root.addWidget(self.detail)

        self.pdf_panel = QFrame()
        self.pdf_panel.setObjectName("Card")
        pdf_layout = QVBoxLayout(self.pdf_panel)
        pdf_layout.addWidget(QLabel("Documents à générer"))
        self.pdf_boxes = []
        for key, label in (
            ("couverture", "Couverture de dossier"),
            ("ordre", "Ordre de transit"),
            ("attestation", "Attestation de non-paiement"),
            ("annexe_i", "Annexe I (facture)"),
            ("annexe_6", "Annexe 6 (apurement)"),
        ):
            box = QCheckBox(label)
            box.setChecked(True)
            box.setProperty("doc_key", key)
            self.pdf_boxes.append(box)
            pdf_layout.addWidget(box)
        pdf_actions = QHBoxLayout()
        generate = QPushButton("Générer")
        generate.setObjectName("Primary")
        generate.clicked.connect(self._generate_pdf)
        close_pdf = QPushButton("Fermer")
        close_pdf.clicked.connect(lambda: self.pdf_panel.setVisible(False))
        pdf_actions.addWidget(generate)
        pdf_actions.addWidget(close_pdf)
        pdf_actions.addStretch()
        pdf_layout.addLayout(pdf_actions)
        self.pdf_panel.setVisible(False)
        root.addWidget(self.pdf_panel)

        self.status = QLabel("")
        self.status.setWordWrap(True)
        root.addWidget(self.status)
        if focus_search:
            self.numero.setFocus()

    def refresh(self):
        self.rows = search_dossiers(
            numero=self.numero.text().strip(),
            type_dossier=self.type_combo.currentData() or "",
            partenaire=self.partenaire.text().strip(),
            date_texte=self.date.text().strip(),
            statut=self.statut.currentData() or "",
            parent=self,
        )
        self.table.setRowCount(len(self.rows))
        for i, row in enumerate(self.rows):
            values = [
                row["dossier_no"],
                row["type_dossier"] or "",
                row["partner_nom"] or "",
                (row["dossier_ouvert_le"] or row["created_at"] or "")[:10],
                STATUT_LABEL.get(row["status"], row["status"] or ""),
            ]
            for col, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setData(Qt.UserRole, row["dossier_no"])
                self.table.setItem(i, col, item)

    def _selected_no(self):
        row = self.table.currentRow()
        if row < 0:
            self.status.setText("Sélectionnez un dossier.")
            return None
        item = self.table.item(row, 0)
        return item.data(Qt.UserRole) if item else None

    def show_detail(self):
        dossier_no = self._selected_no()
        if not dossier_no:
            return
        dossier = fetch_dossier(dossier_no, parent=self)
        if not dossier:
            return
        logs = fetch_activity(dossier_no, limit=8, parent=self)
        history = "\n".join(
            f"• {log['created_at'][:16]}  {log['username']}  {log['action']}"
            for log in logs
        ) or "Aucune action enregistrée."
        text = (
            f"Dossier {dossier['dossier_no']}\n"
            f"Type : {dossier['type_dossier']}\n"
            f"Partenaire : {dossier['partner_nom'] or '—'}\n"
            f"Pays : {dossier['pays_provenance'] or dossier['pays_destination'] or '—'}\n"
            f"Transport : {dossier['transport_type'] or '—'}\n"
            f"BL / AWB : {dossier['bl_ref'] or '—'}\n"
            f"Facture : {dossier['facture_no'] or '—'}\n"
            f"Statut : {STATUT_LABEL.get(dossier['status'], dossier['status'] or 'En cours')}\n\n"
            f"Historique\n{history}"
        )
        self.detail.setText(text)

    def change_status(self):
        dossier_no = self._selected_no()
        if not dossier_no:
            return
        status = self.new_status.currentData()
        if update_dossier_status(dossier_no, status, parent=self):
            log_activity(
                self.user_data.get("username", ""),
                "Changement de statut",
                f"{dossier_no} → {STATUT_LABEL.get(status, status)}",
                parent=self,
            )
            self.refresh()

    def download_pdf(self):
        dossier_no = self._selected_no()
        if not dossier_no:
            return
        self._pdf_dossier = dossier_no
        dossier = fetch_dossier(dossier_no, parent=self)
        kind = ((dossier["type_dossier"] if dossier else "") or "").lower()
        for box in self.pdf_boxes:
            is_attestation = box.property("doc_key") == "attestation"
            box.setVisible(not (is_attestation and "export" in kind))
        self.pdf_panel.setVisible(True)
        self.status.setText(f"Documents du dossier {dossier_no}")

    def _generate_pdf(self):
        dossier_no = getattr(self, "_pdf_dossier", None) or self._selected_no()
        if not dossier_no:
            return
        data = _dossier_payload(dossier_no, self)
        if not data:
            self.status.setText("Dossier introuvable.")
            return
        folder = os.path.abspath(os.path.join(
            os.path.dirname(__file__), "..", "..", "data", "pdf", dossier_no
        ))
        os.makedirs(folder, exist_ok=True)
        generator = DossierPDFGenerator(dossier_no, data.get("type_dossier") or "")
        chosen = [box.property("doc_key") for box in self.pdf_boxes if box.isChecked() and box.isVisible()]
        made = []
        if "couverture" in chosen:
            made.append(generator.generate_couverture(folder, data))
        if "ordre" in chosen:
            made.append(generator.generate_ordre_transit(folder, data.get("partner_nom") or "Transitaire", data))
        if "attestation" in chosen:
            made.append(generator.generate_attestation_non_paiement(folder, data))
        if "annexe_i" in chosen:
            made.append(generator.generate_annexe_i(folder, data))
        if "annexe_6" in chosen:
            made.append(generator.generate_annex6(folder, data))
        made = [path for path in made if path]
        log_activity(
            self.user_data.get("username", ""),
            "Génération PDF",
            f"{dossier_no} ({len(made)} fichier(s))",
            parent=self,
        )
        if not made:
            self.status.setText("Aucun document n'a été généré.")
            return
        self.pdf_panel.setVisible(False)
        self.status.setText(f"{len(made)} document(s) enregistré(s) dans {folder}")

    def export_csv(self):
        if not self.rows:
            self.refresh()
        folder = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data", "exports"))
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "dossiers.csv")
        with open(path, "w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.writer(handle, delimiter=";")
            writer.writerow(["N° dossier", "Type", "Partenaire", "Date", "Statut", "Facture", "BL/AWB"])
            for row in self.rows:
                writer.writerow([
                    row["dossier_no"], row["type_dossier"], row["partner_nom"],
                    (row["dossier_ouvert_le"] or "")[:10],
                    STATUT_LABEL.get(row["status"], row["status"]),
                    row["facture_no"], row["bl_ref"],
                ])
        self.status.setText(f"Export enregistré : {path}")


def _dossier_payload(dossier_no: str, parent) -> dict:
    row = fetch_dossier(dossier_no, parent=parent)
    if not row:
        return {}
    data = dict(row)
    goods = fetch_dossier_marchandises(row["id"], parent=parent)
    data["marchandises"] = [
        {
            "numero": item["numero"],
            "designation": item["designation"],
            "nomenclature": item["nomenclature"],
            "quantite": item["quantite"],
            "unite": item["unite"],
            "prix_unitaire": item["prix_unitaire"],
            "prix_total_usd": item["prix_total_usd"],
            "prix_total_eur": item["prix_total_eur"],
        }
        for item in goods
    ]
    company = fetch_entreprise(parent=parent)
    if company:
        data["entreprise_nom"] = company["nom"]
    return data
