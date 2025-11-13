"""Fenêtre principale de l'application."""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import json
from typing import Optional

from scraper.web_scraper import WebScraper
from database.db_manager import DatabaseManager
from gui.config_panel import ConfigPanel
from gui.results_view import ResultsView
from utils.validators import is_valid_url, normalize_url


class MainWindow:
    """Fenêtre principale de l'application de web scraping."""
    
    def __init__(self, root: tk.Tk):
        """
        Initialise la fenêtre principale.
        
        Args:
            root: Fenêtre racine Tkinter
        """
        self.root = root
        self.root.title("Application de Web Scraping")
        self.root.geometry("1000x700")
        
        self.scraper = WebScraper()
        self.db_manager = DatabaseManager()
        self.current_session_id: Optional[int] = None
        self.is_scraping = False
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configure l'interface utilisateur."""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill='both', expand=True)
        
        # Frame pour l'URL
        url_frame = ttk.LabelFrame(main_frame, text="URL à scraper", padding=10)
        url_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(url_frame, text="URL:").pack(side='left', padx=(0, 5))
        self.url_var = tk.StringVar()
        url_entry = ttk.Entry(url_frame, textvariable=self.url_var, width=60)
        url_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        url_entry.bind('<Return>', lambda e: self.start_scraping())
        
        # Boutons de contrôle
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', pady=(0, 10))
        
        self.start_button = ttk.Button(
            button_frame,
            text="Démarrer le scraping",
            command=self.start_scraping
        )
        self.start_button.pack(side='left', padx=(0, 5))
        
        self.stop_button = ttk.Button(
            button_frame,
            text="Arrêter",
            command=self.stop_scraping,
            state='disabled'
        )
        self.stop_button.pack(side='left', padx=(0, 5))
        
        self.save_button = ttk.Button(
            button_frame,
            text="Sauvegarder les résultats",
            command=self.save_results,
            state='disabled'
        )
        self.save_button.pack(side='left', padx=(0, 5))
        
        self.view_history_button = ttk.Button(
            button_frame,
            text="Historique",
            command=self.view_history
        )
        self.view_history_button.pack(side='left')
        
        # Barre de progression
        self.progress_var = tk.StringVar(value="Prêt")
        self.progress_label = ttk.Label(button_frame, textvariable=self.progress_var)
        self.progress_label.pack(side='right', padx=(10, 0))
        
        # Panneau de configuration et résultats (côte à côte)
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill='both', expand=True)
        
        # Panneau de configuration (gauche)
        config_frame = ttk.Frame(content_frame, width=300)
        config_frame.pack(side='left', fill='y', padx=(0, 10))
        config_frame.pack_propagate(False)
        
        self.config_panel = ConfigPanel(config_frame)
        self.config_panel.pack(fill='both', expand=True)
        
        # Vue des résultats (droite)
        results_frame = ttk.Frame(content_frame)
        results_frame.pack(side='right', fill='both', expand=True)
        
        self.results_view = ResultsView(results_frame)
        self.results_view.pack(fill='both', expand=True)
        
        # Résultats actuels
        self.current_results = None
    
    def start_scraping(self):
        """Démarre le scraping dans un thread séparé."""
        url = self.url_var.get().strip()
        
        if not url:
            messagebox.showwarning("Attention", "Veuillez entrer une URL")
            return
        
        # Normaliser et valider l'URL
        url = normalize_url(url)
        if not is_valid_url(url):
            messagebox.showerror("Erreur", "URL invalide")
            return
        
        if self.is_scraping:
            messagebox.showinfo("Info", "Un scraping est déjà en cours")
            return
        
        # Désactiver les boutons
        self.start_button.config(state='disabled')
        self.stop_button.config(state='normal')
        self.save_button.config(state='disabled')
        self.is_scraping = True
        
        # Créer une session dans la base de données
        self.current_session_id = self.db_manager.create_session(url)
        
        # Obtenir la configuration
        config = self.config_panel.get_config()
        
        # Lancer le scraping dans un thread séparé
        thread = threading.Thread(
            target=self._scrape_thread,
            args=(url, config),
            daemon=True
        )
        thread.start()
    
    def _scrape_thread(self, url: str, config: dict):
        """Thread de scraping."""
        def progress_callback(message: str):
            self.root.after(0, lambda: self.progress_var.set(message))
        
        try:
            # Effectuer le scraping
            results = self.scraper.scrape(
                url=url,
                extract_text=config['extract_text'],
                extract_images=config['extract_images'],
                extract_structured=config['extract_structured'],
                download_images=config['download_images'],
                text_selector=config['text_selector'],
                image_selector=config['image_selector'],
                data_selector=config['data_selector'],
                progress_callback=progress_callback
            )
            
            # Sauvegarder dans la base de données
            if results.get('success'):
                self._save_to_database(results)
            
            # Afficher les résultats
            self.root.after(0, lambda: self._display_results(results))
            
        except Exception as e:
            error_msg = f"Erreur lors du scraping: {str(e)}"
            self.root.after(0, lambda: messagebox.showerror("Erreur", error_msg))
            if self.current_session_id:
                self.db_manager.update_session_status(
                    self.current_session_id,
                    'error',
                    0
                )
        finally:
            # Réactiver les boutons
            self.root.after(0, self._scraping_finished)
    
    def _save_to_database(self, results: dict):
        """Sauvegarde les résultats dans la base de données."""
        if not self.current_session_id:
            return
        
        items_count = 0
        
        # Sauvegarder le texte
        text_data = results.get('text', {})
        if 'all_text' in text_data:
            self.db_manager.add_text_data(
                self.current_session_id,
                text_data['all_text']
            )
            items_count += 1
        
        if 'paragraphs' in text_data:
            for para in text_data['paragraphs']:
                self.db_manager.add_text_data(
                    self.current_session_id,
                    para,
                    'p'
                )
                items_count += 1
        
        if 'selected' in text_data:
            for item in text_data['selected']:
                self.db_manager.add_text_data(
                    self.current_session_id,
                    item.get('text', ''),
                    item.get('selector')
                )
                items_count += 1
        
        # Sauvegarder les images
        images_data = results.get('images', {})
        images = images_data.get('all_images', []) or images_data.get('selected', [])
        for img in images:
            self.db_manager.add_image(
                self.current_session_id,
                img.get('url', ''),
                img.get('local_path'),
                img.get('alt_text')
            )
            items_count += 1
        
        # Sauvegarder les données structurées
        structured_data = results.get('structured_data', {})
        if 'tables' in structured_data:
            for table in structured_data['tables']:
                self.db_manager.add_structured_data(
                    self.current_session_id,
                    'table',
                    table
                )
                items_count += 1
        
        if 'lists' in structured_data:
            for list_item in structured_data['lists']:
                self.db_manager.add_structured_data(
                    self.current_session_id,
                    'list',
                    list_item
                )
                items_count += 1
        
        # Mettre à jour la session
        self.db_manager.update_session_status(
            self.current_session_id,
            'completed',
            items_count
        )
    
    def _display_results(self, results: dict):
        """Affiche les résultats dans la vue."""
        self.current_results = results
        self.results_view.display_results(results)
        self.progress_var.set("Scraping terminé!")
        self.save_button.config(state='normal')
    
    def _scraping_finished(self):
        """Appelé lorsque le scraping est terminé."""
        self.is_scraping = False
        self.start_button.config(state='normal')
        self.stop_button.config(state='disabled')
    
    def stop_scraping(self):
        """Arrête le scraping (pour l'instant, juste désactive le bouton)."""
        # Note: L'arrêt réel nécessiterait une gestion plus complexe
        self.is_scraping = False
        self.progress_var.set("Arrêté par l'utilisateur")
        if self.current_session_id:
            self.db_manager.update_session_status(
                self.current_session_id,
                'error',
                0
            )
        self._scraping_finished()
    
    def save_results(self):
        """Sauvegarde les résultats dans un fichier JSON."""
        if not self.current_results:
            messagebox.showwarning("Attention", "Aucun résultat à sauvegarder")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(self.current_results, f, indent=2, ensure_ascii=False)
                messagebox.showinfo("Succès", f"Résultats sauvegardés dans {filename}")
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde: {str(e)}")
    
    def view_history(self):
        """Affiche l'historique des sessions."""
        sessions = self.db_manager.get_all_sessions()
        
        # Créer une nouvelle fenêtre pour l'historique
        history_window = tk.Toplevel(self.root)
        history_window.title("Historique des sessions")
        history_window.geometry("800x500")
        
        # Frame pour la liste
        list_frame = ttk.Frame(history_window, padding=10)
        list_frame.pack(fill='both', expand=True)
        
        # Treeview pour afficher les sessions
        columns = ('ID', 'URL', 'Date', 'Statut', 'Éléments')
        tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        # Ajouter les sessions
        for session in sessions:
            tree.insert('', 'end', values=(
                session['id'],
                session['url'][:50] + '...' if len(session['url']) > 50 else session['url'],
                session['timestamp'][:19],
                session['status'],
                session['items_extracted']
            ))
        
        tree.pack(fill='both', expand=True)
        
        # Bouton pour voir les détails
        def view_details():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Attention", "Veuillez sélectionner une session")
                return
            
            item = tree.item(selection[0])
            session_id = item['values'][0]
            
            # Récupérer les données de la session
            session_data = self.db_manager.get_session_data(session_id)
            
            # Afficher dans une nouvelle fenêtre
            details_window = tk.Toplevel(history_window)
            details_window.title(f"Détails de la session {session_id}")
            details_window.geometry("800x600")
            
            details_view = ResultsView(details_window)
            details_view.pack(fill='both', expand=True)
            
            # Formater les données pour l'affichage
            formatted_results = {
                'url': session_data['session']['url'],
                'success': session_data['session']['status'] == 'completed',
                'text': {'selected': [{'text': item['content'], 'selector': item.get('selector')} 
                                     for item in session_data['text_data']]},
                'images': {'all_images': [{'url': img['url'], 'local_path': img.get('local_path'), 
                                          'alt_text': img.get('alt_text')} 
                                         for img in session_data['images']]},
                'structured_data': {'selected': [{'data': item.get('data', {}), 
                                                 'data_type': item['data_type']} 
                                                for item in session_data['structured_data']]}
            }
            
            details_view.display_results(formatted_results)
        
        button_frame = ttk.Frame(history_window, padding=10)
        button_frame.pack(fill='x')
        
        ttk.Button(button_frame, text="Voir les détails", command=view_details).pack(side='left')
        ttk.Button(button_frame, text="Fermer", command=history_window.destroy).pack(side='right')

