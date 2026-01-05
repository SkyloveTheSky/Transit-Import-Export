# Expose database helpers at package level for simpler imports
from .database import (
    get_connection, ensure_tables,
    fetch_clients, save_client, delete_client,
    fetch_fournisseurs, save_fournisseur,
    fetch_transitaires, save_transitaire,
    fetch_entreprise, save_entreprise
)

__all__ = [
    'get_connection', 'ensure_tables',
    'fetch_clients', 'save_client', 'delete_client',
    'fetch_fournisseurs', 'save_fournisseur',
    'fetch_transitaires', 'save_transitaire',
    'fetch_entreprise', 'save_entreprise'
]
