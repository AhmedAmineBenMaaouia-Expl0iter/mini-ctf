# Travailler sur le projet

Le suivi se fait dans Jira. Une user story correspond à une branche et à une pull request.

1. Passez le ticket en « En cours » dans Jira.
2. Créez une branche avec la clé Jira, depuis un `main` à jour :

   ```
   git switch main
   git pull
   git switch -c MCTF-12-inscription
   ```

3. Lancez les vérifications **avant chaque commit** :

   ```
   ruff check .
   python tools/validate_challenges.py
   pytest
   ```

4. Commencez chaque message de commit par la clé : `MCTF-12: ajouter le formulaire d'inscription`.
5. Poussez la branche, ouvrez une pull request vers `main`, demandez une relecture et passez le ticket en « Revue en cours ».
6. Après la fusion, passez le ticket à « Terminé(e) ».

Si un flag se trouve dans un commit non poussé, lancez `git reset --soft origin/main`, retirez-le et refaites le commit. S'il est déjà poussé, changez le flag et son empreinte.

## Votre adresse e-mail

Le dépôt est public et chaque commit affiche l'adresse de son auteur. Pour garder la vôtre privée, copiez l'adresse `noreply` de GitHub (Settings > Emails), puis :

```
git config user.email "VOTRE_ADRESSE_NOREPLY"
```

## Modifier la base de données

L'application crée les tables mais ne les modifie pas. Si un modèle change, supprimez `instance/mini_ctf.db` (avec Docker : `docker compose down -v`), puis relancez. Les comptes et scores locaux sont effacés.

## Definition of Done

- Les critères d'acceptation sont remplis.
- Le code est testé et la CI est verte.
- La pull request est relue par un autre membre puis fusionnée.
- Le ticket Jira est à jour.

## Modifier le backlog

Modifiez `docs/scrum/backlog.yml`, lancez `python tools/build_backlog.py`, puis reportez le changement dans Jira.
