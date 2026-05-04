/**
 * Mapping des modules par filière pour l'interface utilisateur.
 * Permet d'afficher les vrais noms au lieu de Module_S1_1, etc.
 */

export const FILIERE_MODULES = {
  ite: {
    Mathematiques_1: "Mathématiques 1",
    Algorithmique_Prog: "Algorithmique et C",
    Architecture_Ord: "Architecture des Ordinateurs",
    Electronique_Num: "Électronique Appliquée",
    Reseaux_Info_1: "Systèmes d'Information",
    Mathematiques_2: "Mathématiques 2",
    Structures_Donnees: "Structures de Données",
    Systemes_Exploitation: "Prog. Orientée Objet",
    Bases_Donnees: "Bases de Données 1",
    Reseaux_Info_2: "Réseaux Informatiques",
  },
  civil: {
    Mathematiques_1: "RDM 1",
    Algorithmique_Prog: "Béton Armé 1",
    Architecture_Ord: "Mathématiques 1",
    Electronique_Num: "Topographie 1",
    Reseaux_Info_1: "Matériaux de Construction",
    Mathematiques_2: "Mécanique des Sols 1",
    Structures_Donnees: "Hydraulique 1",
    Systemes_Exploitation: "Mathématiques 2",
    Bases_Donnees: "Dessin Technique",
    Reseaux_Info_2: "Informatique Appliquée",
  },
  industriel: {
    Mathematiques_1: "Mathématiques 1",
    Algorithmique_Prog: "Physique 1",
    Architecture_Ord: "Informatique Industrielle",
    Electronique_Num: "Mécanique Générale",
    Reseaux_Info_1: "RDM 1",
    Mathematiques_2: "Mathématiques 2",
    Structures_Donnees: "Physique 2",
    Systemes_Exploitation: "Électronique Ind.",
    Bases_Donnees: "Thermodynamique",
    Reseaux_Info_2: "Matériaux Industriels",
  },
  isic: {
    Mathematiques_1: "Mathématiques 1",
    Algorithmique_Prog: "Algorithmique et C",
    Architecture_Ord: "Archi. Ordinateurs",
    Electronique_Num: "Électronique Appliquée",
    Reseaux_Info_1: "Théorie du Signal",
    Mathematiques_2: "Mathématiques 2",
    Structures_Donnees: "Structures de Données",
    Systemes_Exploitation: "Prog. Orientée Objet",
    Bases_Donnees: "Bases de Données 1",
    Reseaux_Info_2: "Réseaux Informatiques",
  },
  gee: {
    Mathematiques_1: "Mathématiques 1",
    Algorithmique_Prog: "Circuits Électriques",
    Architecture_Ord: "Électronique de Base",
    Electronique_Num: "Physique Composants",
    Reseaux_Info_1: "Informatique de Base",
    Mathematiques_2: "Mathématiques 2",
    Structures_Donnees: "Électromagnétisme",
    Systemes_Exploitation: "Machines Élec. 1",
    Bases_Donnees: "Élec. Puissance 1",
    Reseaux_Info_2: "Automatique 1",
  },
  ccn: {
    Mathematiques_1: "Mathématiques 1",
    Algorithmique_Prog: "Algorithmique et C",
    Architecture_Ord: "Archi. Ordinateurs",
    Electronique_Num: "Électronique Appliquée",
    Reseaux_Info_1: "Intro Cybersécurité",
    Mathematiques_2: "Mathématiques 2",
    Structures_Donnees: "Structures de Données",
    Systemes_Exploitation: "Prog. Orientée Objet",
    Bases_Donnees: "Bases de Données 1",
    Reseaux_Info_2: "Réseaux Informatiques",
  }
};

export const getModuleLabel = (filiere, moduleKey) => {
  const f = (filiere || "ite").toLowerCase();
  // Trouver la clé de filière correspondante
  let key = "ite";
  if (f.includes("civil")) key = "civil";
  else if (f.includes("industriel")) key = "industriel";
  else if (f.includes("isic")) key = "isic";
  else if (f.includes("gee") || f.includes("electrique")) key = "gee";
  else if (f.includes("ccn") || f.includes("cyber")) key = "ccn";
  else if (f.includes("ite") || f.includes("info")) key = "ite";

  const labels = FILIERE_MODULES[key] || FILIERE_MODULES.ite;
  
  // Mapping interne vers les clés utilisées dans l'interface
  const internalMap = {
    "Module_S1_1": "Mathematiques_1",
    "Module_S1_2": "Algorithmique_Prog",
    "Module_S1_3": "Architecture_Ord",
    "Module_S1_4": "Electronique_Num",
    "Module_S1_5": "Reseaux_Info_1",
    "Module_S2_1": "Mathematiques_2",
    "Module_S2_2": "Structures_Donnees",
    "Module_S2_3": "Systemes_Exploitation",
    "Module_S2_4": "Bases_Donnees",
    "Module_S2_5": "Reseaux_Info_2",
  };

  const actualKey = internalMap[moduleKey] || moduleKey;
  
  return labels[actualKey] || actualKey.replace(/_/g, " ");
};
