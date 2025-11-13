"""Panneau de configuration pour l'interface graphique."""

import tkinter as tk
from tkinter import ttk, BooleanVar, StringVar


class ConfigPanel(ttk.Frame):
    """Panneau de configuration des options de scraping."""
    
    def __init__(self, parent, *args, **kwargs):
        """
        Initialise le panneau de configuration.
        
        Args:
            parent: Widget parent
        """
        super().__init__(parent, *args, **kwargs)
        self.setup_ui()
    
    def setup_ui(self):
        """Configure l'interface utilisateur du panneau."""
        # Titre
        title_label = ttk.Label(self, text="Options de scraping", font=('Arial', 12, 'bold'))
        title_label.pack(pady=10)
        
        # Frame pour les options d'extraction
        options_frame = ttk.LabelFrame(self, text="Types de données à extraire", padding=10)
        options_frame.pack(fill='x', padx=10, pady=5)
        
        # Variables pour les cases à cocher
        self.extract_text_var = BooleanVar(value=True)
        self.extract_images_var = BooleanVar(value=True)
        self.extract_structured_var = BooleanVar(value=True)
        self.download_images_var = BooleanVar(value=False)
        
        # Cases à cocher
        ttk.Checkbutton(
            options_frame,
            text="Extraire le texte",
            variable=self.extract_text_var
        ).pack(anchor='w', pady=2)
        
        ttk.Checkbutton(
            options_frame,
            text="Extraire les images",
            variable=self.extract_images_var
        ).pack(anchor='w', pady=2)
        
        ttk.Checkbutton(
            options_frame,
            text="Télécharger les images",
            variable=self.download_images_var
        ).pack(anchor='w', pady=2)
        
        ttk.Checkbutton(
            options_frame,
            text="Extraire les données structurées",
            variable=self.extract_structured_var
        ).pack(anchor='w', pady=2)
        
        # Frame pour les sélecteurs CSS
        selectors_frame = ttk.LabelFrame(self, text="Sélecteurs CSS (optionnel)", padding=10)
        selectors_frame.pack(fill='x', padx=10, pady=5)
        
        # Sélecteur pour le texte
        ttk.Label(selectors_frame, text="Sélecteur texte:").pack(anchor='w')
        self.text_selector_var = StringVar()
        ttk.Entry(selectors_frame, textvariable=self.text_selector_var, width=50).pack(fill='x', pady=2)
        
        # Sélecteur pour les images
        ttk.Label(selectors_frame, text="Sélecteur images:").pack(anchor='w', pady=(5, 0))
        self.image_selector_var = StringVar()
        ttk.Entry(selectors_frame, textvariable=self.image_selector_var, width=50).pack(fill='x', pady=2)
        
        # Sélecteur pour les données structurées
        ttk.Label(selectors_frame, text="Sélecteur données:").pack(anchor='w', pady=(5, 0))
        self.data_selector_var = StringVar()
        ttk.Entry(selectors_frame, textvariable=self.data_selector_var, width=50).pack(fill='x', pady=2)
        
        # Info sur les sélecteurs
        info_label = ttk.Label(
            selectors_frame,
            text="Exemples: 'p', '.class', '#id', 'div.content'",
            font=('Arial', 8),
            foreground='gray'
        )
        info_label.pack(anchor='w', pady=(2, 0))
    
    def get_config(self) -> dict:
        """
        Récupère la configuration actuelle.
        
        Returns:
            Dictionnaire contenant la configuration
        """
        return {
            'extract_text': self.extract_text_var.get(),
            'extract_images': self.extract_images_var.get(),
            'extract_structured': self.extract_structured_var.get(),
            'download_images': self.download_images_var.get(),
            'text_selector': self.text_selector_var.get().strip() or None,
            'image_selector': self.image_selector_var.get().strip() or None,
            'data_selector': self.data_selector_var.get().strip() or None
        }

