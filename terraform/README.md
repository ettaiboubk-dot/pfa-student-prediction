# PredictEdu · AWS Academy Cloud Developing

## Portée

La configuration prépare trois EC2 t3.small en us-east-1, deux dépôts ECR et un volume MySQL chiffré de 10 Gio. Les disques système gp3 de 20 Gio respectent le plafond de 35 Gio par volume. Le rôle pédagogique LabRole est fourni par LabInstanceProfile. Ses privilèges sont imposés par le Sandbox et peuvent dépasser ceux nécessaires.

Un seul sous-réseau dispose d’une route Internet. Les nœuds y utilisent une IPv4 publique pour les sorties HTTPS sans NAT Gateway. Le groupe de sécurité accepte seulement les échanges K3s internes. Le second sous-réseau reste isolé et disponible pour une évolution. L’accès à la démonstration est prévu par tunnel SSM. Aucun site public ni port SSH ouvert. Une panne de la zone interrompt toute la démo.

Les noms server, app et db indiquent les rôles prévus. K3s, le montage EBS et le test MySQL ont été observés dans le laboratoire du 15 décembre. La livraison applicative et Jenkins restent à tester.

## Vérifier depuis la racine du dépôt

    terraform -chdir=terraform init
    terraform -chdir=terraform fmt -check
    terraform -chdir=terraform validate
    terraform -chdir=terraform test

Les tests simulent AWS sans provisionnement. Pour préparer un plan réel, utiliser uniquement une session AWS Academy active, avec les identifiants temporaires hors dépôt. Confirmer le compte pédagogique et la région avant de lancer terraform -chdir=terraform plan. Ne jamais transmettre les identifiants dans le chat. Les droits de création VPC, EC2, ECR et d’utilisation du profil restent à vérifier.

## Budget et fin de session

Le 15 décembre, la console affichait 0 USD utilisés sur 40 USD avec un décalage possible de 8 à 12 heures. Le plafond personnel est de 0 DH. Aucun apply sans accord et sans vérification du budget. Sauvegarder hors du Sandbox avant expiration car les ressources y sont supprimées automatiquement. Ne pas réutiliser un état périmé dans une autre session.

Après sauvegarde vérifiée et accord explicite de suppression, vider les dépôts ECR si nécessaire avec autorisation puis lancer depuis la racine du dépôt

    terraform -chdir=terraform destroy

Aucune destruction exécutée.

