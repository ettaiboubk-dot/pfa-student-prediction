# Démonstration PredictEdu · cinq minutes

## Préparation

Tester le navigateur et le compte local avant le passage. Ouvrir le CSV synthétique, les deux PDF de preuves et les journaux filtrés. Désactiver les notifications. Ne jamais afficher une clé, un écran de détails du compte ou le contenu d’un Secret. La démonstration de livraison ci-dessous reste à répéter une fois le pipeline opérationnel.

## Parcours en direct visé

| Temps | Manipulation | Commentaire |
|---|---|---|
| 0:00–1:00 | Sur la branche dédiée, modifier le titre de bienvenue dans HomePage.jsx. Vérifier git diff, committer et pousser uniquement la branche autorisée. | Montrer le SHA et le relier à la version attendue. |
| 1:00–2:00 | Ouvrir le lancement Jenkins initié par le webhook. Montrer les tests et la décision SonarQube. | En cas de contrôle rouge, expliquer pourquoi la version reste bloquée. |
| 2:00–3:00 | Montrer le rapport Trivy et les deux tags ECR du même SHA si la publication réussit. | Si le build est long, basculer vers une exécution antérieure réellement enregistrée en précisant sa date. |
| 3:00–4:00 | Présenter le rollout, les pods prêts, la sonde HTTP et le nouveau titre. | Si le déploiement échoue, lire le résultat du rollback. Ne pas présenter la page locale comme une URL AWS. |
| 4:00–5:00 | Importer Demo-PredictEdu.csv et ouvrir Grafana sur la fenêtre correspondante, si disponible. | Expliquer les six résultats puis comparer les deux mesures MySQL. |

## Vidéo de secours à enregistrer

- 0:00–0:45 — Montrer la page locale et préciser la version utilisée. Dire « Le personnel peut analyser un groupe sans afficher de données personnelles. »
- 0:45–1:40 — Sélectionner le CSV et lancer le traitement. Montrer le tableau des six lignes et les catégories. Expliquer que les résultats du lot ne remplissent pas automatiquement la base.
- 1:40–2:30 — Afficher la preuve des 19 créations et le contrôle sans changement. Montrer les trois EC2 et les deux dépôts.
- 2:30–3:10 — Agrandir la capture K3s. Lire les trois statuts Ready et expliquer le rôle de chaque nœud.
- 3:10–4:20 — Présenter le PVC de 10 Gio, les sommes de contrôle, les limites CPU et mémoire, les deux temps et les huit secondes de mise à jour.
- 4:20–5:00 — Montrer les tests locaux et les éléments non validés. Ajouter les captures Jenkins et Grafana uniquement après une exécution réelle.

## Plan B sans réseau

Démarrer Compose avant la présentation avec les images déjà en cache et vérifier la version de l’API. En cas d’échec, ouvrir les PDF et la vidéo locale. Montrer le CSV, les commandes et les preuves datées. Ne pas relancer une infrastructure ni vider les volumes pendant la soutenance. Si la vidéo manque, suivre le même minutage avec les captures locales.
