# Livrer une version

Une version part de `main`, passe la recette, puis attend une approbation. C'est la même archive du début à la fin.

```
main ──étiquette vX.Y.Z──▶ construire ──▶ recette ──▶ approbation ──▶ version publiée
                            (archive)     (même archive)              (même archive)
```

## Ce qui est livré

`banque-demo-X.Y.Z.tar.gz` : les sources COBOL, les copies, le SQL, les JCL, les outils, les tests et les documents. Un fichier `.sha256` donne son empreinte.

Aucun programme compilé et aucune image Docker ne sont publiés : un programme compilé dépend du compilateur et de Db2, et une image contiendrait Db2, qui a sa propre licence.

## Étapes

1. Dans une PR `chore(release): X.Y.Z` :
   - `CHANGELOG.md` : passer « Non publié » en `[X.Y.Z] - AAAA-MM-JJ` ;
   - `W-VERSION` dans chaque programme principal `PG` : `0X.0Y.0Z`, par exemple `00.02.00` pour 0.2.0. Des tests citent aussi cette valeur ;
   - contrôler : `python tools/livraison.py X.Y.Z`.
2. Lancer `tools\visualcobol.ps1` sur le poste : Visual COBOL n'est pas dans la recette automatique.
3. Fusionner quand la CI est verte, puis poser l'étiquette sur ce commit de `main` :

   ```
   git tag -a vX.Y.Z -m "Banque démo X.Y.Z"
   git push origin vX.Y.Z
   ```

4. `release.yml` construit l'archive et lance la recette : tous les tests, Db2 compris, à partir de l'archive.
5. Le responsable du projet approuve la production sur GitHub. La version est publiée.

Une étiquette publiée n'est jamais déplacée ni supprimée. Une erreur se corrige par une nouvelle version.

## Réglages du dépôt GitHub

À faire une fois, dans *Settings*, par le responsable du projet :

- *Environments*, `recette` : déploiement limité aux étiquettes `v*`, sans approbation.
- *Environments*, `production` : déploiement limité aux étiquettes `v*`, *Required reviewers* avec le responsable du projet. Sans approbateur, la livraison s'arrête dès sa première étape.
- *Rules*, un *ruleset* sur les étiquettes `v*` : interdire la création, la modification et la suppression, sauf au responsable du projet.
