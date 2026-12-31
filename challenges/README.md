# Ajouter un challenge

1. Copiez `_exemple/` vers `challenges/<nom-du-challenge>/` (minuscules, chiffres et tirets).
2. Choisissez un flag au format `CTF{...}` avec au moins 16 caractères imprévisibles entre les accolades.
3. Lancez `python tools/hash_flag.py` et copiez le résultat dans `flag_sha256`.
4. Mettez les fichiers du joueur dans le sous-dossier `files/`.
5. Lancez `python tools/validate_challenges.py`.
6. Lancez `flask import-challenges` pour le charger dans la plateforme.
7. Faites résoudre le challenge par un autre membre avant de fusionner.

## Ce dépôt est public

- Ne mettez jamais un flag en clair ni une solution dans un commit, une issue ou une pull request. Un commit supprimé reste visible dans l'historique.
- Gardez les flags et les solutions dans le dossier `private/`, ignoré par Git, et partagez-les en privé.
- La validation cherche les flags écrits en clair dans tout le dépôt, mais elle ne voit pas ceux qui sont encodés ou compressés.

## Règles de sécurité

- Un challenge web vulnérable tourne dans son propre conteneur, accessible seulement depuis `127.0.0.1`. Il n'utilise ni le fichier `.env` ni le volume `data` de la plateforme.
- Son flag vient de `private/web.env`, jamais de `docker-compose.yml` ni d'un `Dockerfile`. La CI n'a pas ce fichier : déclarez-le avec `required: false`.
- Un programme de reverse doit être inoffensif.
- Un fichier de forensics ne contient aucune donnée personnelle réelle.
