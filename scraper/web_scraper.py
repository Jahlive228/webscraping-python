"""Classe principale de scraping web."""

import requests
from bs4 import BeautifulSoup
from typing import Dict, Optional, Callable
from urllib.parse import urljoin

from scraper.text_extractor import TextExtractor
from scraper.image_extractor import ImageExtractor
from scraper.data_parser import DataParser
from utils.validators import is_valid_url, normalize_url


class WebScraper:
    """Classe principale pour orchestrer le scraping web."""
    
    def __init__(self, timeout: int = 10, headers: Optional[Dict[str, str]] = None):
        """
        Initialise le scraper web.
        
        Args:
            timeout: Timeout pour les requêtes HTTP en secondes
            headers: En-têtes HTTP personnalisés
        """
        self.timeout = timeout
        self.default_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        if headers:
            self.default_headers.update(headers)
        
        self.soup = None
        self.url = None
        self.response = None
    
    def fetch_page(self, url: str) -> bool:
        """
        Récupère une page web.
        
        Args:
            url: URL de la page à récupérer
            
        Returns:
            True si la récupération a réussi, False sinon
        """
        try:
            # Normaliser l'URL
            url = normalize_url(url)
            
            if not is_valid_url(url):
                raise ValueError(f"URL invalide: {url}")
            
            self.url = url
            
            # Faire la requête
            self.response = requests.get(
                url,
                headers=self.default_headers,
                timeout=self.timeout,
                allow_redirects=True
            )
            self.response.raise_for_status()
            
            # Parser le HTML
            self.soup = BeautifulSoup(self.response.content, 'html.parser')
            
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"Erreur lors de la récupération de la page: {e}")
            return False
        except Exception as e:
            print(f"Erreur inattendue: {e}")
            return False
    
    def extract_text(self, selector: Optional[str] = None) -> Dict[str, any]:
        """
        Extrait du texte de la page.
        
        Args:
            selector: Sélecteur CSS optionnel pour cibler des éléments spécifiques
            
        Returns:
            Dictionnaire contenant les données texte extraites
        """
        if not self.soup:
            return {'error': 'Aucune page chargée'}
        
        extractor = TextExtractor(self.soup)
        result = {}
        
        if selector:
            result['selected'] = extractor.extract_by_selector(selector)
        else:
            result['all_text'] = extractor.extract_all_text()
            result['paragraphs'] = extractor.extract_paragraphs()
            result['headings'] = extractor.extract_headings()
            result['links'] = extractor.extract_links_text()
        
        return result
    
    def extract_images(self, download: bool = False, selector: Optional[str] = None) -> Dict[str, any]:
        """
        Extrait des images de la page.
        
        Args:
            download: Si True, télécharge les images localement
            selector: Sélecteur CSS optionnel pour cibler des éléments spécifiques
            
        Returns:
            Dictionnaire contenant les informations sur les images
        """
        if not self.soup:
            return {'error': 'Aucune page chargée'}
        
        extractor = ImageExtractor(self.soup, self.url)
        result = {}
        
        if selector:
            result['selected'] = extractor.extract_by_selector(selector, download)
        else:
            result['all_images'] = extractor.extract_all_images(download)
        
        return result
    
    def extract_structured_data(self, selector: Optional[str] = None) -> Dict[str, any]:
        """
        Extrait des données structurées de la page.
        
        Args:
            selector: Sélecteur CSS optionnel pour cibler des éléments spécifiques
            
        Returns:
            Dictionnaire contenant les données structurées
        """
        if not self.soup:
            return {'error': 'Aucune page chargée'}
        
        parser = DataParser(self.soup)
        result = {}
        
        if selector:
            result['selected'] = parser.extract_by_selector(selector)
        else:
            result['tables'] = parser.extract_tables()
            result['lists'] = parser.extract_lists()
            result['metadata'] = parser.extract_metadata()
        
        return result
    
    def scrape(self, url: str, extract_text: bool = True, extract_images: bool = True,
               extract_structured: bool = True, download_images: bool = False,
               text_selector: Optional[str] = None, image_selector: Optional[str] = None,
               data_selector: Optional[str] = None, progress_callback: Optional[Callable] = None) -> Dict[str, any]:
        """
        Effectue un scraping complet de la page.
        
        Args:
            url: URL de la page à scraper
            extract_text: Si True, extrait le texte
            extract_images: Si True, extrait les images
            extract_structured: Si True, extrait les données structurées
            download_images: Si True, télécharge les images
            text_selector: Sélecteur CSS pour le texte
            image_selector: Sélecteur CSS pour les images
            data_selector: Sélecteur CSS pour les données structurées
            progress_callback: Fonction de callback pour le suivi de progression
            
        Returns:
            Dictionnaire contenant toutes les données extraites
        """
        result = {
            'url': url,
            'success': False,
            'text': {},
            'images': {},
            'structured_data': {}
        }
        
        if progress_callback:
            progress_callback("Récupération de la page...")
        
        # Récupérer la page
        if not self.fetch_page(url):
            result['error'] = 'Impossible de récupérer la page'
            return result
        
        result['success'] = True
        
        # Extraire le texte
        if extract_text:
            if progress_callback:
                progress_callback("Extraction du texte...")
            result['text'] = self.extract_text(text_selector)
        
        # Extraire les images
        if extract_images:
            if progress_callback:
                progress_callback("Extraction des images...")
            result['images'] = self.extract_images(download_images, image_selector)
        
        # Extraire les données structurées
        if extract_structured:
            if progress_callback:
                progress_callback("Extraction des données structurées...")
            result['structured_data'] = self.extract_structured_data(data_selector)
        
        if progress_callback:
            progress_callback("Scraping terminé!")
        
        return result

