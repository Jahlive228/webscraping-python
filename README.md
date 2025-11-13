# Application de Web Scraping en Python

Application générique de web scraping avec interface graphique permettant d'extraire du texte, des images et des données structurées de n'importe quel site web, avec stockage des résultats dans une base de données SQLite.

## Fonctionnalités

- **Interface graphique intuitive** : Interface utilisateur conviviale avec tkinter
- **Extraction de texte** : Extraction de tout le texte, paragraphes, titres et liens
- **Extraction d'images** : Détection et téléchargement optionnel des images
- **Données structurées** : Extraction de tableaux, listes et métadonnées
- **Sélecteurs CSS personnalisés** : Possibilité de cibler des éléments spécifiques
- **Base de données SQLite** : Stockage automatique de tous les résultats
- **Historique** : Consultation de l'historique des sessions de scraping
- **Export JSON** : Sauvegarde des résultats au format JSON

## Installation

### Prérequis

- Python 3.7 ou supérieur
- pip (gestionnaire de paquets Python)

### Étapes d'installation

1. Clonez ou téléchargez ce projet dans un répertoire de votre choix.

2. Installez les dépendances nécessaires :

```bash
pip install -r requirements.txt
```

Les dépendances incluent :
- `beautifulsoup4` : Parsing HTML/XML
- `requests` : Requêtes HTTP
- `lxml` : Parser XML/HTML rapide
- `Pillow` : Traitement d'images

## Utilisation

### Lancement de l'application

Pour lancer l'application, exécutez :

```bash
python main.py
```

### Utilisation de l'interface

1. **Entrer l'URL** : Saisissez l'URL du site web à scraper dans le champ prévu à cet effet.

2. **Configurer les options** :
   - Cochez les types de données à extraire (texte, images, données structurées)
   - Activez le téléchargement des images si souhaité
   - Optionnellement, spécifiez des sélecteurs CSS pour cibler des éléments précis

3. **Démarrer le scraping** : Cliquez sur le bouton "Démarrer le scraping" ou appuyez sur Entrée.

4. **Consulter les résultats** : Les résultats s'affichent dans les onglets :
   - **Résumé** : Vue d'ensemble des éléments extraits
   - **Texte** : Contenu texte extrait
   - **Images** : Liste des images trouvées
   - **Données structurées** : Tableaux, listes et métadonnées
   - **JSON** : Résultats complets au format JSON

5. **Sauvegarder** : Utilisez le bouton "Sauvegarder les résultats" pour exporter en JSON.

6. **Historique** : Consultez l'historique de toutes vos sessions de scraping.

## Structure du projet

```
WebScraping/
├── main.py                 # Point d'entrée de l'application
├── scraper/
│   ├── __init__.py
│   ├── web_scraper.py     # Classe principale de scraping
│   ├── text_extractor.py  # Extraction de texte
│   ├── image_extractor.py # Extraction d'images
│   └── data_parser.py     # Parsing de données structurées
├── database/
│   ├── __init__.py
│   └── db_manager.py      # Gestion de la base de données
├── gui/
│   ├── __init__.py
│   ├── main_window.py     # Fenêtre principale
│   ├── config_panel.py    # Panneau de configuration
│   └── results_view.py    # Affichage des résultats
├── utils/
│   ├── __init__.py
│   └── validators.py      # Validation d'URLs, etc.
├── requirements.txt
├── README.md
└── data/
    ├── scraped_data.db    # Base de données SQLite
    └── images/            # Images téléchargées (si activé)
```

## Exemples de sélecteurs CSS

- `p` : Tous les paragraphes
- `.class-name` : Éléments avec la classe "class-name"
- `#id-name` : Élément avec l'ID "id-name"
- `div.content` : Divs avec la classe "content"
- `article > h2` : Titres h2 directement dans des articles
- `ul li` : Tous les éléments de liste

## Base de données

L'application utilise SQLite pour stocker automatiquement tous les résultats. La base de données se trouve dans `data/scraped_data.db` et contient :

- **scraping_sessions** : Historique des sessions
- **text_data** : Données texte extraites
- **images** : Informations sur les images
- **structured_data** : Données structurées en JSON

## Notes importantes

- Respectez les conditions d'utilisation des sites web que vous scrapez
- Certains sites peuvent bloquer les requêtes automatisées
- Pour les sites JavaScript dynamiques, l'utilisation de Selenium peut être nécessaire (non inclus dans cette version)
- Les images téléchargées sont stockées dans `data/images/`

## Limitations

- Ne gère pas les sites nécessitant une authentification
- Ne gère pas les sites avec beaucoup de JavaScript dynamique (Selenium requis)
- Ne respecte pas automatiquement robots.txt (à implémenter si nécessaire)

## Développement futur

Améliorations possibles :
- Support de Selenium pour les sites JavaScript
- Respect automatique de robots.txt
- Authentification pour sites protégés
- Export en CSV/Excel
- Support de plusieurs URLs simultanées
- Interface web en plus de l'interface graphique

## Licence

Ce projet est fourni à des fins éducatives.

## Auteur

Par [Jah Live KOUMONDJI Komlan](https://github.com/jahlive228)
Application développée pour l'apprentissage du web scraping en Python.

