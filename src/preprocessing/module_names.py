"""
Mapping des noms de modules par filière pour le PFA 2025-2026.
Permet de passer des noms génériques (Module_S1_1) aux noms réels.
"""

FILIERE_MODULES_1A = {
    "ite": {
        "Module_S1_1": "Mathématiques 1",
        "Module_S1_2": "Algorithmique et C",
        "Module_S1_3": "Architecture des Ordinateurs",
        "Module_S1_4": "Électronique Appliquée",
        "Module_S1_5": "Systèmes d'Information",
        "Module_S2_1": "Mathématiques 2",
        "Module_S2_2": "Structures de Données",
        "Module_S2_3": "Programmation Orientée Objet",
        "Module_S2_4": "Bases de Données 1",
        "Module_S2_5": "Réseaux Informatiques",
    },
    "civil": {
        "Module_S1_1": "Résistance des Matériaux 1",
        "Module_S1_2": "Béton Armé 1",
        "Module_S1_3": "Mathématiques 1",
        "Module_S1_4": "Topographie 1",
        "Module_S1_5": "Matériaux de Construction",
        "Module_S2_1": "Mécanique des Sols 1",
        "Module_S2_2": "Hydraulique 1",
        "Module_S2_3": "Mathématiques 2",
        "Module_S2_4": "Dessin Technique",
        "Module_S2_5": "Informatique Appliquée",
    },
    "industriel": {
        "Module_S1_1": "Mathématiques 1",
        "Module_S1_2": "Physique 1",
        "Module_S1_3": "Informatique Industrielle",
        "Module_S1_4": "Mécanique Générale",
        "Module_S1_5": "Résistance des Matériaux 1",
        "Module_S2_1": "Mathématiques 2",
        "Module_S2_2": "Physique 2",
        "Module_S2_3": "Électronique Industrielle",
        "Module_S2_4": "Thermodynamique",
        "Module_S2_5": "Matériaux Industriels",
    },
    "isic": {
        "Module_S1_1": "Mathématiques 1",
        "Module_S1_2": "Algorithmique et C",
        "Module_S1_3": "Architecture des Ordinateurs",
        "Module_S1_4": "Électronique Appliquée",
        "Module_S1_5": "Théorie du Signal",
        "Module_S2_1": "Mathématiques 2",
        "Module_S2_2": "Structures de Données",
        "Module_S2_3": "Programmation Orientée Objet",
        "Module_S2_4": "Bases de Données 1",
        "Module_S2_5": "Réseaux Informatiques",
    },
    "gee": {
        "Module_S1_1": "Mathématiques 1",
        "Module_S1_2": "Circuits Électriques",
        "Module_S1_3": "Électronique de Base",
        "Module_S1_4": "Physique des Composants",
        "Module_S1_5": "Informatique de Base",
        "Module_S2_1": "Mathématiques 2",
        "Module_S2_2": "Électromagnétisme",
        "Module_S2_3": "Machines Électriques 1",
        "Module_S2_4": "Électronique de Puissance 1",
        "Module_S2_5": "Automatique 1",
    },
    "ccn": {
        "Module_S1_1": "Mathématiques 1",
        "Module_S1_2": "Algorithmique et C",
        "Module_S1_3": "Architecture des Ordinateurs",
        "Module_S1_4": "Électronique Appliquée",
        "Module_S1_5": "Introduction à la Cybersécurité",
        "Module_S2_1": "Mathématiques 2",
        "Module_S2_2": "Structures de Données",
        "Module_S2_3": "Programmation Orientée Objet",
        "Module_S2_4": "Bases de Données 1",
        "Module_S2_5": "Réseaux Informatiques",
    }
}

def get_real_module_name(filiere_key: str, generic_name: str) -> str:
    """Retourne le vrai nom du module si disponible, sinon le nom générique."""
    filiere_key = filiere_key.lower()
    if filiere_key in FILIERE_MODULES_1A:
        return FILIERE_MODULES_1A[filiere_key].get(generic_name, generic_name)
    return generic_name
