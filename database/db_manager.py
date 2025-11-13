"""Gestionnaire de base de données SQLite."""

import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Optional, Any


class DatabaseManager:
    """Gestionnaire de base de données pour le stockage des données scrapées."""
    
    def __init__(self, db_path: str = "data/scraped_data.db"):
        """
        Initialise le gestionnaire de base de données.
        
        Args:
            db_path: Chemin vers le fichier de base de données
        """
        self.db_path = db_path
        # Créer le dossier data s'il n'existe pas
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.init_database()
    
    def get_connection(self) -> sqlite3.Connection:
        """Obtient une connexion à la base de données."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialise les tables de la base de données."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Table des sessions de scraping
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS scraping_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                status TEXT NOT NULL,
                items_extracted INTEGER DEFAULT 0
            )
        """)
        
        # Table des données texte
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS text_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                selector TEXT,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES scraping_sessions(id)
            )
        """)
        
        # Table des images
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                url TEXT NOT NULL,
                local_path TEXT,
                alt_text TEXT,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES scraping_sessions(id)
            )
        """)
        
        # Table des données structurées
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS structured_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                data_type TEXT NOT NULL,
                data_json TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES scraping_sessions(id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def create_session(self, url: str) -> int:
        """
        Crée une nouvelle session de scraping.
        
        Args:
            url: L'URL à scraper
            
        Returns:
            L'ID de la session créée
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        cursor.execute("""
            INSERT INTO scraping_sessions (url, timestamp, status, items_extracted)
            VALUES (?, ?, ?, ?)
        """, (url, timestamp, 'in_progress', 0))
        
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return session_id
    
    def update_session_status(self, session_id: int, status: str, items_extracted: int = 0):
        """
        Met à jour le statut d'une session.
        
        Args:
            session_id: L'ID de la session
            status: Le nouveau statut ('in_progress', 'completed', 'error')
            items_extracted: Nombre d'éléments extraits
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE scraping_sessions
            SET status = ?, items_extracted = ?
            WHERE id = ?
        """, (status, items_extracted, session_id))
        
        conn.commit()
        conn.close()
    
    def add_text_data(self, session_id: int, content: str, selector: Optional[str] = None) -> int:
        """
        Ajoute des données texte à la base de données.
        
        Args:
            session_id: L'ID de la session
            content: Le contenu texte
            selector: Le sélecteur CSS utilisé (optionnel)
            
        Returns:
            L'ID de l'enregistrement créé
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        cursor.execute("""
            INSERT INTO text_data (session_id, content, selector, timestamp)
            VALUES (?, ?, ?, ?)
        """, (session_id, content, selector, timestamp))
        
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return record_id
    
    def add_image(self, session_id: int, url: str, local_path: Optional[str] = None, 
                  alt_text: Optional[str] = None) -> int:
        """
        Ajoute une image à la base de données.
        
        Args:
            session_id: L'ID de la session
            url: L'URL de l'image
            local_path: Le chemin local du fichier téléchargé (optionnel)
            alt_text: Le texte alternatif de l'image (optionnel)
            
        Returns:
            L'ID de l'enregistrement créé
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        cursor.execute("""
            INSERT INTO images (session_id, url, local_path, alt_text, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (session_id, url, local_path, alt_text, timestamp))
        
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return record_id
    
    def add_structured_data(self, session_id: int, data_type: str, data: Any) -> int:
        """
        Ajoute des données structurées à la base de données.
        
        Args:
            session_id: L'ID de la session
            data_type: Le type de données ('table', 'list', 'custom', etc.)
            data: Les données à stocker (sera sérialisé en JSON)
            
        Returns:
            L'ID de l'enregistrement créé
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        data_json = json.dumps(data, ensure_ascii=False)
        
        cursor.execute("""
            INSERT INTO structured_data (session_id, data_type, data_json, timestamp)
            VALUES (?, ?, ?, ?)
        """, (session_id, data_type, data_json, timestamp))
        
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return record_id
    
    def get_session_data(self, session_id: int) -> Dict[str, Any]:
        """
        Récupère toutes les données d'une session.
        
        Args:
            session_id: L'ID de la session
            
        Returns:
            Un dictionnaire contenant toutes les données de la session
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Récupérer la session
        cursor.execute("SELECT * FROM scraping_sessions WHERE id = ?", (session_id,))
        session = cursor.fetchone()
        
        if not session:
            conn.close()
            return {}
        
        # Récupérer les données texte
        cursor.execute("SELECT * FROM text_data WHERE session_id = ?", (session_id,))
        text_data = [dict(row) for row in cursor.fetchall()]
        
        # Récupérer les images
        cursor.execute("SELECT * FROM images WHERE session_id = ?", (session_id,))
        images = [dict(row) for row in cursor.fetchall()]
        
        # Récupérer les données structurées
        cursor.execute("SELECT * FROM structured_data WHERE session_id = ?", (session_id,))
        structured_data = [dict(row) for row in cursor.fetchall()]
        
        # Désérialiser les données JSON
        for item in structured_data:
            item['data'] = json.loads(item['data_json'])
        
        conn.close()
        
        return {
            'session': dict(session),
            'text_data': text_data,
            'images': images,
            'structured_data': structured_data
        }
    
    def get_all_sessions(self) -> List[Dict[str, Any]]:
        """
        Récupère toutes les sessions de scraping.
        
        Returns:
            Liste de toutes les sessions
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM scraping_sessions ORDER BY timestamp DESC")
        sessions = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return sessions

