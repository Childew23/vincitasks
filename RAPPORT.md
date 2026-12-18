# Rapport de TP – CI/CD M1

Nom(s) : KHUTH Childéric
Dépôt : https://github.com/Childew23/vincitasks/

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

- Étape 1 :
On créé un dockerfile multistage
![Dockerfile multistage](image-9.png)

- Étape 2 :
On vérifie si l'image a bien été build et on le lance
![L'image a bien été build](image-10.png)

On vérifie si l'image a bien été build correctement en checkant avec health et en regardant si l'utilisateur est non root 
![Test en local de l'application le résultat attendu est correct](image-8.png)

Différence de taille entre l'image slim et l'image complète :
![Version slim](image-11.png)
![Version complète](image-12.png)
On constate que l'image slim est plus légère et elle prend moins de temps à build

Étape 3 :
![cd.yml](image-16.png)

Étape 4 :
![Preuve du package](image-13.png)
![Preuve de la réussite du CD](image-14.png)
![Preuve du sha pour la version du CD](image-15.png)

Étape 5:
![Différents environnements](image-17.png)

Étape 6:
![Nouvelle version CD](image-18.png)


Étape 7:
![CI-CD](image-19.png)
![Déploiement recette et production](image-20.png)
![Demande d'approuvement pour la production](image-21.png)
![Déploiement en production](image-22.png)

Étape 8 :
C'est un incrément mineur car le fonctionnement ne change pas et qu'on ajoute juste le champ priorité.

![GitHub Release](image-23.png)

À 23h14 je souhaite faire un rollback sur la version 1.0.0 car je constate un soucis avec la version 1.1.0, elle se finit à 23h14. Le temps de restauration a pris 22 secondes. Pour raccourcir le temps on peut supprimer les étapes inutiles dans les jobs de déploiments et utiliser un cache de registre persistant pour que ça soit plus rapide.
![Durée du rollback](image-25.png)
![Smoke test](image-24.png)

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

| Fichier et ligne | Règle gitleaks | Vrai secret ou faux positif ? | Justification |
| :---: | :---: | :---: | :---: |
| app/config.py:10 | generic-api-key | Vrai secret | La constante STORAGE_SECRET_ACCESS_KEY est contenue en dure |
| app/config.py:8 | generic-api-key | Vrai secret | La constante STORAGE_SECRET_ACCESS_KEY est contenue en dure |

Les deux outils ne trouvent pas les mêmes choses bandit trouvent plus de choses. Gitleaks analyse le texte brut là où Bandit est un outil SAST

- Quoi faire en premier et dans quel ordre ?

Tant que la clé est active, un attaquant qui a déjà aspiré le dépôt peut l'exploiter, même si le fichier est corrigé dans Git.

On génère une nouvelle clé et on révoque l'ancienne clé. On fait en sorte de charger les secret uniquement via des variables d'environnement. On nettoie l'historique et on met en place des contrôles pre commit pour pas qu'on remette des clés ou des secrets en dur.

- Qui prévenir ?

Il faut contacter l'équipe DevOps, la RSSI, le Lead Dev, la CNIL car c'est les plus concernés en cas de fuite de secrets

- Comment vérifier qu'aucun usage frauduleux n'a eu lieu ?

L'investigation doit commencer du premier commit contenant le secret jusqu'à la confirmation de sa révocation. Il faut analyser les logs GitHub et sur le site s'il n'y a pas d'anomalie mais rien ne nous dit que c'est pas déjà trop tard.

- Faut il réécrire l'historique Git ?

Oui, il le faut car dans les commits contiennent les secrets

![Les tests passent toujours](image-26.png)

Les tests ne passent pas, car il regarde tout l'historique des commits et qu'on a push plusieurs fois en dur avant dans l'historique git.

![SAST Python Bandit](image-34.png)
![SCA pip audit](image-35.png)
![Image Scan & SBOM](image-36.png)
![Image Scan & SBOM 2](image-37.png)

![Leak detected](image-27.png)

![tests qui échouent](image-28.png)

![tests qui échouent 2](image-29.png)

![tests qui échouent 3](image-30.png)

![Dependabot](image-33.png)

## Jour 4 – DAST, non-régression, performance du pipeline
