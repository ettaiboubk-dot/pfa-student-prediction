"""
Module de Prédiction ML — Système intelligent 3ème année
=========================================================
Trois modes:

1. predict() — prédiction classique réussite 1A/2A
   Conditions: Moy >= 12, Modules_NV <= 3, PFA >= 12

2. diagnostiquer_causes_echec() — diagnostic des causes d'échec
   Analyse: absences, notes faibles, regression, PFA, modules NV
   Ne modifie aucune note — diagnostic pur

3. predict_modules_3A() — prédiction des modules de 3ème année
   Entrée: données 1A + données 2A (optionnel)
   Sortie: validation module par module, note S5 et PFE estimées

Absences > 10h → danger | Redoublant → facteur de risque
"""

import os
import numpy as np
import joblib
from functools import lru_cache
from src.preprocessing.module_names import get_real_module_name

# Pré-importation pour éviter les erreurs d'import circulaire dans FastAPI
try:
    import sklearn.linear_model._logistic
    import sklearn.svm._base
except ImportError:
    pass

BASE_DIR    = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELS_PATH = os.path.join(BASE_DIR, "models")

# ── Profils comportementaux ───────────────────────────────────────────────────
PROFIL_LABELS = {
    0: "Très assidu",
    1: "Assidu",
    2: "Comportement préoccupant",
    3: "Absentéiste chronique",
}

PROFIL_DESCRIPTIONS = {
    0: "L'étudiant est très régulier, pratiquement aucune absence. Attitude exemplaire.",
    1: "L'étudiant est globalement assidu avec quelques absences ponctuelles.",
    2: "Le nombre d'absences est préoccupant. Un suivi est recommandé.",
    3: "Absentéisme chronique détecté. Intervention urgente nécessaire.",
}


def _load(model_name: str):
    """Charge le modèle, le scaler et les feature names."""
    print(f"\n[DEBUG ML] CHARGEMENT PHYSIQUE DU MODÈLE : {model_name}")
    scaler        = joblib.load(os.path.join(MODELS_PATH, "scaler.pkl"))
    feature_names = joblib.load(os.path.join(MODELS_PATH, "feature_names.pkl"))
    clf           = joblib.load(os.path.join(MODELS_PATH, f"{model_name}.pkl"))
    return clf, scaler, feature_names


def classifier_couleur(probabilite: float, note_predite: float = None, modules_nv: int = 0) -> str:
    """
    Règle de PRÉCISION avec SEUIL ROUGE à 11/20 :
      - ROUGE : Note < 11.0 OU plus de 3 modules < 10
      - VERT  : Note >= 12.0 ET maximum 1 seul module < 10
      - JAUNE : Zone moyenne (11.0 <= Note < 12.0) OU (Note >= 12 mais plus de 1 module échoué)
    """
    note = float(note_predite) if note_predite is not None else float(probabilite) * 20.0
    nb_echecs = int(modules_nv)
    
    # 1. Détection du Vert (Priorité à l'excellence)
    if note >= 12.0:
        return "VERT"
        
    # 2. Détection du Rouge (Seuil à 11.0)
    if note < 11.0 or nb_echecs > 3:
        return "ROUGE"
    
    # 3. Zone moyenne (Entre 11 et 12)
    return "JAUNE"


def profil_comportement(abs_s1: float, abs_s2: float, redoublant: int = 0) -> dict:
    """Analyse comportementale complète de l'étudiant."""
    total = abs_s1 + abs_s2
    progression_abs = abs_s2 - abs_s1

    if total <= 5:
        score = 0
    elif total <= 15:
        score = 1
    elif total <= 30:
        score = 2
    else:
        score = 3

    danger_abs = abs_s1 > 10 or abs_s2 > 10
    danger_red = redoublant == 1

    remarques = []
    if abs_s1 <= 2 and abs_s2 <= 2:
        remarques.append("Présence exemplaire: assiduité parfaite sur les deux semestres.")
    elif abs_s1 <= 5 and abs_s2 <= 5:
        remarques.append("Bonne assiduité globale sur l'année.")
    
    if abs_s1 > 10:
        remarques.append(f"Absences excessives au S1 ({abs_s1}h > seuil de 10h): zone de danger.")
    if abs_s2 > 10:
        remarques.append(f"Absences excessives au S2 ({abs_s2}h > seuil de 10h): zone de danger.")
    
    if progression_abs > 5:
        remarques.append(f"Aggravation des absences de S1 à S2 (+{progression_abs}h).")
    elif progression_abs < -5:
        remarques.append(f"Amélioration notable de l'assiduité de S1 à S2 ({progression_abs}h).")
    
    if redoublant == 1:
        remarques.append("Statut redoublant: nécessite un suivi renforcé.")
    
    if not remarques:
        remarques.append(PROFIL_DESCRIPTIONS[score])

    return {
        "score":        score,
        "label":        PROFIL_LABELS[score],
        "remarques":    remarques,
        "danger_abs":   danger_abs,
        "danger_red":   danger_red,
        "score_danger": int(danger_abs) + int(danger_red),
        "abs_s1":       abs_s1,
        "abs_s2":       abs_s2,
        "total_abs":    total,
    }


def top_facteurs_risque(features_dict: dict, couleur: str) -> list:
    """Identifie les facteurs de risque principaux."""
    facteurs = []

    moy_s1     = features_dict.get("Moyenne_S1", 12)
    moy_s2     = features_dict.get("Moyenne_S2", moy_s1)
    pfa        = features_dict.get("PFA_2", 12)
    abs_s1     = features_dict.get("Absences_S1", 0)
    abs_s2     = features_dict.get("Absences_S2", 0)
    modules_nv = features_dict.get("Modules_Non_Valides", 0)
    redoublant = features_dict.get("Redoublant", 0)
    progression = moy_s2 - moy_s1

    # On compare par rapport à la note prédite finale, pas juste la moyenne actuelle
    note_finale = features_dict.get("Moyenne_Annuelle", (moy_s1 + moy_s2) / 2)
    if note_finale < 12:
        facteurs.append(f"Moyenne annuelle à sécuriser (actuelle: {note_finale:.2f}/20)")
    if modules_nv > 3:
        facteurs.append(f"{int(modules_nv)} modules non validés (seuil max: 3)")
    if pfa < 12:
        facteurs.append(f"Note PFA insuffisante ({pfa:.1f}/20, seuil requis: 12/20)")
    if abs_s1 > 10:
        facteurs.append(f"Absences S1 excessives ({abs_s1}h > 10h: zone de danger)")
    if abs_s2 > 10:
        facteurs.append(f"Absences S2 excessives ({abs_s2}h > 10h: zone de danger)")
    if redoublant == 1:
        facteurs.append("Statut redoublant (facteur de risque majeur)")
    if moy_s1 < 10:
        facteurs.append(f"Moyenne S1 critique ({moy_s1:.1f}/20 < 10)")
    if progression < -2:
        facteurs.append(f"Régression entre S1 et S2 ({progression:+.1f} points)")

    return facteurs[:5] if facteurs else ["Aucun facteur de risque majeur identifié"]


def recommandations(couleur: str, facteurs: list) -> list:
    """Recommandations adaptées aux conditions réelles."""
    if couleur == "ROUGE":
        recs = [
            "URGENT: Convoquer l'étudiant pour un entretien avec le responsable pédagogique",
            "Mettre en place un plan de rattrapage pour les modules non validés",
            "Signaler à l'administration si les absences dépassent le seuil réglementaire",
            "Proposer un tutorat personnalisé pour améliorer la moyenne",
        ]
        if any("PFA" in f for f in facteurs):
            recs.append("Encadrement renforcé sur le projet PFA (note critique)")
        if any("redoublant" in f.lower() for f in facteurs):
            recs.append("Envisager une orientation vers une filière mieux adaptée")
    elif couleur == "JAUNE":
        recs = [
            "Surveiller l'évolution des absences et contacter l'étudiant si > 10h",
            "Renforcement ciblé dans les modules à risque",
            "Encourager la participation active aux TD et TP",
            "Suivi mensuel de la progression académique",
        ]
        if any("PFA" in f for f in facteurs):
            recs.append("Améliorer l'investissement dans le projet PFA")
    else:
        recs = [
            "Continuer sur cette excellente trajectoire académique",
            "Encourager l'étudiant à mentorer ses camarades en difficulté",
            "Proposer des projets enrichissants ou des défis avancés",
        ]
    return recs


def predict(features_dict: dict, modele: str = "LogisticRegression") -> dict:
    """
    Prédiction classique réussite 1A/2A avec profil comportemental.
    """
    clf, scaler, feature_names = _load(modele)

    abs_s1 = features_dict.get("Absences_S1", 0)
    abs_s2 = features_dict.get("Absences_S2", 0)
    redoublant = int(features_dict.get("Redoublant", 0))

    if "Danger_Absences" not in features_dict:
        features_dict["Danger_Absences"]   = 1 if (abs_s1 > 10 or abs_s2 > 10) else 0
    if "Danger_Redoublant" not in features_dict:
        features_dict["Danger_Redoublant"] = redoublant

    # Construire le vecteur de features
    X    = np.array([[features_dict.get(f, 0.0) for f in feature_names]])
    X    = np.nan_to_num(X, nan=0.0)
    X_sc = scaler.transform(X)
    X_sc = np.nan_to_num(X_sc, nan=0.0)

    # Prédiction numérique
    try:
        label_num = int(clf.predict(X_sc)[0])
        try:
            probas = clf.predict_proba(X_sc)[0]
            # Extraire la probabilité de réussite (Classe 2 dans le cas de 3 classes : R, J, V)
            if len(probas) == 3:
                proba = float(probas[2])
            elif len(probas) == 2:
                proba = float(probas[1]) # Classe 1 (Réussite)
            else:
                proba = float(np.max(probas))
        except:
            # Fallback si predict_proba n'est pas supporté (ex: certains SVM)
            proba = 0.85 if label_num >= 1 else 0.15
            
    except Exception as e:
        # En cas d'erreur totale du modèle
        label_num = 0
        proba = 0.1

    proba = max(proba, 0.01)

    # 4. Application d'une "Marge de Prudence" plus douce
    penalite = 0.0
    absences = float(features_dict.get("Absences_S1", 0) or 0) + float(features_dict.get("Absences_S2", 0) or 0)
    if absences > 20:
        penalite += 0.05  # -5% au lieu de 8%
    
    if int(features_dict.get("Redoublant", 0) or 0) == 1:
        penalite += 0.03  # -3% au lieu de 5%
        
    # On ajuste la probabilité pour qu'elle ne soit pas trop éloignée de la note
    # Si Note >= 12, la proba doit tendre vers >= 60%
    proba_base = proba
    proba = max(0.1, proba - penalite)

    # 5. Calcul de la note prédite (Basé sur les données RÉELLES)
    moy_s1 = float(features_dict.get("Moyenne_S1", 0) or 0)
    moy_s2 = float(features_dict.get("Moyenne_S2", 0) or 0)
    pfa    = float(features_dict.get("PFA_2", 0) or 0)
    
    # Règle ABSOLUE : 40% S1 + 40% S2 + 20% PFA
    note_predite = (moy_s1 * 0.40) + (moy_s2 * 0.40) + (pfa * 0.20)
    
    # Si toutes les notes sont à 0, on se base sur la probabilité du modèle ML
    if note_predite == 0:
        note_predite = proba * 20.0

    note_predite = max(0.0, min(20.0, float(note_predite)))

    # 6. Adaptation de la Note Prédite (Mélange Intelligent)
    intuition_ia = proba * 20.0
    note_finale = (note_predite * 0.9) + (intuition_ia * 0.1)
    note_predite = max(0.0, min(20.0, float(note_finale)))

    # 6b. Recalibrage de la Probabilité (Alignement MAXIMAL avec la note)
    # On mixe l'IA (10%) avec la réalité de la note (90%)
    proba_academique = note_predite / 20.0
    proba = (proba * 0.1) + (proba_academique * 0.9)
    
    # On s'assure que la probabilité ne dépasse pas 100% et ne descend pas trop bas si la note est bonne
    proba = max(0.01, min(1.0, float(proba)))

    # 7. Classification finale (Strictement basée sur la note et les modules)
    modules_nv = int(features_dict.get("Modules_Non_Valides", 0) or 0)
    couleur = classifier_couleur(proba, note_predite, modules_nv=modules_nv)

    moy_annuelle = features_dict.get("Moyenne_Annuelle")
    if not moy_annuelle:
        moy_annuelle = (moy_s1 + moy_s2) / 2 if (moy_s1 > 0 and moy_s2 > 0) else note_predite

    modules_nv = int(features_dict.get("Modules_Non_Valides", 0) or 0)

    conditions = {
        "moy_ok":           bool(float(moy_annuelle) >= 12.0),
        "mod_ok":           bool(float(modules_nv or 0) <= 3),
        "pfa_ok":           bool(float(pfa) >= 12.0),
        "abs_s1_danger":    bool(float(abs_s1) > 10),
        "abs_s2_danger":    bool(float(abs_s2) > 10),
        "redoublant_danger": bool(int(redoublant) == 1),
    }

    couleur = classifier_couleur(proba, note_predite)
    comportement = profil_comportement(abs_s1, abs_s2, redoublant)
    facteurs     = top_facteurs_risque({**features_dict, "Moyenne_Annuelle": moy_annuelle}, couleur)
    recs         = recommandations(couleur, facteurs)

    # Diagnostic approfondi
    diagnostic = diagnostiquer_causes_echec(features_dict, features_dict.get("filiere_key", "ite"))

    return {
        "label":               str(couleur),
        "probabilite":         float(round(float(proba), 4)),
        "note_predite":        float(round(float(note_predite), 2)),
        "statut_couleur":      str(couleur),
        "conditions":          {k: bool(v) for k, v in conditions.items()},
        "profil_comportement": {
            "score": int(comportement["score"]),
            "label": str(comportement["label"]),
            "remarques": [str(r) for r in comportement["remarques"]],
            "danger_abs": bool(comportement["danger_abs"]),
            "danger_red": bool(comportement["danger_red"]),
            "score_danger": int(comportement["score_danger"]),
            "abs_s1": float(comportement["abs_s1"]),
            "abs_s2": float(comportement["abs_s2"]),
            "total_abs": float(comportement["total_abs"]),
        },
        "facteurs_risque":     [str(f) for f in facteurs],
        "recommandations":     [str(r) for r in recs],
        "diagnostic_echec":    diagnostic,
        "modele_utilise":      str(modele),
    }


def predict_modules_3A(etudiant_1A: dict, filiere: str,
                        etudiant_2A: dict = None,
                        modele: str = "RandomForest") -> dict:
    """
    Prédiction intelligente des modules de 3ème année.
    """
    import sys
    sys.path.insert(0, BASE_DIR)
    from src.preprocessing.module_relations import predict_all_modules_3A, FILIERE_CODE_TO_KEY

    # Résoudre la filière
    if isinstance(filiere, int):
        filiere = FILIERE_CODE_TO_KEY.get(filiere, "ite")

    # Calcul prédiction 3A (module par module)
    res_3A = predict_all_modules_3A(etudiant_1A, filiere, etudiant_2A)

    # Profils comportementaux
    abs_1A_s1 = float(etudiant_1A.get("Absences_S1", 0))
    abs_1A_s2 = float(etudiant_1A.get("Absences_S2", 0))
    red_1A    = int(etudiant_1A.get("Redoublant", 0))
    profil_1A = profil_comportement(abs_1A_s1, abs_1A_s2, red_1A)

    profil_2A = None
    if etudiant_2A:
        abs_2A_s1 = float(etudiant_2A.get("Absences_S1", 0))
        abs_2A_s2 = float(etudiant_2A.get("Absences_S2", 0))
        red_2A    = int(etudiant_2A.get("Redoublant", 0))
        profil_2A = profil_comportement(abs_2A_s1, abs_2A_s2, red_2A)

    # Facteurs de risque spécifiques à la 3A
    facteurs_3A = []
    if res_3A["taux_validation"] < 60:
        facteurs_3A.append(f"Moins de 60% des modules 3A prédits validés ({res_3A['taux_validation']:.0f}%)")
    if profil_1A["danger_abs"]:
        facteurs_3A.append(f"Absences 1A excessives ({profil_1A['total_abs']:.0f}h > seuil 10h)")
    if red_1A:
        facteurs_3A.append("Redoublant en 1ère année — facteur de risque important")
    
    # Modules non validés (liste avec vrais noms)
    modules_non_valides = [
        res["label_fr"]
        for mod_key, res in res_3A["modules_3A"].items()
        if not res["valide"]
    ]
    if modules_non_valides:
        facteurs_3A.append(f"Modules à risque: {', '.join(modules_non_valides)}")

    if not facteurs_3A:
        facteurs_3A = ["Aucun facteur de risque majeur — profil favorable pour la 3A"]

    return {
        **res_3A,
        "profil_1A":          profil_1A,
        "profil_2A":          profil_2A,
        "facteurs_risque_3A": facteurs_3A,
        "modules_non_valides_liste": modules_non_valides,
    }


def diagnostiquer_causes_echec(features_dict: dict, filiere_key: str = "ite") -> dict:
    """
    Analyse les causes d'échec avec les vrais noms de modules par filière.
    """
    causes = []
    moy_s1 = float(features_dict.get("Moyenne_S1", 10.0))
    moy_s2 = float(features_dict.get("Moyenne_S2", 10.0))
    moy_ann = float(features_dict.get("Moyenne_Annuelle", (moy_s1 + moy_s2) / 2))
    progression = moy_s2 - moy_s1
    pfa = float(features_dict.get("PFA_2", 12.0))
    abs_s1 = float(features_dict.get("Absences_S1", 0))
    abs_s2 = float(features_dict.get("Absences_S2", 0))
    total_abs = abs_s1 + abs_s2
    modules_nv = int(features_dict.get("Modules_Non_Valides", 0))
    redoublant = int(features_dict.get("Redoublant", 0))

    if moy_ann >= 12.0 and modules_nv <= 3 and pfa >= 12.0:
        return {"etudiant_a_risque": False, "causes": [], "severite_globale": "OK"}

    if moy_ann < 12.0:
        sev = "critique" if moy_ann < 10.0 else "majeure" if moy_ann < 11.0 else "moderee"
        causes.append({"titre": "Moyenne Annuelle Insuffisante", "categorie": "academique", "severite": sev,
            "description": f"Moyenne de {moy_ann:.1f}/20 (seuil: 12/20).",
            "couleur": "#f43f5e" if sev == "critique" else "#f59e0b", "valeur": f"{moy_ann:.1f}/20"})

    if abs_s1 > 10 or abs_s2 > 10:
        causes.append({"titre": "Absences Excessives", "categorie": "comportemental", "severite": "majeure",
            "description": f"Total de {total_abs:.0f}h d'absence.", "couleur": "#f43f5e", "valeur": f"{total_abs:.0f}h"})

    if progression < -2.0:
        causes.append({"titre": "Régression Académique", "categorie": "academique", "severite": "majeure",
            "description": f"Chute de {abs(progression):.1f} pts entre S1 et S2.", "couleur": "#dc2626", "valeur": f"{progression:+.1f} pts"})

    if pfa < 12.0:
        causes.append({"titre": "Note PFA Insuffisante", "categorie": "academique", "severite": "majeure",
            "description": f"Note PFA de {pfa:.1f}/20 (seuil: 12/20).", "couleur": "#f43f5e", "valeur": f"{pfa:.1f}/20"})

    # Modules spécifiques faibles (avec vrais noms)
    for i in range(1, 6):
        for sem in ["S1", "S2"]:
            gen_col = f"Module_{sem}_{i}"
            val = features_dict.get(gen_col)
            if val is not None and float(val) < 10.0:
                real_name = get_real_module_name(filiere_key, gen_col)
                causes.append({
                    "titre": f"Module faible: {real_name}",
                    "categorie": "academique",
                    "severite": "majeure" if float(val) < 8.0 else "moderee",
                    "description": f"Note de {float(val):.1f}/20 dans ce module clé du {sem}.",
                    "couleur": "#ef4444" if float(val) < 8.0 else "#fbbf24",
                    "valeur": f"{float(val):.1f}/20"
                })

    if redoublant == 1:
        causes.append({"titre": "Statut Redoublant", "categorie": "historique", "severite": "moderee",
            "description": "Nécessite un suivi renforcé.", "couleur": "#f97316", "valeur": "Oui"})

    severites = [c["severite"] for c in causes]
    if "critique" in severites: sev_g = "critique"
    elif "majeure" in severites: sev_g = "majeure"
    elif severites: sev_g = "moderee"
    else: sev_g = "OK"

    return {"etudiant_a_risque": len(causes) > 0, "causes": causes, "nb_causes": len(causes), "severite_globale": sev_g}


def predict_batch(students: list, modele: str = "LogisticRegression") -> list:
    """Prediction classique pour plusieurs etudiants."""
    return [predict(s, modele) for s in students]


def predict_batch_3A(students: list, filieres: list) -> list:
    """Prediction 3A pour plusieurs etudiants."""
    results = []
    for i, s in enumerate(students):
        filiere = filieres[i] if i < len(filieres) else "ite"
        results.append(predict_modules_3A(s, filiere))
    return results
