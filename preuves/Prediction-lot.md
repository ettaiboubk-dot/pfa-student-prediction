# Prédiction par lot du 15 décembre 2026

Sur la version locale démarrée hors ligne, les deux captures fournies par Zineb montrent six résultats pour les six profils fictifs du fichier Demo-PredictEdu.csv. Le modèle indiqué est Random Forest. Les compteurs et le tableau concordent.

| Profil | Score affiché | Note sur 20 | Statut |
|---|---:|---:|---|
| Lot_1 | 83 % | 16,30 | Réussite |
| Lot_2 | 75 % | 14,50 | Réussite |
| Lot_3 | 59 % | 11,80 | Moyen |
| Lot_4 | 50 % | 10,42 | À risque |
| Lot_5 | 38 % | 8,20 | À risque |
| Lot_6 | 30 % | 6,40 | À risque |

Le parcours CSV et le rendu des six résultats sont confirmés. Le code local de src/ml_models/predict.py combine au dernier calcul 90 % de la note prédite divisée par 20 et 10 % du score ML ajusté. Les pourcentages ne mesurent pas la précision du modèle. Les profils fictifs ne fournissent aucun résultat scolaire réel à comparer.

La route CSV ne sauvegarde pas ces étudiants en base. Persistance MySQL et dernière image Docker non testées par ce parcours. Deux tests unitaires de classification restent en échec.
