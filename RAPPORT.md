# Rapport de TP – CI/CD M1

Nom(s) :
Dépôt :

## Jour 1 – Contrôle des changements et premier pipeline

![Résultat des tests qui fonctionnent](image.png)

- Règles de protection choisies et justification :
![Règles de protection choisies](image-2.png)
(J'ai changé les règles entre temps pour pouvoir avancer sur les TP pour continuer le TP sans avoir besoin d'approbation)
- Preuve du refus de push direct (capture) :
![Preuve du refus du push direct sur main](image-1.png)
- Durée du pipeline avant / après cache :
![Preuves de la durée pipeline](image-3.png), le job prend 8s et le pip install prend 4s
![Preuve des passages sans cache](image-5.png)
![Preuve des passages avec cache](image-6.png)
- Cassage de tests : ![Là où ça a cassé pour la CI](image-4.png), il y a eu plusieurs secondes entre mon push et quand j'ai su que le test échouait, la durée est important parce que ça prend plus de temps quand il y a une erreur en terme de vérification.
![Merge impossible quand ça passe pas les tests](image-7.png)

- Difficultés rencontrées :

## Jour 2 – Build, versionnement et déploiement continu

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

## Jour 4 – DAST, non-régression, performance du pipeline
