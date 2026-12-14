# DevSecOps - Pipeline CI/CD Sécurisé (Groupe 10)

Ce dépôt regroupe l'application Flask sécurisée, le microservice Java et l'ensemble des contrôles automatisés de sécurité (SAST, SCA, scan de conteneur, DAST et détection d'intrusion SIEM).

## Architecture du Pipeline CI/CD (`.github/workflows/`)

| Workflow | Fichier | Rôle et contrôles appliqués |
| :--- | :--- | :--- |
| **CI & SCA (Java)** | `ci.yml` | Build Maven, tests unitaires JUnit et audit des dépendances via OWASP Dependency-Check (bloquant sur vulnérabilités critiques/hautes avec clé NVD). |
| **SAST (Code)** | `sast.yml` | Analyse statique du code source Python/Java via Semgrep et SonarCloud. |
| **Container Security** | `trivy.yml` | Build de l'image Docker, audit de configuration du `Dockerfile` et blocage sur les CVE `HIGH` et `CRITICAL` via Trivy (action figée par SHA de commit). |
| **DAST (Web)** | `zap.yml` | Démarrage du conteneur Flask et scan dynamique **OWASP ZAP Baseline** avec export du rapport HTML en artefact. |
| **SIEM / HIDS** | `wazuh-ci.yml` | Validation de la stack Wazuh (Indexer, Manager, Dashboard) via Docker Compose. |

## Démarrage rapide de l'application (Docker)

    docker build -t devsecops-app .
    docker run -d --name flask-app -p 5000:5000 devsecops-app

## Règles de détection Wazuh (SIEM)

| Rule ID | Niveau | Catégorie | Description de l'événement détecté (observé dans le dashboard) |
| :--- | :---: | :--- | :--- |
| **5401** | 5 | Élévation de privilèges (`sudo`) | Échec d'une tentative d'exécution de `sudo` (*Failed attempt to run sudo*). |
| **5402** | 3 | Élévation de privilèges (`sudo`) | `sudo` réussi vers `root` (*Successful sudo to ROOT executed*). |
| **5403** | 4 | Élévation de privilèges (`sudo`) | Première exécution de `sudo` par un utilisateur (*First time user executed sudo*). |
| **5503** | 5 | Authentification (PAM) | Échec de connexion d'un utilisateur (*PAM: User login failed*). |
| **5760** | 5 | SSH (`sshd`) | Échec d'authentification SSH (*sshd: authentication failed*). |

Chaque tentative SSH ratée produit une paire d'alertes **5760 + 5503**. Le script `scripts/simulate_attacks.sh` déclenche 12 échecs SSH puis des commandes `sudo` (mauvais mot de passe : 5401, puis bon mot de passe : 5403 et 5402).
