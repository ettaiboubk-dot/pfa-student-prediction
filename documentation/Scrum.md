# PredictEdu · organisation et avancement

## Une semaine de travail prévue

Ce scénario de sept jours décrit la charge et les dépendances. Il ne constitue pas un relevé des jours travaillés. La cible de remise a été avancée au 16 décembre 2026. Les travaux vérifiés ci-dessous ont été observés le 15 décembre.

| Jour prévu | Objectif | Critère de sortie |
|---|---|---|
| J1 | Examiner le code et les données | Risques et dépendances recensés |
| J2 | Construire les images et tester Compose | Authentification et prédiction par lot démontrées |
| J3 | Provisionner le Sandbox | Second plan Terraform sans changement |
| J4 | Installer K3s et MySQL | Nœuds prêts et restauration contrôlée |
| J5 | Publier et déployer une version | Deux réplicas par service et contrôle HTTP |
| J6 | Automatiser les contrôles et superviser | Échec bloqué, rollback et alerte démontrés |
| J7 | Finaliser le dossier et répéter | Soutenance de 15 minutes et secours hors ligne |

## Rôles proposés

Le binôme assure le développement et vérifie les critères ensemble. Une personne porte la priorisation et les besoins métier comme Product Owner, l’autre facilite la levée des obstacles comme Scrum Master. Les attributions nominatives ne sont pas confirmées. Aucune cérémonie passée n’est présumée.

## Backlog et état au 15 décembre

| Sprint prévu | Priorité | Besoin | Critère vérifiable | État |
|---|---|---|---|---|
| 1 · J1 à J4 | P0 | Comme administratrice, je veux évaluer un lot sans données personnelles. | Six profils fictifs donnent six lignes et trois catégories. | Démontré sur la version locale hors ligne |
| 1 | P0 | Comme exploitante, je veux pouvoir recréer le réseau et les machines. | Le plan suivant détecte zéro changement. | Vérifié sur AWS Academy |
| 1 | P0 | Comme exploitante, je veux récupérer les données après une panne. | La copie restaurée dans une base séparée contient 10 000 lignes et le même checksum. | Vérifié sur données synthétiques, même serveur |
| 1 | P0 | Comme exploitante, je veux ajuster les ressources du SGBD. | Comparer la même charge et contrôler le PVC après redémarrage. | Vérifié, un essai par configuration |
| 2 · J5 à J7 | P0 | Comme utilisatrice, je veux accéder à une version validée. | Deux réplicas prêts par service, connexion et prédiction via le proxy. | Déploiement applicatif AWS non testé |
| 2 | P0 | Comme développeuse, je veux bloquer une livraison défectueuse. | Un test en échec ou un Quality Gate rouge interdit la publication. Un test HTTP en échec déclenche un retour arrière vérifié. | Non testé |
| 2 | P1 | Comme exploitante, je veux détecter une indisponibilité. | Alerte observée puis résolue dans Grafana ou Alertmanager. | Métriques API locales vérifiées, alerte déclenchée et résolue dans Prometheus local sur une cible simulée. Grafana et Alertmanager non testés |
| 2 | P0 | Comme candidate, je veux pouvoir présenter hors ligne. | Démo répétée et preuves locales accessibles sans réseau. | Captures enregistrées, répétition non testée |

## Definition of Done

Une tâche est terminée lorsque le code est versionné sur la branche dédiée, son critère est exécuté dans l’environnement indiqué, la preuve est archivée et aucune information sensible ne figure dans les fichiers distribués. Une validation statique ne clôt pas une tâche de déploiement.

## Écarts et risques

- Le Sandbox efface les ressources à expiration. Conserver les preuves localement et refaire un plan avant toute nouvelle session.
- Les deux échecs initiaux sont corrigés. Les sept tests passent sans changer les assertions. Le profil à 11,80 devient rouge. Confirmer le seuil avec les enseignants et revoir le critère des trois catégories pour la nouvelle version.
- Deux réplicas applicatifs sur le même nœud ne protègent pas d’une panne de ce nœud. MySQL reste mono-instance.
- Les 8 secondes observées mesurent la mise à jour du StatefulSet. La durée exacte d’indisponibilité n’a pas été mesurée.
- Le délai resserré limite les répétitions. Prioriser la preuve de bout en bout et déclarer chaque contrôle non exécuté.

