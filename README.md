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

| Rule ID | Niveau / Catégorie | Description de l'événement détecté |
| :--- | :--- | :--- |
| **5401** | Authentification (`su`) | Échec d'authentification lors d'une tentative de changement d'utilisateur (`su`). |
| **5402** | Élévation de privilèges | Changement d'utilisateur (`su`) réussi vers `root`. |
| **5403** | Élévation de privilèges | Première exécution de la commande `sudo` par un utilisateur. |
| **5503** | Authentification (PAM) | Échec de connexion d'un utilisateur sur le système (`login failed`). |
| **5760** | SSH (`sshd`) | Échec d'authentification SSH (mot de passe incorrect ou refusé). |
