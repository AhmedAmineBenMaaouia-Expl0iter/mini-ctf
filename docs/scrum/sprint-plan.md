# Planification des sprints

> Fichier généré depuis [backlog.yml](backlog.yml) par `python tools/build_backlog.py`.

| Sprint | Dates | User stories | Points prévus |
|---|---|---|---|
| Sprint 1 | 31/12/2026 – 01/01/2027 | US01, US02, US03, US04, US05 | 17 |
| Sprint 2 | 02/01/2027 – 03/01/2027 | US06, US07, US08, US09, US10, US11 | 24 |
| Sprint 3 | 04/01/2027 | US12, US13, US14, US15, US16, US17 | 15 |

Validation finale : mardi 05/01/2027.

## Charge par personne

| Personne | Points | Heures |
|---|---|---|
| Ahmed | 21 | 22,5 h |
| Hiba | 17 | 21 h |
| Sadok | 18 | 19,5 h |

## Sprint 1

**Sprint Goal :** Un joueur peut créer un compte, se connecter et consulter les challenges.

| ID PBI | Tâche | Sous-tâche | Estimation en heures | Complexité | Responsable |
|---|---|---|---|---|---|
| US01 | Inscription | Créer le modèle User | 1 h | 3 | Hiba |
|  |  | Créer le formulaire et la route d'inscription | 2 h |  |  |
|  |  | Tester les cas valide, doublon et mot de passe trop court | 1 h |  |  |
| US02 | Connexion et déconnexion | Configurer Flask-Login | 1 h | 3 | Hiba |
|  |  | Créer les routes et la page de connexion | 1,5 h |  |  |
|  |  | Tester la session et les pages protégées | 1 h |  |  |
| US03 | Charger les challenges depuis les fichiers | Créer le modèle Challenge | 1 h | 5 | Ahmed |
|  |  | Écrire la commande d'import | 2,5 h |  |  |
|  |  | Tester l'import, la mise à jour et les erreurs | 1,5 h |  |  |
| US04 | Liste des challenges | Créer la route de la liste | 1 h | 3 | Sadok |
|  |  | Créer la page groupée par catégorie | 1,5 h |  |  |
|  |  | Tester l'affichage et la catégorie vide | 1 h |  |  |
| US05 | Page d'un challenge | Créer la route et la page de détail | 1,5 h | 3 | Sadok |
|  |  | Créer le téléchargement sécurisé | 1,5 h |  |  |
|  |  | Tester le téléchargement et la page 404 | 1 h |  |  |

## Sprint 2

**Sprint Goal :** Un joueur peut résoudre un challenge de chaque catégorie et gagner des points.

| ID PBI | Tâche | Sous-tâche | Estimation en heures | Complexité | Responsable |
|---|---|---|---|---|---|
| US06 | Soumettre un flag | Créer le modèle Submission | 1 h | 5 | Ahmed |
|  |  | Créer la vérification par empreinte SHA-256 | 2 h |  |  |
|  |  | Marquer les challenges résolus | 1 h |  |  |
|  |  | Tester les flags correct, incorrect et répété | 1,5 h |  |  |
| US07 | Classement | Écrire le calcul des scores | 1,5 h | 3 | Hiba |
|  |  | Créer la page du classement | 1 h |  |  |
|  |  | Tester le tri et les égalités | 1 h |  |  |
| US08 | Challenge Crypto | Concevoir le chiffrement et générer le fichier | 2 h | 3 | Hiba |
|  |  | Écrire challenge.yml | 0,5 h |  |  |
|  |  | Faire tester par un autre membre | 1 h |  |  |
| US09 | Challenge Web | Créer l'application vulnérable | 3 h | 5 | Ahmed |
|  |  | L'isoler dans son propre conteneur | 1,5 h |  |  |
|  |  | Écrire challenge.yml et faire tester | 1 h |  |  |
| US10 | Challenge Forensics | Préparer le fichier à analyser | 2 h | 3 | Sadok |
|  |  | Écrire challenge.yml | 0,5 h |  |  |
|  |  | Faire tester par un autre membre | 1 h |  |  |
| US11 | Challenge Reverse | Écrire et compiler le programme | 3 h | 5 | Sadok |
|  |  | Vérifier que le flag n'est pas visible | 0,5 h |  |  |
|  |  | Écrire challenge.yml et faire tester | 1,5 h |  |  |

## Sprint 3

**Sprint Goal :** La plateforme est sécurisée, administrable et prête pour la démonstration.

| ID PBI | Tâche | Sous-tâche | Estimation en heures | Complexité | Responsable |
|---|---|---|---|---|---|
| US12 | Limiter les tentatives | Créer la limite de tentatives | 1,5 h | 3 | Ahmed |
|  |  | L'appliquer aux flags et à la connexion | 0,5 h |  |  |
|  |  | Tester la limite | 1 h |  |  |
| US13 | Administrer les challenges | Ajouter le rôle administrateur | 1 h | 3 | Ahmed |
|  |  | Créer la page d'administration | 1,5 h |  |  |
|  |  | Tester les droits d'accès | 1 h |  |  |
| US14 | Profil et progression | Créer la page de profil | 1,5 h | 2 | Hiba |
|  |  | Tester le contenu et l'accès | 0,5 h |  |  |
| US15 | Indices | Afficher l'indice à la demande | 1 h | 2 | Sadok |
|  |  | Tester avec et sans indice | 0,5 h |  |  |
| US16 | Démarrage avec Docker | Compléter docker-compose.yml | 1 h | 2 | Sadok |
|  |  | Tester sur un second ordinateur | 1 h |  |  |
| US17 | Présentation et démonstration | Rassembler les captures et les graphiques | 1 h | 3 | Hiba |
|  |  | Rédiger les diapositives | 2,5 h |  |  |
|  |  | Répéter la démonstration à trois | 1 h |  |  |
