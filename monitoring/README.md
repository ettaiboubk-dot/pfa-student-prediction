# Supervision de PredictEdu

Depuis monitoring, installer Prometheus 3.5.0 dans le PATH. Lancer promtool check rules rules.yaml puis promtool test rules test.yaml et python verify_alert.py. Réserver le port local 19091. La cible de test retourne 503 pendant une minute puis 200. Comparer à preuves/Tests-alerte.txt. Le test ne provoque aucune panne applicative.

## Installation prévue sur K3s, non testée

Vérifier les ressources disponibles et le contexte kubectl. Préparer le namespace monitoring et le Secret grafana-login avec les clés admin-user et admin-password. Dans pfa, provisionner un utilisateur MySQL dédié à la collecte avec PROCESS, REPLICATION CLIENT et SELECT sur les tables nécessaires. Créer le Secret exporter-config avec une clé my.cnf contenant la configuration client de cet utilisateur. Injecter les valeurs depuis un coffre sans les enregistrer dans Git ni dans un argument de commande.

    helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
    helm upgrade --install obs prometheus-community/kube-prometheus-stack --version 72.6.2 -n monitoring -f values.yaml --wait
    kubectl apply -f exporter.yaml -f resources.yaml
    kubectl -n monitoring port-forward svc/obs-grafana 3000:80

Ouvrir Grafana sur localhost au port 3000. Vérifier les trois tableaux et les cibles Prometheus. Si la règle se déclenche malgré un service disponible, vérifier le nom du job pfa-api, les étiquettes et le port du ServiceMonitor. La règle détecte aussi une absence de collecte.

## Essai local avec Docker Desktop

Depuis la racine déjà initialisée, lancer python -I scripts/local_checks.py avec Trivy disponible. Les deux images doivent passer le scan avant le redémarrage. Les rapports privés restent hors du dépôt, dans rapports à côté du dossier source. Le script initialise ou renouvelle le compte dédié pfa_metrics dans MySQL local. L’utilisateur Grafana est admin. Conserver le mot de passe choisi au premier démarrage. Les variables de conteneurs restent accessibles aux administrateurs Docker. Les ports locaux sont 13000 pour Grafana et 19090 pour Prometheus. Les deux tableaux locaux concernent l’application et MySQL. Le tableau cluster requiert les métriques Kubernetes.

Configuration validée par docker compose config et promtool. Démarrage et scans d’images non testés à ce stade. Ne pas ajouter les rapports Trivy bruts aux livrables.
