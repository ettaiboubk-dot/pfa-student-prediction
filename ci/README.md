# Contrôleurs locaux de démonstration

Depuis la racine du dépôt, exécuter la commande suivante dans le terminal de la personne qui contrôle Docker Desktop.

    docker compose -f ci/compose.yaml up -d --build
    docker compose -f ci/compose.yaml ps

Ouvrir Jenkins sur http://127.0.0.1:18081 et SonarQube sur http://127.0.0.1:19000. Terminer la configuration privée des comptes dans les interfaces, sans filmer les identifiants. La base embarquée de SonarQube convient uniquement à une démonstration locale. Les images utilisent des tags mobiles. Conserver les digests après le premier test.

1. Dans SonarQube, créer le projet predictedu et un jeton de projet. Le saisir directement dans le coffre Jenkins sous forme de texte secret. Configurer le serveur sonar-pfa à l’adresse http://sonar:9000.
2. Le projet predictedu suit devops/industrialisation-aws. Le serveur refuse les webhooks privés. Le scanner interroge le Quality Gate directement et bloque la livraison en cas d’échec ou après 300 secondes sans décision. Restreindre le réseau aux deux services prévus.
3. Créer un agent Linux isolé avec le label predictedu-linux et les outils décrits dans README.md. Le contrôleur ne monte pas le socket Docker. Pour un agent sur le même réseau Docker, utiliser http://jenkins:8080 en WebSocket. Vérifier la résolution de sonar depuis cet agent.
4. Créer le projet multibranche et choisir le Jenkinsfile à la racine. Une branche uniquement locale reste invisible pour GitHub. Une validation distante exige un push autorisé et une route HTTPS signée vers le seul chemin /github-webhook/. Ne jamais exposer les consoles.
5. Garder la publication désactivée. Contrôler les résultats JUnit puis le Quality Gate avant toute autorisation de déploiement.

Pour suspendre les deux services en conservant les volumes, utiliser docker compose -f ci/compose.yaml stop. Les deux interfaces ont répondu et Jenkins affiche le plugin SonarQube. Analyse et webhook GitHub non testés.
