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

