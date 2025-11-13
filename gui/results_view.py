"""Vue des résultats pour l'interface graphique."""

import tkinter as tk
from tkinter import ttk, scrolledtext
import json
from typing import Dict, Any


class ResultsView(ttk.Frame):
    """Vue pour afficher les résultats du scraping."""
    
    def __init__(self, parent, *args, **kwargs):
        """
        Initialise la vue des résultats.
        
        Args:
            parent: Widget parent
        """
        super().__init__(parent, *args, **kwargs)
        self.setup_ui()
    
    def setup_ui(self):
        """Configure l'interface utilisateur de la vue."""
        # Notebook pour les onglets
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Onglet Résumé
        self.summary_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.summary_frame, text="Résumé")
        self.summary_text = scrolledtext.ScrolledText(
            self.summary_frame,
            wrap=tk.WORD,
            width=80,
            height=20
        )
        self.summary_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Onglet Texte
        self.text_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.text_frame, text="Texte")
        self.text_display = scrolledtext.ScrolledText(
            self.text_frame,
            wrap=tk.WORD,
            width=80,
            height=20
        )
        self.text_display.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Onglet Images
        self.images_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.images_frame, text="Images")
        self.images_text = scrolledtext.ScrolledText(
            self.images_frame,
            wrap=tk.WORD,
            width=80,
            height=20
        )
        self.images_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Onglet Données structurées
        self.data_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.data_frame, text="Données structurées")
        self.data_display = scrolledtext.ScrolledText(
            self.data_frame,
            wrap=tk.WORD,
            width=80,
            height=20
        )
        self.data_display.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Onglet JSON
        self.json_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.json_frame, text="JSON")
        self.json_display = scrolledtext.ScrolledText(
            self.json_frame,
            wrap=tk.WORD,
            width=80,
            height=20
        )
        self.json_display.pack(fill='both', expand=True, padx=5, pady=5)
    
    def clear(self):
        """Efface tous les affichages."""
        self.summary_text.delete(1.0, tk.END)
        self.text_display.delete(1.0, tk.END)
        self.images_text.delete(1.0, tk.END)
        self.data_display.delete(1.0, tk.END)
        self.json_display.delete(1.0, tk.END)
    
    def display_results(self, results: Dict[str, Any]):
        """
        Affiche les résultats du scraping.
        
        Args:
            results: Dictionnaire contenant les résultats du scraping
        """
        self.clear()
        
        # Résumé
        summary = self._format_summary(results)
        self.summary_text.insert(1.0, summary)
        
        # Texte
        text_content = self._format_text(results.get('text', {}))
        self.text_display.insert(1.0, text_content)
        
        # Images
        images_content = self._format_images(results.get('images', {}))
        self.images_text.insert(1.0, images_content)
        
        # Données structurées
        data_content = self._format_structured_data(results.get('structured_data', {}))
        self.data_display.insert(1.0, data_content)
        
        # JSON complet
        json_content = json.dumps(results, indent=2, ensure_ascii=False)
        self.json_display.insert(1.0, json_content)
    
    def _format_summary(self, results: Dict[str, Any]) -> str:
        """Formate le résumé des résultats."""
        lines = []
        lines.append("=" * 60)
        lines.append("RÉSUMÉ DU SCRAPING")
        lines.append("=" * 60)
        lines.append(f"\nURL: {results.get('url', 'N/A')}")
        lines.append(f"Statut: {'✓ Succès' if results.get('success') else '✗ Échec'}")
        
        if 'error' in results:
            lines.append(f"\nErreur: {results['error']}")
        
        # Compter les éléments extraits
        text_data = results.get('text', {})
        images_data = results.get('images', {})
        structured_data = results.get('structured_data', {})
        
        lines.append("\n" + "-" * 60)
        lines.append("ÉLÉMENTS EXTRAITS:")
        lines.append("-" * 60)
        
        if 'all_text' in text_data:
            lines.append(f"Texte: {len(text_data.get('all_text', ''))} caractères")
        if 'paragraphs' in text_data:
            lines.append(f"Paragraphes: {len(text_data.get('paragraphs', []))}")
        if 'headings' in text_data:
            lines.append(f"Titres: {len(text_data.get('headings', []))}")
        if 'links' in text_data:
            lines.append(f"Liens: {len(text_data.get('links', []))}")
        
        if 'all_images' in images_data:
            lines.append(f"Images: {len(images_data.get('all_images', []))}")
        if 'selected' in images_data:
            lines.append(f"Images (sélectionnées): {len(images_data.get('selected', []))}")
        
        if 'tables' in structured_data:
            lines.append(f"Tableaux: {len(structured_data.get('tables', []))}")
        if 'lists' in structured_data:
            lines.append(f"Listes: {len(structured_data.get('lists', []))}")
        
        return "\n".join(lines)
    
    def _format_text(self, text_data: Dict[str, Any]) -> str:
        """Formate les données texte."""
        if not text_data:
            return "Aucune donnée texte extraite."
        
        lines = []
        
        if 'all_text' in text_data:
            lines.append("TEXTE COMPLET:")
            lines.append("-" * 60)
            lines.append(text_data['all_text'])
            lines.append("\n")
        
        if 'paragraphs' in text_data:
            lines.append("\nPARAGRAPHES:")
            lines.append("-" * 60)
            for i, para in enumerate(text_data['paragraphs'], 1):
                lines.append(f"\n[{i}] {para}")
            lines.append("\n")
        
        if 'headings' in text_data:
            lines.append("\nTITRES:")
            lines.append("-" * 60)
            for heading in text_data['headings']:
                level = heading.get('level', '?')
                text = heading.get('text', '')
                lines.append(f"H{level}: {text}")
            lines.append("\n")
        
        if 'links' in text_data:
            lines.append("\nLIENS:")
            lines.append("-" * 60)
            for link in text_data['links']:
                text = link.get('text', '')
                url = link.get('url', '')
                lines.append(f"{text} -> {url}")
            lines.append("\n")
        
        if 'selected' in text_data:
            lines.append("\nÉLÉMENTS SÉLECTIONNÉS:")
            lines.append("-" * 60)
            for item in text_data['selected']:
                lines.append(f"[{item.get('tag', '?')}] {item.get('text', '')}")
            lines.append("\n")
        
        return "\n".join(lines) if lines else "Aucune donnée texte extraite."
    
    def _format_images(self, images_data: Dict[str, Any]) -> str:
        """Formate les données d'images."""
        if not images_data:
            return "Aucune image extraite."
        
        lines = []
        images = images_data.get('all_images', []) or images_data.get('selected', [])
        
        if not images:
            return "Aucune image extraite."
        
        lines.append(f"IMAGES TROUVÉES: {len(images)}")
        lines.append("=" * 60)
        
        for i, img in enumerate(images, 1):
            lines.append(f"\n[{i}]")
            lines.append(f"  URL: {img.get('url', 'N/A')}")
            if img.get('alt_text'):
                lines.append(f"  Texte alternatif: {img.get('alt_text')}")
            if img.get('local_path'):
                lines.append(f"  Fichier local: {img.get('local_path')}")
            if img.get('width'):
                lines.append(f"  Dimensions: {img.get('width')}x{img.get('height', '?')}")
        
        return "\n".join(lines)
    
    def _format_structured_data(self, data: Dict[str, Any]) -> str:
        """Formate les données structurées."""
        if not data:
            return "Aucune donnée structurée extraite."
        
        lines = []
        
        if 'tables' in data:
            lines.append("TABLEAUX:")
            lines.append("=" * 60)
            for i, table in enumerate(data['tables'], 1):
                lines.append(f"\nTableau {i}:")
                if table.get('headers'):
                    lines.append(f"  En-têtes: {', '.join(table['headers'])}")
                rows = table.get('rows', [])
                lines.append(f"  Lignes: {len(rows)}")
                # Afficher les premières lignes
                for j, row in enumerate(rows[:5], 1):
                    if isinstance(row, dict):
                        lines.append(f"    [{j}] {row}")
                    else:
                        lines.append(f"    [{j}] {row}")
                if len(rows) > 5:
                    lines.append(f"    ... ({len(rows) - 5} lignes supplémentaires)")
            lines.append("\n")
        
        if 'lists' in data:
            lines.append("\nLISTES:")
            lines.append("=" * 60)
            for i, list_item in enumerate(data['lists'], 1):
                lines.append(f"\nListe {i} ({list_item.get('type', '?')}):")
                items = list_item.get('items', [])
                for j, item in enumerate(items[:10], 1):
                    lines.append(f"  {j}. {item}")
                if len(items) > 10:
                    lines.append(f"  ... ({len(items) - 10} éléments supplémentaires)")
            lines.append("\n")
        
        if 'metadata' in data:
            lines.append("\nMÉTADONNÉES:")
            lines.append("=" * 60)
            meta = data['metadata']
            if meta.get('title'):
                lines.append(f"Titre: {meta['title']}")
            if meta.get('description'):
                lines.append(f"Description: {meta['description']}")
            if meta.get('keywords'):
                lines.append(f"Mots-clés: {meta['keywords']}")
            lines.append("\n")
        
        if 'selected' in data:
            lines.append("\nÉLÉMENTS SÉLECTIONNÉS:")
            lines.append("=" * 60)
            for item in data['selected']:
                lines.append(f"[{item.get('tag', '?')}] {item.get('text', '')[:100]}")
            lines.append("\n")
        
        return "\n".join(lines) if lines else "Aucune donnée structurée extraite."

