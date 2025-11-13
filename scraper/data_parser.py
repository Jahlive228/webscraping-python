"""Parseur de données structurées depuis des pages web."""

from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional


class DataParser:
    """Classe pour parser des données structurées (tableaux, listes, etc.)."""
    
    def __init__(self, soup: BeautifulSoup):
        """
        Initialise le parseur de données.
        
        Args:
            soup: Objet BeautifulSoup parsé
        """
        self.soup = soup
    
    def extract_tables(self) -> List[Dict[str, Any]]:
        """
        Extrait tous les tableaux de la page.
        
        Returns:
            Liste de dictionnaires contenant les données des tableaux
        """
        tables = []
        table_tags = self.soup.find_all('table')
        
        for table in table_tags:
            table_data = {
                'headers': [],
                'rows': []
            }
            
            # Extraire les en-têtes
            thead = table.find('thead')
            if thead:
                header_row = thead.find('tr')
                if header_row:
                    table_data['headers'] = [
                        th.get_text(strip=True) 
                        for th in header_row.find_all(['th', 'td'])
                    ]
            else:
                # Chercher la première ligne comme en-tête
                first_row = table.find('tr')
                if first_row:
                    table_data['headers'] = [
                        cell.get_text(strip=True) 
                        for cell in first_row.find_all(['th', 'td'])
                    ]
            
            # Extraire les lignes de données
            tbody = table.find('tbody') or table
            rows = tbody.find_all('tr')
            
            # Ignorer la première ligne si elle était utilisée comme en-tête
            start_idx = 1 if not thead and rows else 0
            
            for row in rows[start_idx:]:
                cells = [cell.get_text(strip=True) for cell in row.find_all(['td', 'th'])]
                if cells:
                    if table_data['headers']:
                        # Créer un dictionnaire avec les en-têtes comme clés
                        row_dict = dict(zip(table_data['headers'], cells))
                        table_data['rows'].append(row_dict)
                    else:
                        # Liste simple si pas d'en-têtes
                        table_data['rows'].append(cells)
            
            if table_data['rows']:
                tables.append(table_data)
        
        return tables
    
    def extract_lists(self) -> List[Dict[str, Any]]:
        """
        Extrait toutes les listes (ul, ol) de la page.
        
        Returns:
            Liste de dictionnaires contenant les données des listes
        """
        lists = []
        list_tags = self.soup.find_all(['ul', 'ol'])
        
        for list_tag in list_tags:
            list_type = list_tag.name  # 'ul' ou 'ol'
            items = []
            
            for li in list_tag.find_all('li', recursive=False):
                text = li.get_text(strip=True)
                if text:
                    items.append(text)
            
            if items:
                lists.append({
                    'type': list_type,
                    'items': items
                })
        
        return lists
    
    def extract_by_selector(self, selector: str) -> List[Dict[str, Any]]:
        """
        Extrait des données selon un sélecteur CSS personnalisé.
        
        Args:
            selector: Sélecteur CSS
            
        Returns:
            Liste de dictionnaires contenant les données extraites
        """
        results = []
        elements = self.soup.select(selector)
        
        for element in elements:
            data = {
                'tag': element.name,
                'text': element.get_text(strip=True),
                'attributes': dict(element.attrs),
                'html': str(element)
            }
            results.append(data)
        
        return results
    
    def extract_metadata(self) -> Dict[str, Any]:
        """
        Extrait les métadonnées de la page (meta tags, title, etc.).
        
        Returns:
            Dictionnaire contenant les métadonnées
        """
        metadata = {}
        
        # Titre
        title_tag = self.soup.find('title')
        if title_tag:
            metadata['title'] = title_tag.get_text(strip=True)
        
        # Meta description
        meta_desc = self.soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            metadata['description'] = meta_desc.get('content', '')
        
        # Meta keywords
        meta_keywords = self.soup.find('meta', attrs={'name': 'keywords'})
        if meta_keywords:
            metadata['keywords'] = meta_keywords.get('content', '')
        
        # Open Graph
        og_tags = self.soup.find_all('meta', attrs={'property': lambda x: x and x.startswith('og:')})
        metadata['open_graph'] = {}
        for tag in og_tags:
            prop = tag.get('property', '').replace('og:', '')
            content = tag.get('content', '')
            if prop and content:
                metadata['open_graph'][prop] = content
        
        # Toutes les autres meta tags
        all_meta = self.soup.find_all('meta')
        metadata['all_meta'] = {}
        for meta in all_meta:
            name = meta.get('name') or meta.get('property') or meta.get('http-equiv')
            content = meta.get('content', '')
            if name and content:
                metadata['all_meta'][name] = content
        
        return metadata

