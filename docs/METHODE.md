# Méthode : SDD puis TDD

- **SDD** (*spec-driven development*) : on écrit et on valide la spécification avant le code. Elle fait foi.
- **TDD** (*test-driven development*) : on écrit un test qui échoue, puis le code qui le fait passer.

Le SDD évite de construire la mauvaise chose. Le TDD évite de mal la construire.

> Dans ce projet, « SDD » désigne toujours la méthode. Les *SEPA Direct Debit* s'appellent « prélèvements SEPA ».

## 1. Les étapes d'un lot

Une étape ne commence que si la condition de la précédente est remplie.

| Étape | Ce qu'on produit | Condition de passage |
| --- | --- | --- |
| 1. Spécifier | `docs/specs/<lot>.md`, sur le [modèle](modeles/SPECIFICATION.md) | Chaque règle a un numéro, une source et au moins un exemple chiffré. Aucune question ouverte |
| 2. Valider | Accord du responsable du projet | Spécification fusionnée dans `main`, **sans code** |
| 3. Concevoir | Formats, tables, interfaces, ADR | Chaque règle est rattachée à un composant |
| 4. Tester d'abord | Scénarios Gherkin et tests unitaires | Les tests échouent, et pour la bonne raison |
| 5. Coder | Le code minimal | Tous les tests passent |
| 6. Nettoyer | Code plus lisible, même résultat | Tous les tests passent encore, normes respectées |
| 7. Prouver | Pannes provoquées, traçabilité, rapport de lot | Chaque règle a un test ; chaque panne provoquée est détectée |
| 8. Livrer | Version étiquetée | CI verte, recette passée, production approuvée |

Les étapes 4 à 6 se répètent règle par règle, pas une seule fois pour tout le lot.

## 2. Règles de conduite

1. **Pas de code sans règle.** Un comportement absent de la spécification n'est pas codé.
2. **Pas de règle sans source** : texte officiel, norme, ou décision du projet signalée comme telle.
3. **Pas de règle sans test.** La matrice de traçabilité le contrôle dans la CI.
4. **La spécification est dans le dépôt**, avec le code et la même relecture.
5. **Un besoin qui change** modifie d'abord la spécification, puis les tests, puis le code. Jamais l'inverse.
6. **Une anomalie** commence par un test qui la reproduit. Si la spécification était muette ou fausse, on la corrige aussi.
7. **Un numéro de règle n'est jamais réutilisé.** Une règle abandonnée reste, marquée « retirée ».

## 3. Tests attendus

| Niveau | Outil | Ce qu'il vérifie |
| --- | --- | --- |
| Sous-programme | Tests unitaires COBOL | Chaque règle, à ses limites exactes |
| Métier | Gherkin (behave) | Les exemples de la spécification, mot pour mot |
| Propriétés | Hypothesis | Ce qui doit rester vrai sur des données au hasard |
| Pannes | pytest | Fichier absent, tronqué ou en double, arrêt en cours de route |
| Entre périmètres | Tests de contrat | Le format émis par l'un est lu à l'identique par l'autre |

Propriétés vérifiées dans tous les périmètres qui touchent à l'argent :

- le total des débits égale celui des crédits, chaque jour ;
- le solde d'un compte égale la somme de ses écritures ;
- rejouer un traitement ne passe jamais une écriture deux fois ;
- rien n'est perdu : tout ce qui entre est imputé, rejeté ou en attente.

## 4. Ce que la méthode ne garantit pas

Une spécification peut être fausse et des tests peuvent oublier un cas. La méthode rend l'erreur plus rare et plus facile à localiser. Elle ne supprime pas la relecture.
