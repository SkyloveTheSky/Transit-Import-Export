"""
Gestionnaire de traductions multi-langue pour Fetra
Supporte : Français (FR) et Anglais (EN)
"""

import json
import os
from typing import Dict, Optional

class TranslationManager:
    """Gestionnaire centralisé des traductions"""
    
    _instance = None
    _current_language = "FR"
    _translations: Dict[str, Dict[str, str]] = {}
    
    def __new__(cls):
        """Singleton pattern"""
        if cls._instance is None:
            cls._instance = super(TranslationManager, cls).__new__(cls)
            cls._instance._init_translations()
        return cls._instance
    
    def _init_translations(self):
        """Charge les traductions depuis le fichier JSON"""
        try:
            translations_file = os.path.join(
                os.path.dirname(__file__), 
                "translations.json"
            )
            if os.path.exists(translations_file):
                with open(translations_file, 'r', encoding='utf-8') as f:
                    self._translations = json.load(f)
            else:
                print(f"Fichier de traductions non trouvé: {translations_file}")
                self._translations = {"FR": {}, "EN": {}}
        except Exception as e:
            print(f"Erreur lors du chargement des traductions: {e}")
            self._translations = {"FR": {}, "EN": {}}
    
    @classmethod
    def get_instance(cls) -> 'TranslationManager':
        """Retourne l'instance singleton"""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def set_language(self, language: str):
        """Définit la langue actuelle (FR ou EN)"""
        if language in ["FR", "EN"]:
            self._current_language = language
            print(f"[TranslationManager] Langue définie à: {language}")
        else:
            print(f"[TranslationManager] Langue non supportée: {language}")
    
    def get_language(self) -> str:
        """Retourne la langue actuelle"""
        return self._current_language
    
    def translate(self, key: str, default: str = "") -> str:
        """
        Traduit une clé dans la langue actuelle
        
        Args:
            key: Clé de traduction (ex: "btn_save", "label_dossier")
            default: Texte par défaut si la clé n'existe pas
        
        Returns:
            Texte traduit ou texte par défaut
        """
        if self._current_language in self._translations:
            if key in self._translations[self._current_language]:
                return self._translations[self._current_language][key]
        
        # Fallback sur FR si non trouvé
        if "FR" in self._translations and key in self._translations["FR"]:
            return self._translations["FR"][key]
        
        # Fallback sur le texte fourni
        return default
    
    def t(self, key: str, default: str = "") -> str:
        """Alias court pour translate()"""
        return self.translate(key, default)

# Instance globale
_translator = TranslationManager.get_instance()

def t(key: str, default: str = "") -> str:
    """Fonction globale de traduction"""
    return _translator.translate(key, default)

def set_language(language: str):
    """Définit la langue globale"""
    _translator.set_language(language)

def get_language() -> str:
    """Retourne la langue actuelle"""
    return _translator.get_language()
