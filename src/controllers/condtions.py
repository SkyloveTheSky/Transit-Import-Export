# controller/conditions.py

class DossierConditions:
    """
    Logiques conditionnelles liées au type de dossier
    """

    IMPORT_TYPES = [
        "Importation maritime",
        "Importation Aérienne"
    ]

    EXPORT_TYPES = [
        "Exportation maritime",
        "Exportation Aérienne"
    ]

    @staticmethod
    def is_import(type_dossier: str) -> bool:
        return type_dossier in DossierConditions.IMPORT_TYPES

    @staticmethod
    def is_export(type_dossier: str) -> bool:
        return type_dossier in DossierConditions.EXPORT_TYPES

    @staticmethod
    def get_partner_label(type_dossier: str) -> str:
        """
        Retourne le bon label selon le type de dossier
        """
        if DossierConditions.is_import(type_dossier):
            return "FOURNISSEUR"
        elif DossierConditions.is_export(type_dossier):
            return "CLIENT"
        return "PARTENAIRE"
