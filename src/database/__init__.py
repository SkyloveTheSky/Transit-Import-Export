# Expose database helpers at package level for simpler imports
from .database import (
    get_connection, ensure_tables,
    fetch_clients, save_client, delete_client,
    fetch_fournisseurs, save_fournisseur,
    fetch_transitaires, save_transitaire,
    fetch_entreprise, save_entreprise,
    fetch_dossiers, fetch_dossier, fetch_dossier_marchandises,
    save_dossier, delete_dossier,
    register_user, get_user_by_username, get_user_by_email, update_last_login,
    search_dossiers, update_dossier_status, log_activity, fetch_activity,
    list_users, update_user_role, ensure_bootstrap_access,
)

__all__ = [
    'get_connection', 'ensure_tables',
    'fetch_clients', 'save_client', 'delete_client',
    'fetch_fournisseurs', 'save_fournisseur',
    'fetch_transitaires', 'save_transitaire',
    'fetch_entreprise', 'save_entreprise',
    'fetch_dossiers', 'fetch_dossier', 'fetch_dossier_marchandises',
    'save_dossier', 'delete_dossier',
    'register_user', 'get_user_by_username', 'get_user_by_email', 'update_last_login',
    'search_dossiers', 'update_dossier_status', 'log_activity', 'fetch_activity',
    'list_users', 'update_user_role', 'ensure_bootstrap_access',
]
