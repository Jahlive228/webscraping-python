"""Extracteur de texte depuis des pages web."""

from bs4 import BeautifulSoup
from typing import List, Optional, Dict


class TextExtractor:
    """Classe pour extraire du texte depuis des pages HTML."""
    
    def __init__(self, soup: BeautifulSoup):
        """
        Initialise l'extracteur de texte.
        
        Args:
            soup: Objet BeautifulSoup parsé
        """
        self.soup = soup
    
    def extract_all_text(self) -> str:
        """
        Extrait tout le texte visible de la page.
        
        Returns:
            Le texte complet de la page
        """
        # Supprimer les scripts et styles
        for script in self.soup(["script", "style", "meta", "link"]):
            script.decompose()
        
        # Obtenir le texte
        text = self.soup.get_text()
        
        # Nettoyer les espaces multiples
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    
    def extract_by_selector(self, selector: str) -> List[Dict[str, str]]:
        """
        Extrait du texte selon un sélecteur CSS.
        
        Args:
            selector: Sélecteur CSS (ex: 'p', '.class', '#id')
            
        Returns:
            Liste de dictionnaires contenant le texte et le sélecteur
        """
        results = []
        elements = self.soup.select(selector)
        
        for element in elements:
            text = element.get_text(strip=True)
            if text:
                results.append({
                    'text': text,
                    'selector': selector,
                    'tag': element.name
                })
        
        return results
    
    def extract_paragraphs(self) -> List[str]:
        """
        Extrait tous les paragraphes de la page.
        
        Returns:
            Liste des paragraphes
        """
        paragraphs = []
        for p in self.soup.find_all('p'):
            text = p.get_text(strip=True)
            if text:
                paragraphs.append(text)
        
        return paragraphs
    
    def extract_headings(self) -> List[Dict[str, str]]:
        """
        Extrait tous les titres (h1-h6) de la page.
        
        Returns:
            Liste de dictionnaires contenant le niveau et le texte du titre
        """
        headings = []
        for i in range(1, 7):
            for heading in self.soup.find_all(f'h{i}'):
                text = heading.get_text(strip=True)
                if text:
                    headings.append({
                        'level': i,
                        'text': text,
                        'tag': f'h{i}'
                    })
        
        return headings
    
    def extract_links_text(self) -> List[Dict[str, str]]:
        """
        Extrait le texte de tous les liens.
        
        Returns:
            Liste de dictionnaires contenant le texte et l'URL du lien
        """
        links = []
        for link in self.soup.find_all('a', href=True):
            text = link.get_text(strip=True)
            href = link.get('href', '')
            if text or href:
                links.append({
                    'text': text,
                    'url': href
                })
        
        return links

