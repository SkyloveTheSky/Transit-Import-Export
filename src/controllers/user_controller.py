"""
Contrôleur pour la gestion des utilisateurs
"""
import hashlib
from typing import Optional, Tuple
from database.database import (
    register_user, get_user_by_username, get_user_by_email, update_last_login
)


class UserController:
    """Contrôleur pour gérer les utilisateurs"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash un mot de passe avec SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """Vérifie si un mot de passe correspond au hash"""
        return UserController.hash_password(password) == password_hash
    
    @staticmethod
    def register(username: str, email: str, password: str, full_name: str = "", parent=None) -> Tuple[bool, str]:
        """
        Enregistre un nouvel utilisateur
        
        Retourne:
            (success: bool, message: str)
        """
        # Validation
        if not username or not username.strip():
            return False, "Le nom d'utilisateur est requis"
        if not email or not email.strip():
            return False, "L'email est requis"
        if not password or len(password) < 6:
            return False, "Le mot de passe doit contenir au moins 6 caractères"
        
        # Vérifier si l'utilisateur existe déjà
        if get_user_by_username(username, parent=parent):
            return False, "Ce nom d'utilisateur est déjà utilisé"
        if get_user_by_email(email, parent=parent):
            return False, "Cet email est déjà utilisé"
        
        # Hasher le mot de passe
        password_hash = UserController.hash_password(password)
        
        # Enregistrer
        user_id = register_user(username, email, password_hash, full_name, parent=parent)
        if user_id:
            return True, "Inscription réussie !"
        else:
            return False, "Erreur lors de l'inscription"
    
    @staticmethod
    def login(username: str, password: str, parent=None) -> Tuple[bool, Optional[dict], str]:
        """
        Connecte un utilisateur
        
        Retourne:
            (success: bool, user_data: dict or None, message: str)
        """
        if not username or not password:
            return False, None, "Veuillez remplir tous les champs"
        
        # Récupérer l'utilisateur
        user = get_user_by_username(username, parent=parent)
        if not user:
            return False, None, "Nom d'utilisateur ou mot de passe incorrect"
        
        # Vérifier le mot de passe
        if not UserController.verify_password(password, user[3]):  # user[3] = password_hash
            return False, None, "Nom d'utilisateur ou mot de passe incorrect"
        
        # Mettre à jour la dernière connexion
        update_last_login(user[0], parent=parent)  # user[0] = id
        
        # Retourner les données utilisateur
        user_data = {
            "id": user[0],
            "username": user[1],
            "email": user[2],
            "full_name": user[4],
            "role": user[5]
        }
        
        return True, user_data, "Connexion réussie !"
