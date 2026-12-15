# PredictEdu · guide du dépôt

Commencer par le guide de quatre pages dans le dossier de livraison. Les preuves du 15 décembre 2026 reflètent une session AWS Academy temporaire. Elles ne garantissent pas la disponibilité de ces ressources aujourd’hui.

## Exécuter localement

Depuis la racine, installer Python 3.12 et Docker Desktop en mode Linux, puis lancer `python -I scripts/local.py`. Le script crée un .env local ignoré et demande le mot de passe administrateur sans l’afficher. Ne pas le modifier au redémarrage, le compte existant est conservé. Accès sur http://127.0.0.1:18080 avec admin@example.org. En cas de panne Docker Hub, utiliser `python -I scripts/local.py --offline` uniquement si les images existent. Le test local observé utilisait une version antérieure en cache. Pour arrêter les conteneurs après la démo, utiliser Docker Desktop sans supprimer le volume.

Le fichier preuves/Demo-PredictEdu.csv permet de reproduire la prédiction par lot. L’import des données réelles est exclu du paquet. Les modèles sérialisés doivent provenir d’une source validée avant chargement.

## Tests

Créer un environnement isolé. Installer requirements-api.txt, pytest et httpx. Exécuter `python -m scripts.check_api` pour la base SQLite temporaire. Pour les tests ML complets, utiliser une copie jetable contenant six fichiers autorisés sous data/raw et un dossier models vide. Le test réentraîne les modèles. Ne pas écraser les modèles utilisés en démonstration. Commande : `python -m pytest tests/test_ml.py`. Les deux échecs initiaux sont corrigés. Les sept tests passent avec scikit-learn 1.7.2. Le CSV de référence produit désormais deux verts et quatre rouges en test API. L’archive ne contient pas les classeurs nominatifs.

## AWS Academy

Vérifier le budget et la session. Ne jamais envoyer de secrets, d’état, de plans ni de journaux bruts dans Git. Pour une nouvelle session, transférer le dossier terraform vers ~/pfa22/terraform dans CloudShell. Utiliser un répertoire vide et `bash plan.sh`. Lire le plan, demander l’accord et vérifier le compte avant toute application. Dans le même dossier, exporter TF_DATA_DIR=/tmp/predict-$UID-$(cat .academy-account) et ajouter ce dossier à PATH. Après autorisation seulement, exécuter `terraform apply academy.plan`. Le compte initial a utilisé le rôle voclabs, la région us-east-1 et LabInstanceProfile.

Copier scripts/academy/cluster.sh, scripts/academy/mysql.sh et k8s/mysql.yaml dans le répertoire personnel CloudShell. Lancer successivement `bash ~/cluster.sh server`, `bash ~/cluster.sh join`, `bash ~/cluster.sh check` et `bash ~/mysql.sh`. Contrôler chaque sortie. Le script de montage initialise uniquement le disque MySQL neuf identifié par Terraform, sans signature connue. Aucun disque contenant des données ne doit être réinitialisé. Le serveur a été installé manuellement via SSM puis les agents et MySQL via ces scripts. La reproduction complète depuis zéro reste non testée.

Sur le serveur K3s, le script scripts/academy/mysql-proof.sh reprend les commandes du test. Lancer avec Bash et les arguments backup, restore, bench, scale puis bench dans cet ordre, sur un jeu neuf. Les bases proof et restored doivent être absentes au départ. Le script regroupé est non testé. Sortir toute sauvegarde utile du Sandbox dans un stockage privé autorisé avant expiration. Le dump synthétique du test est resté sur le serveur.

## Intégration et déploiement

Jenkins multibranche doit lire Jenkinsfile sur la branche devops/industrialisation-aws. Prévoir un agent Linux dédié predictedu-linux, Python 3.12, Node 24, Docker, sonar-scanner, Trivy, jq, AWS CLI, Terraform et Bash. Configurer GitHub Branch Source, GitHub, Pipeline, JUnit et SonarQube Scanner. Configurer le webhook GitHub signé en HTTPS sur /github-webhook/. Le scanner attend le Quality Gate pendant 300 secondes sans webhook SonarQube. Créer la configuration sonar-pfa et stocker les autorisations dans Jenkins Credentials. Ne pas exposer l’interface Jenkins à Internet.

Le chemin PFA_FIXTURES pointe vers les six classeurs autorisés, de préférence synthétiques. TF_DIR doit désigner le répertoire Terraform privé de la session, avec le fichier .academy-account et l’état valide. Utiliser un agent de confiance avec accès temporaire Academy restreint aux builds autorisés. La publication reste désactivée par défaut. Après validation du budget, ACADEMY_APPROVED autorise les stages ECR et SSM pour le build concerné. Aucun push distant n’a été réalisé. Une version déjà publiée ne peut pas écraser son tag immuable.

Le script release.sh prépare les Secrets directement sur le serveur, exécute le Job de schéma puis les déploiements. Le test vérifie le service interne et la réponse API. En cas d’échec, il tente de rétablir les images précédentes. Les migrations incompatibles et le premier déploiement ne sont pas annulables par ce mécanisme. Utiliser un tunnel SSM autorisé et un port-forward du Service web pour la démonstration. Cette chaîne reste non testée.

## Fin du laboratoire

Depuis le répertoire privé qui possède encore l’état, vérifier le compte, sauvegarder hors site et demander l’accord de suppression. Des dépôts ECR non vides bloquent la suppression. Après autorisation uniquement, utiliser `terraform destroy`. Ne jamais exécuter cette commande avec un état provenant d’une autre session.
