# Rapport de TP – CI/CD M1

Nom(s) : KHUTH Childéric
Dépôt : https://github.com/Childew23/vincitasks/

## Jour 1 – Contrôle des changements et premier pipeline

![Résultat des tests qui fonctionnent](screens/image.png)

- Règles de protection choisies et justification :
![Règles de protection choisies](screens/image-2.png)
- Preuve du refus de push direct (capture) :
![Preuve du refus du push direct sur main](screens/image-1.png)
- Durée du pipeline avant / après cache :
![Preuves de la durée pipeline](screens/image-3.png), le job prend 8s et le pip install prend 4s
![Preuve des passages sans cache](screens/image-5.png)
![Preuve des passages avec cache](screens/image-6.png)
- Cassage de tests : ![Là où ça a cassé pour la CI](screens/image-4.png), il y a eu plusieurs secondes entre mon push et quand j'ai su que le test échouait, la durée est important parce que ça prend plus de temps quand il y a une erreur en terme de vérification.
- Merge impossible quand ça passe pas les tests :
![Merge impossible quand ça passe pas les tests](screens/image-7.png)

- Difficultés rencontrées :

## Jour 2 – Build, versionnement et déploiement continu

- Étape 1 :
On créé un dockerfile multistage
![Dockerfile multistage](screens/image-9.png)

- Étape 2 :
On vérifie si l'image a bien été build et on le lance
![L'image a bien été build](screens/image-39.png)

On vérifie si l'image a bien été build correctement en checkant avec health et en regardant si l'utilisateur est non root 
![Test en local de l'application le résultat attendu est correct](screens/image-8.png)

Différence de taille entre l'image slim et l'image complète :
![Version slim](screens/image-11.png)
![Version complète](screens/image-12.png)
On constate que l'image slim est plus légère et elle prend moins de temps à build

Étape 3 :
- CD.yml
![cd.yml](screens/image-16.png)

Étape 4 :
- Preuve du package :
![Preuve du package](screens/image-13.png)
- Preuve de la réussite du CD :
![Preuve de la réussite du CD](screens/image-14.png)
- Preuve du sha pour la version du CD :
![Preuve du sha pour la version du CD](screens/image-15.png)

Étape 5:
- Les différents environnements :
![Différents environnements](screens/image-17.png)

Étape 6:
- Nouvelle version du CD :
![Nouvelle version CD](screens/image-18.png)


Étape 7:
- CI/CD :
![CI-CD](screens/image-19.png)
- Déploiement recette et production :
![Déploiement recette et production](screens/image-20.png)
- Demande d'approuvement pour la production :
![Demande d'approuvement pour la production](screens/image-21.png)
- Déploiement en production :
![Déploiement en production](screens/image-22.png)

Étape 8 :
C'est un incrément mineur car le fonctionnement ne change pas et qu'on ajoute juste le champ priorité.

- GitHub Release :
![GitHub Release](screens/image-23.png)

À 23h14 je souhaite faire un rollback sur la version 1.0.0 car je constate un soucis avec la version 1.1.0, elle se finit à 23h14. Le temps de restauration a pris 22 secondes. Pour raccourcir le temps on peut supprimer les étapes inutiles dans les jobs de déploiments et utiliser un cache de registre persistant pour que ça soit plus rapide.

- Durée du rollback :
![Durée du rollback](screens/image-38.png)

- Smoke test :
![Smoke test](screens/image-24.png)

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

- Les tests passent toujours
![Les tests passent toujours](screens/image-26.png)

Les tests ne passent pas, car il regarde tout l'historique des commits et qu'on a push plusieurs fois en dur avant dans l'historique git.

- SAST Bandit :
![SAST Python Bandit](screens/image-34.png)

- SCA pip audit :
![SCA pip audit](screens/image-35.png)

- Image Scan & SBOM :
![Image Scan & SBOM](screens/image-36.png)
![Image Scan & SBOM 2](screens/image-37.png)

- Leak détecté dans le dépôt :
![Leak detected](screens/image-27.png)

- Tests qui échouent :
![tests qui échouent](screens/image-28.png)

![tests qui échouent 2](screens/image-29.png)

![tests qui échouent 3](screens/image-30.png)

- Dépendabot :
![Dependabot](screens/image-33.png)

## Matrice de conformité PSSI (Annexe A)

| Règle | Contrôle automatisé | Où dans le pipeline | Preuve produite | Limite ou risque résiduel |
| :---: | :---: | :---: | :---: | :---: |
| **R1** *(Aucun secret dans le code ou l'historique ; révocation < 24h)* | Scan des secrets sur tout l'historique Git avec **Gitleaks** (`gitleaks/gitleaks-action@v2`, `fetch-depth: 0`) | Workflow `Security` → job `secrets` (`Secrets (gitleaks)`), status check bloquant sur `main` | Logs du job `secrets` en vert + blocage automatique de toute PR contenant un secret détecté | Ne garantit pas à lui seul la révocation humaine sous 24h si un secret a déjà été poussé avant détection ; un hook `pre-commit` local réduirait l'exposition en amont. |
| **R2** *(Revue par un pair et approbation tracée avant déploiement)* | Règles de protection de branche (*Branch protection / Rulesets*) sur `main` (PR obligatoire + approbations requises + status checks) | Paramètres du dépôt GitHub (`Settings > Rules / Branches` sur `main`) | Historique des Pull Requests mergées avec validations tracées et journaux d'audit GitHub | Sur un dépôt individuel ou avec droits administrateur, un administrateur peut outrepasser la règle (*bypass*) si l'option n'est pas verrouillée. |
| **R3** *(Aucune vulnérabilité HIGH/CRITICAL avec correctif en production)* | Audit des dépendances Python via **pip-audit** + scan système de fichiers et image Docker via **Trivy** (`severity: HIGH,CRITICAL`, `ignore-unfixed: true`, `exit-code: "1"`) | Workflow `Security` → jobs `sca` (`SCA (pip-audit & Trivy FS)`) et `image` (`Image Scan & SBOM (Trivy)`), status checks bloquants | Logs d'exécution sans vulnérabilité `HIGH`/`CRITICAL` corrigée + blocage des PR vulnérables | Les vulnérabilités sans correctif disponible (`unfixed`) ou les failles *zero-day* ne bloquent pas la livraison ; dépend du scan hebdomadaire (`cron`) entre deux PR. |
| **R4** *(Analyse de sécurité automatisée du code à chaque commit ; sévérité ≥ moyenne bloquante)* | Analyse statique SAST via **Bandit** (`bandit -r app wsgi.py --severity-level medium`) et **Semgrep** (`p/python`, `p/owasp-topten`) | Workflow `Security` → jobs `bandit` (bloquant) et `sast` (`Semgrep`, upload SARIF), déclenchés sur `push` et `pull_request` | Logs Bandit + alertes SARIF dans l'onglet GitHub *Security › Code scanning* | **Semgrep** est configuré avec `continue-on-error: true` (non bloquant en CI) et l'analyse statique ne détecte pas les failles de logique métier pure. |
| **R5** *(Image minimale maintenue, exécution non-root et analyse avant publication)* | Image multi-stage `python:3.12-slim` avec `apt-get upgrade -y`, exécution sous `USER appuser` (`uid 10001`), scan de l'image avec **Trivy** | `Dockerfile` + Workflow `Security` → job `image` (`Image Scan & SBOM (Trivy)`), status check bloquant | `Dockerfile` (utilisateur non-root `appuser`) + rapport tabulaire Trivy propre avant publication | L'image est reconstruite localement dans le job `image` (`vincitasks:security-scan`) mais le blocage d'un éventuel *push* vers un registre (GHCR/Docker Hub) doit être lié au succès de ce job. |
| **R6** *(Production et conservation d'un inventaire logiciel SBOM par version)* | Génération automatique d'un SBOM au format **CycloneDX** via **Trivy** (`format: cyclonedx`, `output: sbom-cyclonedx.json`) | Workflow `Security` → job `image`, étape `Generate CycloneDX SBOM` + `Archive SBOM artifact` | Artefact téléchargeable `sbom-cyclonedx` (`sbom-cyclonedx.json`) attaché à chaque exécution du workflow | L'artefact est lié au run GitHub Actions mais n'est pas encore signé cryptographiquement (ex. Cosign) ni attaché comme attestation OCI dans un registre. |
| **R7** *(Moindre privilège sur les pipelines/comptes et stockage sécurisé des secrets)* | Permissions minimales explicites (`permissions: {}` au niveau global, `contents: read` par job), `persist-credentials: false`, actions épinglées par SHA | `.github/workflows/security.yml` (en-tête global et blocs `permissions` / `steps` de chaque job) | Configuration déclarative du workflow auditée dans Git (aucun secret en clair dans les fichiers) | **Partiellement couverte** : les secrets de déploiement éventuels reposent sur *GitHub Actions Secrets* (pas de coffre externe dédié type HashiCorp Vault / OIDC cloud configuré dans ce dépôt). |
| **R8** *(Toute dérogation est justifiée, validée par le RSSI et limitée à 30 jours max)* | Fichier `.trivyignore` pris en compte nativement par Trivy avec syntaxe d'expiration (`exp:YYYY-MM-DD`) et revue par PR | Racine du dépôt (`.trivyignore`) contrôlé lors des revues de PR et lu par Trivy dans les jobs `sca` et `image` | Fichier `.trivyignore` versionné contenant le formalisme obligatoire (CVE, justification, valideur, expiration ≤ 30 jours) | **Partiellement couverte** : Trivy applique la date d'expiration (`exp:`), mais le respect du plafond strict de 30 jours et l'identité du valideur RSSI reposent sur une revue humaine (pas de script CI vérifiant `exp - date <= 30j`). |
| **R9** *(Tests de sécurité dynamiques DAST en recette avant mise en production)* | **non couverte** — Aucun scanner dynamique DAST n'est exécuté contre l'application en cours d'exécution | Absent du pipeline actuel (ni dans `ci.yml`, ni dans `security.yml`) | Aucune preuve DAST produite à ce jour | **Risque résiduel élevé** : les failles visibles uniquement à l'exécution (mauvais en-têtes HTTP, CORS, gestion de session, authentification) ne sont pas testées. **Proposition** : ajouter un job `dast` démarrant le conteneur `vincitasks` en service et lançant **OWASP ZAP Baseline Scan** (`zaproxy/action-baseline`) avant tout déploiement. |
| **R10** *(Conservation des journaux de pipelines et preuves de contrôle ≥ 90 jours)* | Rétention explicite des artefacts fixée à 90 jours (`retention-days: 90` sur l'artefact SBOM) + conservation par défaut des logs GitHub Actions (90 jours) | Workflow `Security` → job `image` (`retention-days: 90`) et paramètres de rétention du dépôt GitHub | Artefacts `sbom-cyclonedx` disponibles pendant 90 jours et historique des logs d'exécution consultable dans *Actions* | Les logs GitHub Actions standard expirent automatiquement au bout de 90 jours (limite basse de la règle) ; un export externe (SIEM / stockage objet S3) serait nécessaire pour un archivage long terme au-delà de 90 jours. |

## Jour 4 – DAST, non-régression, performance du pipeline

Childéric KHUTH et Lucas GREGORIO

### Étape 1 · DAST avec OWASP ZAP

Le workflow `.github/workflows/dast.yml` exécute un scan dynamique **OWASP ZAP Baseline** contre l'application conteneurisée en recette simulée après chaque exécution réussie du pipeline `CD` (conformément à la règle **R9** de la PSSI).

#### Analyse et arbitrage des alertes détectées

| ID | Alerte ZAP | Sévérité | Décision (`zap-rules.tsv`) | Justification et lien avec la PSSI |
| :---: | :--- | :---: | :---: | :--- |
| `10021` | X-Content-Type-Options Header Missing | Low | `FAIL` | Empêche le *MIME-sniffing* côté navigateur. Exigence de durcissement HTTP retenue comme bloquante en recette (**R9**). |
| `10038` | Content Security Policy (CSP) Header Not Set | Medium | `WARN` | Atténue les attaques XSS (CWE-693), mais `vincitasks` expose principalement une API REST JSON ; conservé en avertissement (**R9**). |
| `90004` | Cross-Origin-Resource-Policy Header Missing or Invalid | Low | `WARN` | Limite le chargement cross-origin de ressources (`same-origin`), recommandé avant ouverture publique mais non bloquant en recette (**R9**). |
| `10063` | Permissions Policy Header Not Set | Low | `IGNORE` | Contrôle l'accès aux fonctionnalités navigateur (caméra, micro, GPS) : non pertinent pour une API backend JSON sans interface riche. |
| `10049` | Storable and Cacheable Content | Informational | `IGNORE` | Alerte informative (niveau 0) : les réponses `/tasks` en recette ne contiennent aucune donnée personnelle ni secret (**R1**, **R9**). |

