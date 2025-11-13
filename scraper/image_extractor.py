"""Extracteur d'images depuis des pages web."""

import os
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from utils.validators import sanitize_filename


class ImageExtractor:
    """Classe pour extraire et télécharger des images depuis des pages web."""
    
    def __init__(self, soup: BeautifulSoup, base_url: str, download_dir: str = "data/images"):
        """
        Initialise l'extracteur d'images.
        
        Args:
            soup: Objet BeautifulSoup parsé
            base_url: URL de base pour résoudre les URLs relatives
            download_dir: Répertoire pour télécharger les images
        """
        self.soup = soup
        self.base_url = base_url
        self.download_dir = download_dir
        os.makedirs(download_dir, exist_ok=True)
    
    def extract_all_images(self, download: bool = False) -> List[Dict[str, Optional[str]]]:
        """
        Extrait toutes les images de la page.
        
        Args:
            download: Si True, télécharge les images localement
            
        Returns:
            Liste de dictionnaires contenant les informations sur les images
        """
        images = []
        img_tags = self.soup.find_all('img')
        
        for img in img_tags:
            img_url = img.get('src') or img.get('data-src') or img.get('data-lazy-src')
            if not img_url:
                continue
            
            # Résoudre l'URL relative
            img_url = urljoin(self.base_url, img_url)
            
            # Extraire le texte alternatif
            alt_text = img.get('alt', '')
            
            # Télécharger si demandé
            local_path = None
            if download:
                local_path = self._download_image(img_url)
            
            images.append({
                'url': img_url,
                'alt_text': alt_text,
                'local_path': local_path,
                'width': img.get('width'),
                'height': img.get('height')
            })
        
        return images
    
    def extract_by_selector(self, selector: str, download: bool = False) -> List[Dict[str, Optional[str]]]:
        """
        Extrait des images selon un sélecteur CSS.
        
        Args:
            selector: Sélecteur CSS
            download: Si True, télécharge les images localement
            
        Returns:
            Liste de dictionnaires contenant les informations sur les images
        """
        images = []
        elements = self.soup.select(selector)
        
        for element in elements:
            # Chercher les images dans l'élément
            img_tags = element.find_all('img')
            for img in img_tags:
                img_url = img.get('src') or img.get('data-src') or img.get('data-lazy-src')
                if not img_url:
                    continue
                
                img_url = urljoin(self.base_url, img_url)
                alt_text = img.get('alt', '')
                
                local_path = None
                if download:
                    local_path = self._download_image(img_url)
                
                images.append({
                    'url': img_url,
                    'alt_text': alt_text,
                    'local_path': local_path,
                    'width': img.get('width'),
                    'height': img.get('height')
                })
        
        return images
    
    def _download_image(self, url: str) -> Optional[str]:
        """
        Télécharge une image depuis une URL.
        
        Args:
            url: URL de l'image
            
        Returns:
            Chemin local du fichier téléchargé, ou None en cas d'erreur
        """
        try:
            # Obtenir le nom de fichier depuis l'URL
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            
            # Si pas de nom de fichier, utiliser un nom par défaut
            if not filename or '.' not in filename:
                filename = 'image.jpg'
            
            # Nettoyer le nom de fichier
            filename = sanitize_filename(filename)
            
            # Télécharger l'image
            response = requests.get(url, timeout=10, stream=True)
            response.raise_for_status()
            
            # Déterminer l'extension depuis le Content-Type si nécessaire
            content_type = response.headers.get('content-type', '')
            if 'image' in content_type:
                ext = content_type.split('/')[-1]
                if '.' not in filename:
                    filename = f"{filename}.{ext}"
            
            # Sauvegarder le fichier
            file_path = os.path.join(self.download_dir, filename)
            
            # Éviter les doublons
            counter = 1
            original_path = file_path
            while os.path.exists(file_path):
                name, ext = os.path.splitext(original_path)
                file_path = f"{name}_{counter}{ext}"
                counter += 1
            
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            return file_path
            
        except Exception as e:
            print(f"Erreur lors du téléchargement de {url}: {e}")
            return None

