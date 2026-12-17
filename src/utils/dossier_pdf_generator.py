"""
Dossier PDF Generator
Gère la génération de tous les documents PDF
"""

import os
from typing import Optional
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from datetime import datetime
from PyQt5.QtWidgets import QMessageBox


class DossierPDFGenerator:
    """Générateur de documents PDF pour les dossiers"""
    
    def __init__(self, dossier_no: str, dossier_type: str):
        self.dossier_no = dossier_no
        self.dossier_type = dossier_type
    
    def generate_main_document(self, output_folder: str, dossier_data: dict) -> Optional[str]:
        """
        Génère le document principal (I.M 8/5 ou Régime E.X)
        
        Args:
            output_folder: Dossier de destination
            dossier_data: Dictionnaire avec les données du dossier
            
        Returns:
            str: Chemin du fichier généré, None si erreur
        """
        try:
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)
            
            filename = f"{self.dossier_no}_MainDocument.pdf"
            filepath = os.path.join(output_folder, filename)
            
            c = canvas.Canvas(filepath, pagesize=A4)
            width, height = A4
            
            # En-tête
            c.setFont("Helvetica-Bold", 16)
            is_import = "Import" in self.dossier_type
            title = "I.M 8/5 - MARITIME IMPORT" if is_import else "RÉGIME E.X 8/5 - MARITIME EXPORT"
            c.drawString(cm, height - cm, title)
            
            # Infos générales
            c.setFont("Helvetica", 10)
            y = height - 2*cm
            
            def draw_line(text, bold=False, offset=1.2):
                nonlocal y
                if bold:
                    c.setFont("Helvetica-Bold", 10)
                else:
                    c.setFont("Helvetica", 10)
                c.drawString(cm, y, text)
                y -= offset*cm
            
            draw_line(f"Dossier N°: {dossier_data.get('dossier_no', 'N/A')}", bold=True)
            draw_line(f"Type: {self.dossier_type}")
            draw_line(f"Date: {dossier_data.get('dossier_ouvert_le', datetime.now().strftime('%d/%m/%Y'))}")
            draw_line(f"Traité par: {dossier_data.get('traite_par', 'N/A')}")
            
            y -= 0.5*cm
            draw_line(f"Partenaire: {dossier_data.get('partner_nom', 'N/A')}", bold=True)
            draw_line(f"Adresse: {dossier_data.get('partner_adresse', 'N/A')}")
            
            y -= 0.5*cm
            draw_line(f"Facture: {dossier_data.get('facture_no', 'N/A')}")
            draw_line(f"Montant: {dossier_data.get('montant_facture', '0')} {dossier_data.get('devise_facture', 'USD')}")
            
            y -= 0.5*cm
            draw_line(f"Transport: {dossier_data.get('transport_type', 'N/A')}")
            draw_line(f"Navire/Avion: {dossier_data.get('transport_nom', 'N/A')}")
            draw_line(f"Voyage: {dossier_data.get('voyage', 'N/A')}")
            
            y -= 0.5*cm
            draw_line(f"Poids net: {dossier_data.get('poids_net', '0')} {dossier_data.get('unite_poids', 'kg')}")
            draw_line(f"Valeur: {dossier_data.get('valeur_marchandise', '0')} {dossier_data.get('devise_valeur', 'USD')}")
            
            # Services
            services = dossier_data.get('services', {})
            if services:
                y -= 0.5*cm
                draw_line("Services:", bold=True)
                from utils.translations import t
                service_labels = {
                    'service_customs': t("service_customs", "Dédouanement"),
                    'service_bad': t("service_bad", "Obtention du Bon A Délivrer (BAD)"),
                    'service_warehousing': t("service_warehousing", "Empotage"),
                    'service_exemption': t("service_exemption", "Demande de franchise"),
                    'service_declaration': t("service_declaration", "Déclaration"),
                    'service_other': t("service_other", "Autres"),
                }
                for service_id, checked in services.items():
                    if checked and service_id != 'service_other_text':
                        service_name = service_labels.get(service_id, service_id)
                        if service_id == 'service_other' and 'service_other_text' in services:
                            service_name += f" ({services.get('service_other_text', '')})"
                        draw_line(f"  ☑ {service_name}")
            
            # Documents joints
            documents = dossier_data.get('documents', {})
            if documents:
                y -= 0.5*cm
                draw_line("Documents joints:", bold=True)
                from utils.translations import t
                doc_labels = {
                    'doc_annex6': t("doc_annex6", "ANNEXE 6"),
                    'doc_annex2': t("doc_annex2", "ANNEXE II"),
                    'doc_certificate_origin': t("doc_certificate_origin", "CERTIFICAT D'ORIGINE"),
                    'doc_dau': t("doc_dau", "D.A.U"),
                    'doc_domiciliation': t("doc_domiciliation", "DOMICILIATION"),
                    'doc_invoice': t("doc_invoice", "FACTURE"),
                    'doc_product_sheet': t("doc_product_sheet", "FICHE DE PRODUIT"),
                    'doc_packing_list': t("doc_packing_list", "LISTE DE COLISAGE"),
                    'doc_template_vgm': t("doc_template_vgm", "TEMPLATE VGM"),
                }
                for doc_id, checked in documents.items():
                    if checked:
                        doc_name = doc_labels.get(doc_id, doc_id)
                        draw_line(f"  ☑ {doc_name}")
            
            # Signature
            c.setFont("Helvetica", 9)
            y = max(y, 3*cm)  # S'assurer qu'on ne dépasse pas le bas de page
            c.drawString(cm, y, "Signature:")
            c.drawString(cm, y - cm, "Date: " + datetime.now().strftime("%d/%m/%Y"))
            
            c.save()
            return filepath
            
        except Exception as e:
            print(f"Erreur génération document principal: {e}")
            return None
    
    def _draw_header(self, c, height, title: str, code: str):
        c.setFillColorRGB(0.12, 0.23, 0.30)
        c.rect(0, height - 1.6 * cm, A4[0], 1.6 * cm, fill=1, stroke=0)
        c.setFillColorRGB(1, 1, 1)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(cm, height - 1.05 * cm, title)
        c.setFont("Helvetica", 9)
        c.drawRightString(A4[0] - cm, height - 1.05 * cm, f"N° {self.dossier_no}-{code}")
        c.setFillColorRGB(0, 0, 0)

    def generate_couverture(self, output_folder: str, dossier_data: dict) -> Optional[str]:
        """Couverture de dossier, données reprises de la base."""
        try:
            os.makedirs(output_folder, exist_ok=True)
            filepath = os.path.join(output_folder, f"{self.dossier_no}_Couverture.pdf")
            c = canvas.Canvas(filepath, pagesize=A4)
            _, height = A4
            self._draw_header(c, height, "COUVERTURE DE DOSSIER", "COV")
            c.setFont("Helvetica", 11)
            y = height - 2.6 * cm
            lignes = [
                ("Société", dossier_data.get("entreprise_nom") or "Nova-tion"),
                ("Dossier", self.dossier_no),
                ("Type", self.dossier_type),
                ("Ouvert le", dossier_data.get("dossier_ouvert_le") or ""),
                ("Partenaire", dossier_data.get("partner_nom") or ""),
                ("Pays", dossier_data.get("pays_provenance") or dossier_data.get("pays_destination") or ""),
                ("Transport", dossier_data.get("transport_type") or ""),
                ("BL / AWB", dossier_data.get("bl_ref") or ""),
                ("Facture", f"{dossier_data.get('facture_no') or ''}  {dossier_data.get('montant_facture') or ''} {dossier_data.get('devise_facture') or ''}".strip()),
                ("Statut", dossier_data.get("status") or "en_cours"),
            ]
            for label, value in lignes:
                c.setFont("Helvetica", 10)
                c.drawString(cm, y, label)
                c.setFont("Helvetica-Bold", 10)
                c.drawString(5.2 * cm, y, str(value or "—"))
                y -= 0.7 * cm
            c.setFont("Helvetica", 9)
            c.drawString(cm, 2 * cm, f"Document généré le {datetime.now().strftime('%d/%m/%Y %H:%M')}")
            c.save()
            return filepath
        except Exception as e:
            print(f"Erreur génération couverture: {e}")
            return None

    def generate_annexe_i(self, output_folder: str, dossier_data: dict) -> Optional[str]:
        """Annexe I : récapitulatif de facture."""
        try:
            os.makedirs(output_folder, exist_ok=True)
            filepath = os.path.join(output_folder, f"{self.dossier_no}_AnnexeI.pdf")
            c = canvas.Canvas(filepath, pagesize=A4)
            width, height = A4
            self._draw_header(c, height, "ANNEXE I — RÉCAPITULATIF FACTURE", "A1")
            y = height - 2.4 * cm
            c.setFont("Helvetica", 10)
            c.drawString(cm, y, f"Facture {dossier_data.get('facture_no') or '—'}    Dossier {self.dossier_no}")
            y -= 0.9 * cm
            headers = [("Désignation", cm), ("Qté", 10 * cm), ("Unité", 12 * cm), ("P.U.", 14 * cm), ("Valeur", 16.5 * cm)]
            c.setFont("Helvetica-Bold", 9)
            for label, x in headers:
                c.drawString(x, y, label)
            y -= 0.35 * cm
            c.line(cm, y, width - cm, y)
            y -= 0.5 * cm
            c.setFont("Helvetica", 9)
            total = 0.0
            has_total = False
            for item in dossier_data.get("marchandises") or []:
                if y < 2.5 * cm:
                    c.showPage()
                    y = height - 2 * cm
                designation = str(item.get("designation") or "")[:42]
                qty = str(item.get("quantite") or "")
                unite = str(item.get("unite") or "")
                pu = str(item.get("prix_unitaire") or "")
                valeur = item.get("prix_total_usd") or item.get("prix_total_eur") or ""
                c.drawString(cm, y, designation)
                c.drawString(10 * cm, y, qty)
                c.drawString(12 * cm, y, unite)
                c.drawString(14 * cm, y, pu)
                c.drawString(16.5 * cm, y, str(valeur))
                try:
                    total += float(str(valeur).replace(" ", "").replace(",", "."))
                    has_total = True
                except ValueError:
                    pass
                y -= 0.5 * cm
            y -= 0.3 * cm
            c.line(cm, y, width - cm, y)
            y -= 0.6 * cm
            c.setFont("Helvetica-Bold", 10)
            if has_total:
                c.drawRightString(width - cm, y, f"TOTAL  {total:,.2f}".replace(",", " "))
            c.save()
            return filepath
        except Exception as e:
            print(f"Erreur génération Annexe I: {e}")
            return None

    def generate_attestation_non_paiement(self, output_folder: str, 
                                         dossier_data: dict) -> Optional[str]:
        """
        Génère l'attestation de non-paiement
        """
        try:
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)
            
            filename = f"{self.dossier_no}_AttestationNonPaiement.pdf"
            filepath = os.path.join(output_folder, filename)
            
            c = canvas.Canvas(filepath, pagesize=A4)
            width, height = A4
            
            # En-tête
            c.setFont("Helvetica-Bold", 14)
            c.drawString(cm, height - cm, "ATTESTATION DE NON-PAIEMENT")
            
            # Corps
            c.setFont("Helvetica", 10)
            y = height - 2.5*cm
            
            text = [
                f"Dossier: {self.dossier_no}",
                f"Date: {datetime.now().strftime('%d/%m/%Y')}",
                f"Partenaire: {dossier_data.get('partner_nom', 'N/A')}",
                f"Montant: {dossier_data.get('montant_facture', '0')} {dossier_data.get('devise_facture', 'USD')}",
                "",
                "Je soussigné(e), atteste que le paiement n'a pas été effectué",
                "pour cette opération à la date de rédaction.",
                "",
            ]
            
            for line in text:
                c.drawString(cm, y, line)
                y -= 0.6*cm
            
            # Signature
            y -= 0.5*cm
            c.drawString(cm, y, "Signature: _______________________")
            c.drawString(cm, y - 0.8*cm, f"Date: {datetime.now().strftime('%d/%m/%Y')}")
            
            c.save()
            return filepath
            
        except Exception as e:
            print(f"Erreur génération attestation: {e}")
            return None
    
    def generate_ordre_transit(self, output_folder: str, transitaire_nom: str,
                              dossier_data: dict) -> Optional[str]:
        """
        Génère un ordre de transit pour un transitaire spécifique
        """
        try:
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)
            
            filename = f"{self.dossier_no}_OrdreTransit_{transitaire_nom}.pdf"
            filepath = os.path.join(output_folder, filename)
            
            c = canvas.Canvas(filepath, pagesize=A4)
            width, height = A4
            
            # En-tête
            c.setFont("Helvetica-Bold", 14)
            c.drawString(cm, height - cm, "ORDRE DE TRANSIT")
            
            # Corps
            c.setFont("Helvetica", 10)
            y = height - 2.5*cm
            
            def draw_line(text, bold=False, offset=0.6):
                nonlocal y
                if bold:
                    c.setFont("Helvetica-Bold", 10)
                else:
                    c.setFont("Helvetica", 10)
                c.drawString(cm, y, text)
                y -= offset*cm
            
            draw_line(f"Dossier: {self.dossier_no}", bold=True)
            draw_line(f"Transitaire: {transitaire_nom}")
            draw_line(f"Type d'opération: {self.dossier_type}")
            draw_line(f"Date: {datetime.now().strftime('%d/%m/%Y')}")
            
            y -= 0.3*cm
            draw_line(f"Partenaire: {dossier_data.get('partner_nom', 'N/A')}", bold=True)
            draw_line(f"Navire/Avion: {dossier_data.get('transport_nom', 'N/A')}")
            draw_line(f"Voyage: {dossier_data.get('voyage', 'N/A')}")
            draw_line(f"BL Ref: {dossier_data.get('bl_ref', 'N/A')}")
            
            y -= 0.3*cm
            draw_line("À faire:")
            draw_line("  ☐ Recevoir marchandises")
            draw_line("  ☐ Procéder à l'inspection")
            draw_line("  ☐ Enregistrer poids/conteneurs")
            draw_line("  ☐ Délivrer autorisation")
            
            # Signature
            y -= 0.5*cm
            c.drawString(cm, y, "Signature: _______________________")
            c.drawString(cm, y - 0.8*cm, f"Date: {datetime.now().strftime('%d/%m/%Y')}")
            
            c.save()
            return filepath
            
        except Exception as e:
            print(f"Erreur génération ordre transit: {e}")
            return None
    
    def generate_annex6(self, output_folder: str, dossier_data: dict) -> Optional[str]:
        """
        Génère l'Annexe 6 avec les marchandises sélectionnées
        
        Args:
            output_folder: Dossier de destination
            dossier_data: Dictionnaire avec les données du dossier
            
        Returns:
            str: Chemin du fichier généré, None si erreur
        """
        try:
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)
            
            filename = f"{self.dossier_no}_Annexe6.pdf"
            filepath = os.path.join(output_folder, filename)
            
            c = canvas.Canvas(filepath, pagesize=A4)
            width, height = A4
            
            # En-tête
            c.setFont("Helvetica-Bold", 16)
            c.drawString(cm, height - cm, "ANNEXE 6")
            
            # Infos générales
            c.setFont("Helvetica", 10)
            y = height - 2*cm
            
            def draw_line(text, bold=False, offset=0.6):
                nonlocal y
                if bold:
                    c.setFont("Helvetica-Bold", 10)
                else:
                    c.setFont("Helvetica", 10)
                c.drawString(cm, y, text)
                y -= offset*cm
            
            draw_line(f"Dossier N°: {self.dossier_no}", bold=True)
            draw_line(f"Type: {self.dossier_type}")
            draw_line(f"Date: {dossier_data.get('dossier_ouvert_le', datetime.now().strftime('%d/%m/%Y'))}")
            draw_line(f"Partenaire: {dossier_data.get('partner_nom', 'N/A')}")
            
            y -= 0.5*cm
            
            # Tableau des marchandises pour l'Annexe 6
            marchandises = dossier_data.get('marchandises', [])
            # Filtrer uniquement les marchandises avec ajouter_annex6 = True
            marchandises_annex6 = [m for m in marchandises if m.get('ajouter_annex6', False)]
            
            if marchandises_annex6:
                draw_line("Marchandises:", bold=True)
                y -= 0.3*cm
                
                # En-tête du tableau
                x_start = cm
                x_num = x_start
                x_designation = x_start + 1*cm
                x_nomenclature = x_start + 6*cm
                x_quantite = x_start + 10*cm
                x_unite = x_start + 13*cm
                x_prix = x_start + 15.5*cm
                
                c.setFont("Helvetica-Bold", 9)
                c.drawString(x_num, y, "N°")
                c.drawString(x_designation, y, "Désignation")
                c.drawString(x_nomenclature, y, "Nomenclature")
                c.drawString(x_quantite, y, "Qté")
                c.drawString(x_unite, y, "Unité")
                c.drawString(x_prix, y, "Prix")
                
                y -= 0.5*cm
                c.line(x_start, y, x_start + 18*cm, y)  # Ligne de séparation
                y -= 0.3*cm
                
                # Lignes de marchandises
                c.setFont("Helvetica", 9)
                for marchandise in marchandises_annex6:
                    if y < 3*cm:  # Nouvelle page si nécessaire
                        c.showPage()
                        y = height - 2*cm
                    
                    num = str(marchandise.get('numero', ''))
                    designation = marchandise.get('designation', '')[:40]  # Limiter la longueur
                    nomenclature = marchandise.get('nomenclature', '')[:15]
                    quantite = marchandise.get('quantite', '')
                    unite = marchandise.get('unite', '')
                    prix = marchandise.get('prix_total_usd', '') or marchandise.get('prix_total_eur', '')
                    
                    c.drawString(x_num, y, num)
                    c.drawString(x_designation, y, designation)
                    c.drawString(x_nomenclature, y, nomenclature)
                    c.drawString(x_quantite, y, quantite)
                    c.drawString(x_unite, y, unite)
                    c.drawString(x_prix, y, prix)
                    
                    y -= 0.5*cm
            else:
                draw_line("Aucune marchandise sélectionnée pour l'Annexe 6", bold=True)
            
            # Signature
            y = max(y, 3*cm)
            c.setFont("Helvetica", 9)
            c.drawString(cm, y, "Signature: _______________________")
            c.drawString(cm, y - 0.8*cm, f"Date: {datetime.now().strftime('%d/%m/%Y')}")
            
            c.save()
            return filepath
            
        except Exception as e:
            print(f"Erreur génération Annexe 6: {e}")
            return None
    
    @staticmethod
    def generate_all_documents(dossier_data: dict, output_folder: str,
                              transitaires: list = None) -> dict:
        """
        Génère tous les documents pour un dossier
        
        Args:
            dossier_data: Données du dossier
            output_folder: Dossier de sortie
            transitaires: Liste des transitaires à créer des ordres pour
            
        Returns:
            dict: Dictionnaire avec les fichiers générés et leur status
        """
        results = {}
        
        generator = DossierPDFGenerator(
            dossier_data.get('dossier_no', 'UNKNOWN'),
            dossier_data.get('type_dossier', 'Unknown')
        )
        
        couverture = generator.generate_couverture(output_folder, dossier_data)
        results['couverture'] = {'fichier': couverture, 'succes': couverture is not None}

        # Document principal
        doc_path = generator.generate_main_document(output_folder, dossier_data)
        results['document_principal'] = {
            'fichier': doc_path,
            'succes': doc_path is not None
        }

        annexe = generator.generate_annexe_i(output_folder, dossier_data)
        results['annexe_i'] = {'fichier': annexe, 'succes': annexe is not None}
        
        # Attestation
        attestation_path = generator.generate_attestation_non_paiement(output_folder, dossier_data)
        results['attestation'] = {
            'fichier': attestation_path,
            'succes': attestation_path is not None
        }
        
        # Annexe 6
        annex6_path = generator.generate_annex6(output_folder, dossier_data)
        results['annexe6'] = {
            'fichier': annex6_path,
            'succes': annex6_path is not None
        }
        
        # Ordres de transit
        results['ordres_transit'] = []
        if transitaires:
            for transitaire in transitaires:
                ordre_path = generator.generate_ordre_transit(
                    output_folder,
                    transitaire,
                    dossier_data
                )
                results['ordres_transit'].append({
                    'transitaire': transitaire,
                    'fichier': ordre_path,
                    'succes': ordre_path is not None
                })
        
        return results
