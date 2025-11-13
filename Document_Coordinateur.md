# Projet de Web Scraping Python

## Table des matières
1. Résumé exécutif
2. Concept général
3. Architecture globale du système
4. Outils et technologies
5. Description détaillée des modules
6. Base de données et persistance
7. Interface graphique
8. Processus de scraping
9. Utilisation pas à pas
10. Stratégie de tests et validation
11. Perspectives d’évolution
12. Annexes

---

## 1. Résumé exécutif

### Contexte du projet
Ce projet a été développé dans le cadre du parcours de spécialisation en développement Python. L’objectif principal est de démontrer la capacité à concevoir une application complète qui englobe la collecte automatisée d’information sur le web, la gestion d’une interface utilisateur graphique et la persistance des données recueillies. L’application cible les sites publics ne fournissant pas d’API officielle et pour lesquels un scraping raisonné reste conforme aux conditions d’utilisation.

### Objectifs pédagogiques
- Consolider les fondamentaux Python (programmation orientée objet, modularisation, gestion des dépendances).
- Manipuler l’écosystème du scraping (requêtes HTTP, parsing HTML, téléchargement de médias, sérialisation des données).
- Apprendre à structurer une interface graphique riche avec `tkinter`, à gérer l’exécution asynchrone et à synchroniser le retour d’information vers l’utilisateur.
- Mettre en place une couche de persistance fiable grâce à SQLite afin de conserver l’historique des campagnes d’extraction.

### Objectifs fonctionnels
- Offrir une expérience utilisateur complète : configuration du scraping, suivi d’exécution, consultation des résultats et export.
- Supporter trois familles de données : texte, images et structures tabulaires/listes.
- Centraliser les historiques pour permettre des analyses comparatives ultérieures.
- Faciliter l’extension future (gestion d’authentification, scraping planifié, enrichissement fonctionnel).

---

## 2. Concept général

### Problématique adressée
Dans de nombreux scénarios pédagogiques ou professionnels, les données nécessaires à une analyse ne sont pas disponibles via une API. Les utilisateurs doivent alors envisager des collectes manuelles fastidieuses ou mettre en place des scripts ponctuels difficiles à maintenir. L’application répond à cette problématique en offrant un outil unifié, configurable et réutilisable.

### Approche de solution
- **Centralisation** : toutes les étapes d’un scraping simple sont regroupées dans une interface unique.
- **Factorisation** : la logique métier est découpée en modules dédiés afin de faciliter la maintenance et le test.
- **Traçabilité** : chaque campagne est enregistrée (URL, timestamp, volume de données, statut) pour documenter les opérations réalisées.
- **Extensibilité** : le code est structuré pour intégrer d’autres sources ou d’autres méthodes d’extraction (API, Selenium, Playwright, etc.).

### Bénéfices attendus
- Réduction du temps nécessaire pour récupérer des informations publiques.
- Diminution des risques d’erreur grâce à la validation des entrées utilisateur et aux contrôles automatiques.
- Capitalisation sur les extractions réalisées (données historisées et exportables facilement).
- Support pédagogique pour illustrer des notions de scraping responsable et de structuration logicielle.

---

## 3. Architecture globale du système

### Vue d’ensemble
L’architecture s’appuie sur quatre couches fonctionnelles :
1. **Présentation** (`gui`) : interaction utilisateur, affichage des résultats, gestion des formulaires.
2. **Orchestration métier** (`scraper`) : récupération des pages, parsing HTML, agrégation de données.
3. **Persistance** (`database`) : insertion, mise à jour et restitution des enregistrements dans SQLite.
4. **Services transverses** (`utils`) : validation d’URL, normalisation, hygiène des noms de fichiers.

Le diagramme d’architecture PlantUML ci-dessous précise les composants clés. Le fichier source est disponible dans `docs/diagrams/architecture.puml`.

```plantuml
@startuml
!include docs/diagrams/architecture.puml
@enduml
```

> **Compilation PlantUML** : `plantuml -tpng docs/diagrams/architecture.puml` génère une image haute résolution à intégrer au rapport Word.

### Flux de données
1. L’utilisateur introduit l’URL cible et sélectionne les options d’extraction.
2. `main.py` initialise `MainWindow` qui collecte ces paramètres et déclenche la méthode `scrape` de `WebScraper` dans un thread séparé.
3. `WebScraper` exécute la requête HTTP, parse le HTML via BeautifulSoup, extrait les données demandées et renvoie un dictionnaire consolidé.
4. Les résultats sont persistés dans SQLite via `DatabaseManager`, puis retransmis à la GUI pour affichage.
5. L’utilisateur peut sauvegarder les résultats en JSON ou relire une session antérieure grâce aux fonctionnalités d’historique.

---

## 4. Outils et technologies

### Stack logicielle
- **Python 3.12** : langage principal, standard de la formation.
- **Requests** : gestion des requêtes HTTP, suivi des redirections et du statut réseau.
- **BeautifulSoup4 + lxml** : parsing robuste, support des sélecteurs CSS, nettoyage du DOM.
- **Pillow** : traitement optionnel des images téléchargées (conversion, vérification simple).
- **tkinter (ttk)** : interface native, widgets modernes, theme-aware.
- **sqlite3** : base embarquée, faible empreinte mémoire, zéro configuration.
- **python-docx** (pour la remise officielle) : génération d’un document Word à partir des contenus Markdown.
- **PlantUML** : normalisation des diagrammes fournis (architecture, schéma BDD, séquence).

### Justification des choix
- La combinaison `requests`/`BeautifulSoup` constitue une référence pour les sites statiques tout en restant lisible pour les étudiants.
- `tkinter` permet une distribution simple sans dépendances externes lourdes.
- SQLite répond aux besoins de persistance locale sans serveur externe.
- PlantUML garantit des diagrammes reproductibles et versionnés, facilitant la revue par le coordinateur.

### Contraintes et recommandations techniques
- Vérifier la conformité légale et éthique des sites ciblés (consultation des politiques, respect de `robots.txt`).
- Veiller à l’espace disque disponible pour les téléchargements d’images et la base de données.
- Adapter les timeouts et l’User-Agent pour rester compatible avec les politiques anti-bots.
- Prévoir un environnement virtuel (`venv`) pour isoler les dépendances.

---

## 5. Description détaillée des modules

### 5.1 `main.py`
Ce fichier constitue le point d’entrée. Il instancie `tk.Tk()`, applique le titre et la géométrie par défaut, puis crée la fenêtre principale en initialisant `MainWindow`. La fonction `main()` garantit que l’interface ne se lance que lorsque le fichier est exécuté directement.

### 5.2 Module `scraper`
- **`web_scraper.py`** :
  - Implémente la classe `WebScraper` avec une configuration d’User-Agent réaliste et un timeout personnalisable.
  - `fetch_page` gère la normalisation de l’URL, la requête HTTP, les exceptions réseau et le parsing HTML.
  - Les méthodes `extract_text`, `extract_images`, `extract_structured_data` orchestrent l’extracteur spécialisé correspondant et renvoient des structures unifiées.
  - `scrape` centralise l’exécution de bout en bout, propose un `progress_callback` pour la GUI et consolide les résultats sous forme de dictionnaire.
- **`text_extractor.py`** :
  - Nettoie le DOM (suppression de scripts/styles) et produit différentes vues : texte complet, paragraphes, titres hiérarchisés, liens.
  - Supporte un sélecteur CSS optionnel pour restreindre la zone de collecte.
- **`image_extractor.py`** :
  - Résout les URLs relatives, récupère les attributs `alt`, `width`, `height` et propose le téléchargement local optionnel.
  - Nettoie les noms de fichiers via `sanitize_filename` et gère les collisions en suffixant les noms.
- **`data_parser.py`** :
  - Parcourt les tables HTML pour en déduire entêtes et lignes sous forme de dictionnaires.
  - Analyse les listes ordonnées/non ordonnées ainsi que les métadonnées (balises OpenGraph, méta description, keywords).

### 5.3 Module `database`
- **`db_manager.py`** :
  - Initialisation automatique du schéma (création des tables si inexistantes).
  - Méthodes CRUD complètes permettant de créer une session, l’actualiser (`update_session_status`) et ajouter chaque type de données.
  - Méthodes de restitution (`get_session_data`, `get_all_sessions`) renvoyant des structures prêtes à utiliser dans la GUI.
  - Utilisation de `json.dumps` et `json.loads` pour sérialiser/désérialiser les données complexes.

### 5.4 Module `gui`
- **`main_window.py`** : orchestrateur graphique ; gère la logique de thread pour éviter de bloquer l’interface, expose les boutons de contrôle, conserve le dernier résultat et permet la sauvegarde JSON.
- **`config_panel.py`** : zone de configuration, contenant des cases à cocher pour activer chaque extraction et quatre champs destinés aux sélecteurs CSS.
- **`results_view.py`** : composant central d’affichage ; propose cinq onglets (Résumé, Texte, Images, Données structurées, JSON brut) avec mise en forme lisible.

### 5.5 Module `utils`
- **`validators.py`** : fournit `is_valid_url`, `normalize_url` (ajout du schéma manquant) et `sanitize_filename` (hygiène pour le stockage d’images). Ces services sont réutilisables dans d’autres contextes.

---

## 6. Base de données et persistance

Le schéma SQLite est défini dans `database/db_manager.py` et illustré par le diagramme PlantUML suivant (`docs/diagrams/database_schema.puml`).

```plantuml
@startuml
!include docs/diagrams/database_schema.puml
@enduml
```

### Description des tables
- **scraping_sessions** : table maîtresse, identifie chaque campagne par un identifiant autoincrémenté, l’URL cible, la date ISO, le statut et le nombre total d’éléments enregistrés.
- **text_data** : stocke les paragraphes ou extraits textuels (contenu, sélecteur d’origine, horodatage).
- **images** : conserve les URLs d’origine, le chemin local éventuel et le texte alternatif.
- **structured_data** : archive les tableaux, listes ou métadonnées sous format JSON pour préserver la structure.

### Gestion transactionnelle
- Les insertions sont encapsulées dans des connexions courtes (`with` implicite via fermetures) afin d’éviter les verrous persistants.
- Chaque session est créée avant le scraping et mise à jour en fin de traitement (succès ou erreur).
- Les séries d’insertions (texte, images, données structurées) permettent de retrouver le contexte via `session_id`.

---

## 7. Interface graphique

### Organisation de la fenêtre principale
- **Zone de saisie** : champ URL et boutons de contrôle (« Démarrer », « Arrêter », « Sauvegarder les résultats », « Historique »).
- **Panneau latéral** : options d’extraction, téléchargements et sélecteurs CSS.
- **Zone centrale** : onglets de consultation dont le résumé quantifie les données extraites.
- **Barre de statut** : messages de progression en temps réel (récupération, extraction, finalisation).

### Fenêtre d’historique
Le bouton « Historique » ouvre une fenêtre `Toplevel` contenant un `Treeview` listant toutes les sessions. Une session sélectionnée peut être réaffichée dans un `ResultsView` secondaire permettant de reconsulter les résultats sans relancer une extraction.

### Captures d’écran recommandées
Les images seront intégrées dans le fichier Word final une fois générées. Les emplacements attendus sont listés dans l’annexe (voir section 12) et correspondent aux captures suivantes :
1. Vue d’ensemble de l’interface (`docs/images/interface_principale.png`).
2. Fenêtre d’historique (`docs/images/historique.png`).
3. Détails d’une session (`docs/images/details_session.png`).
4. Panneau de configuration en action (`docs/images/config_panel.png`).
5. Vue JSON avec scrolling (`docs/images/json_view.png`).

---

## 8. Processus de scraping

Le scénario opérationnel est décrit grâce au diagramme de séquence PlantUML `docs/diagrams/scraping_sequence.puml`.

```plantuml
@startuml
!include docs/diagrams/scraping_sequence.puml
@enduml
```

### Étapes majeures
1. L’utilisateur valide sa configuration ; `MainWindow` démarre un thread afin d’éviter tout blocage de l’interface.
2. `WebScraper` normalise l’URL, effectue la requête HTTP et gère les exceptions.
3. BeautifulSoup transforme la réponse en un DOM exploitable ; chaque extracteur spécialisé récupère les informations ciblées.
4. Les données sont persistées en base, les images éventuellement téléchargées sur disque.
5. Une fois le traitement terminé, la GUI est réactualisée et le bouton de sauvegarde est réactivé.

### Gestion des erreurs et journalisation
- Les exceptions réseau (`RequestException`, timeouts) sont interceptées et affichées dans la console tout en notifiant l’utilisateur.
- Le statut de session est positionné à `error` pour conserver une trace exploitable (diagnostic ultérieur).
- Les erreurs lors du téléchargement d’image sont capturées individuellement afin de ne pas interrompre la collecte globale.

---

## 9. Utilisation pas à pas

### Préparation de l’environnement
1. Créer un environnement virtuel : `python -m venv .venv` puis `.\.venv\Scripts\activate`.
2. Installer les dépendances : `pip install -r requirements.txt` (ajouter `--no-cache-dir` si la place disque est restreinte).
3. Pour générer les documents officiels : `pip install python-docx plantuml`.

### Lancement de l’application
- Exécuter `python main.py`.
- Vérifier que la fenêtre principale s’ouvre correctement ; en cas d’erreur `TclError`, vérifier la présence de Tk dans la distribution Python.

### Configuration d’un scraping
1. Renseigner l’URL (ex : `https://example.com/blog`).
2. Cocher les options souhaitées (texte, images, données structurées, téléchargement des images).
3. Utiliser les sélecteurs CSS pour cibler une zone précise :
   - Texte riche : `.article-body p`
   - Images d’une galerie : `div.gallery img`
   - Tableaux : `table.pricing`
4. Cliquer sur « Démarrer le scraping » ; suivre la progression dans la barre de statut.

### Exploitation des résultats
- Visualiser la synthèse dans l’onglet Résumé (compteurs, statut).
- Parcourir les paragraphes, titres, liens et images avec détails.
- Télécharger un export JSON via « Sauvegarder les résultats » pour archivage ou intégration dans un autre outil.
- Revisiter une session passée via la fenêtre Historique.

---

## 10. Stratégie de tests et validation

### Approche adoptée
- **Tests exploratoires** sur plusieurs sites statiques (blogs éducatifs, documentation technique) afin de valider la robustesse des sélecteurs et la tolérance aux variations HTML.
- **Tests de non-régression** manuels après chaque modification majeure (GUI, base de données, extracteurs).
- **Validation des dépendances** : vérification de la compatibilité des versions requises (`pip check`) et test des imports.

### Cas de test principaux
1. URL valide sans sélecteur personnalisé.
2. URL invalide ou champ vide (vérifier la gestion des erreurs et la prévention du lancement du thread).
3. Extraction avec téléchargement d’images (contrôle des noms de fichiers et des doublons).
4. Consultation d’une session depuis l’historique (vérifier la cohérence des données affichées).
5. Export JSON et réouverture du fichier (intégrité des données).

### Limites identifiées
- Absence de tests automatisés pour la GUI et les opérations de scraping (limitation temporelle du projet).
- Gestion incomplète des sites massivement dynamiques ou protégés (nécessiterait Selenium/Playwright).
- Le bouton « Arrêter » signale l’arrêt au niveau de l’interface mais ne met pas fin immédiatement à une requête HTTP déjà engagée.

---

## 11. Perspectives d’évolution

### Axes techniques
- Intégrer Selenium ou Playwright pour exécuter du JavaScript et capturer des contenus dynamiques.
- Ajouter un module de planification (tâches planifiées Windows ou cron) pour automatiser les séances de scraping.
- Mettre en place une gestion fine des robots : lecture automatique du fichier `robots.txt`, tempo configurables, identification par clé API si disponible.
- Introduire une couche d’abstraction pour supporter d’autres moteurs de persistance (PostgreSQL, MongoDB).
- Développer un système de plugin pour créer des profils d’extraction dédiés (e-commerce, actualités, veille scientifique).

### Axes fonctionnels
- Génération de rapports PDF avec graphiques statistiques sur les données collectées.
- Export additionnel (CSV/Excel) et intégration directe vers un tableau de bord BI.
- Prise en charge de l’authentification (formulaire, OAuth) pour accéder à des zones semi-publiques.
- Interface web basée sur Flask/FastAPI + React pour une utilisation multi-plateforme.

---

## 12. Annexes

### 12.1 Glossaire
- **Scraping** : procédé automatisé permettant d’extraire des données à partir de pages web.
- **BeautifulSoup** : bibliothèque Python facilitant la navigation dans un DOM HTML.
- **SQLite** : système de gestion de base de données relationnelle embarqué, stocké dans un fichier.
- **PlantUML** : langage déclaratif permettant de générer des diagrammes (architecture, séquence, classes, etc.).

### 12.2 Références techniques
- Documentation Requests : https://requests.readthedocs.io
- Documentation BeautifulSoup : https://www.crummy.com/software/BeautifulSoup/bs4/doc/
- Tkinter Reference : https://docs.python.org/3/library/tkinter.html
- PlantUML Reference : https://plantuml.com/fr/

### 12.3 Diagrammes PlantUML
Les fichiers sources sont fournis dans `docs/diagrams/`. Pour générer les images PNG :
```bash
plantuml -tpng docs/diagrams/architecture.puml
plantuml -tpng docs/diagrams/database_schema.puml
plantuml -tpng docs/diagrams/scraping_sequence.puml
```

Ces images peuvent ensuite être insérées dans le document Word final pour illustrer les sections correspondantes.

### 12.4 Emplacements des captures d’écran
| Capture | Description | Fichier attendu |
|---------|-------------|-----------------|
| Interface principale | Vue globale de la fenêtre `MainWindow`. | `docs/images/interface_principale.png` |
| Historique | Liste des sessions et fenêtre de détails. | `docs/images/historique.png` |
| Résultats détaillés | Onglet JSON affiché dans `ResultsView`. | `docs/images/json_view.png` |
| Panneau de configuration | Focus sur les options et sélecteurs CSS. | `docs/images/config_panel.png` |
| Galerie d’images | Exemple d’images téléchargées. | `docs/images/details_session.png` |

> Les captures doivent être réalisées sur la version finale de l’application avec des données réelles afin d’illustrer fidèlement le parcours utilisateur.
