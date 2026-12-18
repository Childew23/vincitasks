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

Capture de DAST :
![OWASP ZAP Baseline scan](image.png)

Explication du mécanisme IAST :

Le test tests/test_iast.py applique un principe de taint tracking (analyse dynamique par marquage) : il envoie un marqueur distinctif (ZZTAINTZZ) dans les entrées HTTP (POST /tasks, GET /tasks/search, POST /tasks/import). Il instrumente le puits d'exécution SQL (sqlite3 / cursor.execute) en l'encapsulant pendant la requête afin d'intercepter chaque requête SQL exécutée. Si le marqueur se retrouve directement dans la chaîne de requête SQL (au lieu d'être isolé dans les paramètres liés), le test détecte une rupture d'étanchéité du flux de données et signale une injection SQL.

IAST sur la première version du code :
![pytest fonctionne](<Capture d’écran 2026-12-18 162443.png>)

IAST sur le code du jour 3 :
![pytest fonctionne](image-1.png)

Quelles failles de VinciTasks ce test ne pourrait-il pas détecter ? Pourquoi ?

- Désérialisation YAML (yaml.load / RCE) : le test instrumente uniquement le puits SQL (sqlite3), pas le parseur PyYAML.

- Secrets codés en dur (app/config.py) : données statiques qui ne proviennent pas d'une entrée marquée ZZTAINTZZ.

- Configuration serveur et HTTP (debug=True, 0.0.0.0, en-têtes manquants) : défauts d'exécution et de réponse réseau invisibles pour une sonde SQL (couverts par Bandit et ZAP).

- Failles logiques / contrôle d'accès : absence d'authentification ou de vérification de droits, qui ne déclenche aucune injection dans un puits.

Durée de tous les workflows :

![Durée de tous les workflows](image-2.png)

Durée après optimisation de tous les workflows :
![Durée de tous les workflows](image-3.png)

![Indicateur DORA](image-4.png)

Le script `scripts/dora.py` repose sur plusieurs hypothèses simplificatrices liées aux métadonnées brutes de GitHub Actions. Il assimile chaque exécution du workflow `CD` (ou chaque push sur `main`) à un déploiement en production, considère tout run en statut `failure` comme un incident de production et calcule le temps moyen de rétablissement (*MTTR*) à partir du simple délai séparant un échec CI/CD de la prochaine exécution réussie. De même, le *Lead Time for Changes* ne mesure que le temps d'exécution technique du pipeline, en ignorant le temps de développement et de revue de code.

Ces approximations ne sont pas réalistes pour une équipe en production, car un build ou un test qui échoue dans le pipeline bloque précisément le code défectueux avant qu'il n'atteigne les utilisateurs, tandis qu'un déploiement techniquement réussi peut tout à fait introduire un bug fonctionnel ou une dégradation de performance invisible pour GitHub Actions.

Pour une vraie équipe, il faudrait donc dissocier strictement la recette de la production en ne comptabilisant que les déploiements effectifs en production (via l'API GitHub *Deployments* ou les tags de version `v*.*.*`), corréler le taux d'échec et le MTTR avec de véritables outils d'observabilité et de gestion d'incidents (alertes SLO, Prometheus/Grafana, tickets d'incident) plutôt qu'avec le statut des jobs CI, et mesurer le Lead Time de bout en bout depuis le premier commit ou l'ouverture de la Pull Request jusqu'à la mise en service réelle.


### Étape 6 · Analyse de cause d'un échec (5 Pourquoi)

#### 1. Symptôme
* **Workflow / Job / Étape :** Workflow `DAST` (`.github/workflows/dast.yml`) → job `OWASP ZAP Baseline Scan` → étape `Run OWASP ZAP Baseline Scan`.
* **Message d'erreur :** `FAIL-NEW: 1` sur la règle `10021` (*X-Content-Type-Options Header Missing*) avec code de sortie `1` (`Process completed with exit code 1`), entraînant l'échec du job.
* **Capture d'écran :**
![DAST Fail](image-5.png)

#### 2. Composant défaillant
* **Code applicatif (`app/__init__.py`)** et **politique de contrôle dynamique (`zap-rules.tsv`)** : l'application Flask renvoyait ses réponses HTTP sans en-têtes de sécurité défensifs, tandis que la règle `10021` était configurée en niveau bloquant (`FAIL`).

#### 3. Analyse des « Cinq Pourquoi »
1. **Pourquoi le workflow `DAST` a-t-il échoué ?** Parce que le conteneur OWASP ZAP a retourné le code d'erreur `1` après avoir détecté une alerte classée `FAIL-NEW` (`10021`).
2. **Pourquoi l'alerte `10021` a-t-elle été déclenchée ?** Parce que les réponses HTTP renvoyées par l'endpoint `GET /tasks` ne contenaient pas l'en-tête `X-Content-Type-Options: nosniff`.
3. **Pourquoi cet en-tête était-il absent des réponses ?** Parce que le framework Flask n'injecte pas par défaut les en-têtes HTTP de sécurité (*MIME-sniffing*, *CSP*, *Cache-Control*) sur ses réponses.
4. **Pourquoi cette absence n'avait-elle pas été détectée avant le scan DAST en recette ?** Parce que les tests unitaires (`pytest`) et l'analyse statique (`Bandit`) vérifiaient uniquement la logique métier et la syntaxe du code, sans inspecter les en-têtes HTTP réellement émis par le serveur en exécution.
5. **Pourquoi aucun test ne vérifiait les en-têtes HTTP auparavant ?** *(Cause principale)* Parce que les exigences de durcissement HTTP de la PSSI (**R9**) n'avaient pas encore été traduites en tests automatisés de non-régression dans la suite `pytest` avant la mise en place du DAST.

#### 4. Correction appliquée et contrôle préventif
* **Correction appliquée :** Ajout d'un hook `@app.after_request` dans `app/__init__.py` injectant systématiquement `X-Content-Type-Options: nosniff`, `Content-Security-Policy: default-src 'none'`, `Cache-Control: no-store`, `Cross-Origin-Resource-Policy: same-origin` et `Permissions-Policy`.
* **Contrôle ajouté (non-régression) :** Création de `tests/test_en_tetes.py` exécuté à chaque commit dans le workflow `CI`, garantissant la présence de ces en-têtes sur plusieurs routes (`/health`, `/tasks`, `404`) dès la phase de test unitaire, avant même le build Docker et le scan DAST.