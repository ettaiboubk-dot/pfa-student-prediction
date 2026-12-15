# PredictEdu · 30 questions pour le jury

## Architecture et méthode

1. **Quel problème cherchez-vous à résoudre ?** Rendre la livraison de PredictEdu reproductible et vérifier que les prédictions et les données restent accessibles après un changement.
2. **Quel est le parcours d’une requête ?** Le navigateur charge React avec Nginx. Le préfixe /api passe vers FastAPI. Selon la route, FastAPI consulte MySQL ou lance une prédiction.
3. **Pourquoi séparer le frontend et le backend ?** Ils ont des dépendances et des cycles de livraison différents. Chacun peut être reconstruit sans changer le code de l’autre.
4. **Que signifie le score affiché ?** Le dernier calcul combine 90 % de la note prédite normalisée et 10 % du score ML ajusté. Il ne mesure pas la précision du modèle.
5. **Quelles données avez-vous montrées ?** Six profils fictifs pour la démonstration et 10 000 lignes de test pour MySQL. Les notes réelles et les identités ne sont pas requises par le jury.
6. **Comment avez-vous organisé Scrum ?** Le backlog propose deux sprints sur sept jours. Le journal distingue les travaux observés le 15 décembre de ceux qui restent à vérifier.
7. **Comment savez-vous qu’une tâche est finie ?** Le critère annoncé doit passer dans le bon environnement. On conserve la commande, le résultat et ses limites.

## AWS et Kubernetes

8. **Pourquoi K3s ?** Le Sandbox limite la taille des EC2. K3s fournit un cluster Kubernetes que nous administrons sur trois petites machines.
9. **Pourquoi trois machines ?** Une héberge le plan de contrôle, une est destinée à l’application et la dernière héberge MySQL. Le disque MySQL reste attaché à son nœud.
10. **Quelle preuve apporte Terraform ?** Le premier plan prévoyait 19 créations, apply en a réalisé 19. Le deuxième plan a renvoyé zéro changement.
11. **Pourquoi protéger l’état Terraform ?** Il décrit les identifiants et les attributs réels des ressources. Il doit rester privé et lié au bon compte.
12. **Comment accéder aux serveurs ?** Systems Manager utilise le profil fourni par Academy. Les trois agents étaient en ligne. Aucun port SSH public n’est nécessaire.
13. **Le moindre privilège est-il atteint ?** Le groupe de sécurité restreint les entrées. Le rôle pédagogique partagé limite la granularité IAM. En production, il faudrait séparer les rôles par usage.
14. **Qu’apportent les deux réplicas ?** Le second peut servir pendant le remplacement du premier, sous réserve de capacité et de sondes valides. Le nœud applicatif reste un point de panne.
15. **Que contrôlent les sondes ?** Startup laisse le temps de charger les modèles. Readiness conditionne le trafic à la disponibilité des modèles et de la base. Liveness contrôle la réponse du processus.
16. **Pourquoi un Job d’initialisation ?** Une opération unique par version évite que deux API modifient le schéma en parallèle. Les migrations futures devront rester compatibles avec la version précédente.
17. **Pourquoi deux dépôts ECR ?** Chaque composant garde ses versions. Un tag lié au commit permet de retrouver le code correspondant. Les dépôts ont été créés avec des tags immuables.

## MySQL et performance

18. **Pourquoi un StatefulSet ?** Il conserve une identité stable pour mysql-0 et utilise une demande de volume persistante après remplacement du pod.
19. **Que devient la base si le pod disparaît ?** Le remplaçant réutilise le volume EBS via le PVC sur le même nœud. La perte du nœud demande une procédure de rattachement.
20. **Un PVC est-il une sauvegarde ?** Non. Une erreur logique peut aussi modifier le disque. Une copie indépendante doit être restaurée et vérifiée.
21. **Comment la restauration a-t-elle été testée ?** Un dump SQL de proof a été restauré dans restored sur le même serveur. Les deux tables ont donné 1727986122 et la copie contenait 10 000 lignes.
22. **Quelle différence entre request et limit ?** La request sert à la planification. La limite CPU peut ralentir le conteneur et un dépassement mémoire peut provoquer son arrêt.
23. **Qu’avez-vous augmenté ?** Les demandes sont passées de 250 à 500 millicœurs et de 512 à 768 Mio. Les plafonds sont passés de 500 à 1 000 millicœurs et de 1 024 à 1 280 Mio.
24. **Quel résultat avez-vous obtenu ?** Trois cents agrégations ont pris 1,3838 s puis 0,6804 s. Le second temps est inférieur d’environ 51 %. Un seul essai par configuration ne permet pas d’isoler l’effet du CPU.
25. **La base a-t-elle été indisponible huit secondes ?** Les huit secondes correspondent à la mise à jour du StatefulSet. Une coupure est possible avec un seul pod. Il faudrait une sonde continue pour mesurer sa durée exacte.

## Livraison et exploitation

26. **Comment empêcher une mauvaise version de passer ?** Les tests, le Quality Gate SonarQube et Trivy doivent bloquer la publication si leurs critères échouent. Les sept tests ML passent localement après correction. Leur exécution par Jenkins reste à vérifier.
27. **Que fait le rollback ?** Le script mémorise les images précédentes et prévoit de les rétablir après échec. Il ne restaure pas automatiquement la base. Un premier déploiement ne dispose pas de version précédente.
28. **Que surveiller dans Grafana ?** Le taux d’erreurs et la durée des requêtes API, les pods prêts et les ressources des nœuds, puis la disponibilité et les connexions MySQL.
29. **Comment valider une alerte ?** Provoquer une indisponibilité contrôlée en test, observer le passage en alerte puis le retour à la normale. Conserver les deux horodatages.
30. **Quelles limites reste-t-il à lever ?** La durée du Sandbox, les points de panne uniques, la sauvegarde hors site et les contrôles CI/CD non démontrés doivent être traités avant un usage réel.
