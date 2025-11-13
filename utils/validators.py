"""Utilitaires de validation."""

import re
from urllib.parse import urlparse


def is_valid_url(url: str) -> bool:
    """
    Valide si une chaîne est une URL valide.
    
    Args:
        url: La chaîne à valider
        
    Returns:
        True si l'URL est valide, False sinon
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def normalize_url(url: str) -> str:
    """
    Normalise une URL en ajoutant le schéma si nécessaire.
    
    Args:
        url: L'URL à normaliser
        
    Returns:
        L'URL normalisée
    """
    url = url.strip()
    if not url:
        return url
    
    # Si l'URL ne commence pas par http:// ou https://, ajouter https://
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    return url


def sanitize_filename(filename: str) -> str:
    """
    Nettoie un nom de fichier en supprimant les caractères invalides.
    
    Args:
        filename: Le nom de fichier à nettoyer
        
    Returns:
        Le nom de fichier nettoyé
    """
    # Remplacer les caractères invalides par des underscores
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Limiter la longueur
    if len(filename) > 200:
        filename = filename[:200]
    return filename

