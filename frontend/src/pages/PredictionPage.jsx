import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  RadialBarChart, RadialBar, ResponsiveContainer, PolarAngleAxis,
  BarChart, Bar, XAxis, YAxis, Tooltip, Cell
} from "recharts";
import Layout from "../components/Layout";
import {
  getStudents, getStudent,
  getStudentPredictions, getStudentGrades,
  predictML, predict3A
} from "../services/predictionService";


const STATUS_CONFIG = {
  VERT: {
    label: "RÉUSSITE (>=12)", color: "#16a34a", bg: "#f0fdf4",
    border: "#bbf7d0", badgeBg: "#dcfce7", badgeColor: "#15803d",
    icon: "🎯", title: "Excellent Profil",
    desc: "Réussite probable avec une note ≥ 12/20.",
  },
  JAUNE: {
    label: "MOYEN (11-12)", color: "#d97706", bg: "#fffbeb",
    border: "#fde68a", badgeBg: "#fef3c7", badgeColor: "#b45309",
    icon: "⚠️", title: "Passable / Moyen",
    desc: "L'étudiant est entre 11 et 12, un suivi est conseillé.",
  },
  ROUGE: {
    label: "ÉCHEC (<11)", color: "#dc2626", bg: "#fff1f2",
    border: "#fecaca", badgeBg: "#fee2e2", badgeColor: "#b91c1c",
    icon: "🚨", title: "Risque d'échec",
    desc: "Note prédite inférieure à 11/20. Intervention urgente.",
  },
};

const FILIERES_MODULES = {
  "CCN": {
    "S1": ["Mathématiques 1", "Réseaux et Protocoles", "Cryptographie Fondamentale", "Systèmes d'Exploitation", "Programmation Python", "Anglais Technique 1", "Français Professionnel 1"],
    "S2": ["Mathématiques 2", "Sécurité des Réseaux", "Architecture Sécurisée", "Bases de Données", "Analyse des Vulnérabilités", "Anglais Technique 2", "Français Professionnel 2"],
    "S3": ["Cryptographie Avancée", "Sécurité Web", "Mathématiques 3", "Forensique Numérique", "Systèmes Embarqués Sécurisés", "Anglais Technique 3", "Français Professionnel 3"],
    "S4": ["Pentest et Ethical Hacking", "Sécurité Cloud", "Mathématiques 4", "Gestion des Incidents", "Conformité et RGPD", "Anglais Technique 4", "Français Professionnel 4"],
    "PFA": "PFA 2", "PFA_2A": "PFA 4"
  },
  "G2E": {
    "S1": ["Mathématiques 1", "Électronique Analogique", "Circuits Électriques", "Physique Électrique", "Systèmes Numériques", "Anglais Technique 1", "Français Professionnel 1"],
    "S2": ["Mathématiques 2", "Électronique de Puissance", "Machines Électriques", "Automatique 1", "Électromagnétisme", "Anglais Technique 2", "Français Professionnel 2"],
    "S3": ["Automatique 2", "Électronique Embarquée", "Mathématiques 3", "Traitement du Signal", "Énergie Renouvelable", "Anglais Technique 3", "Français Professionnel 3"],
    "S4": ["Commande des Machines", "Instrumentation", "Mathématiques 4", "Réseaux Électriques", "Maintenance Industrielle", "Anglais Technique 4", "Français Professionnel 4"],
    "PFA": "PFA 2", "PFA_2A": "PFA 4"
  },
  "GC": {
    "S1": ["Résistance des Matériaux 1", "Béton Armé 1", "Mathématiques 1", "Topographie 1", "Matériaux de Construction", "Anglais Technique 1", "Français Professionnel 1"],
    "S2": ["Mécanique des Sols 1", "Hydraulique 1", "Mathématiques 2", "Dessin Technique", "Informatique Appliquée", "Anglais Technique 2", "Français Professionnel 2"],
    "S3": ["Béton Armé 2", "Structures Métalliques", "Mathématiques 3", "Mécanique des Fluides", "Géologie Appliquée", "Anglais Technique 3", "Français Professionnel 3"],
    "S4": ["Fondations", "Routes et Chaussées", "Mathématiques 4", "Génie Parasismique", "Assainissement", "Anglais Technique 4", "Français Professionnel 4"],
    "PFA": "PFA 2", "PFA_2A": "PFA 4"
  },
  "GInd": {
    "S1": ["Mathématiques 1", "Physique 1", "Informatique Industrielle", "Mécanique Générale", "Résistance des Matériaux 1", "Anglais Technique 1", "Français Professionnel 1"],
    "S2": ["Mathématiques 2", "Physique 2", "Électronique Industrielle", "Thermodynamique", "Matériaux Industriels", "Anglais Technique 2", "Français Professionnel 2"],
    "S3": ["Automatique 1", "Électrotechnique", "Mathématiques 3", "Procédés de Fabrication", "Résistance des Matériaux 2", "Anglais Technique 3", "Français Professionnel 3"],
    "S4": ["Automatique 2", "Gestion de Production", "Mathématiques 4", "Maintenance Industrielle", "Métrologie", "Anglais Technique 4", "Français Professionnel 4"],
    "PFA": "PFA 2", "PFA_2A": "PFA 4"
  },
  "ISIC": {
    "S1": ["Mathématiques 1", "Algorithmique et Prog.", "Architecture des Ord.", "Électronique Numérique", "Réseaux Informatiques 1", "Anglais Technique 1", "Français Professionnel 1"],
    "S2": ["Mathématiques 2", "Structures de Données", "Systèmes d'Exploitation", "Bases de Données", "Réseaux Informatiques 2", "Anglais Technique 2", "Français Professionnel 2"],
    "S3": ["Développement Web", "Sécurité Informatique", "Mathématiques 3", "Programmation Orientée Objet", "Systèmes Embarqués", "Anglais Technique 3", "Français Professionnel 3"],
    "S4": ["Intelligence Artificielle", "Cloud Computing", "Mathématiques 4", "DevOps et CI/CD", "Génie Logiciel", "Anglais Technique 4", "Français Professionnel 4"],
    "PFA": "PFA 2", "PFA_2A": "PFA 4"
  },
  "GI": {
    "S1": ["Mathématiques 1", "Algorithmique et C", "Architecture des Ordinateurs", "Électronique Appliquée", "Systèmes d'Information", "Anglais Technique 1", "Français Professionnel 1"],
    "S2": ["Mathématiques 2", "Structures de Données", "Programmation Orientée Objet", "Bases de Données 1", "Réseaux Informatiques", "Anglais Technique 2", "Français Professionnel 2"],
    "S3": ["Génie Logiciel", "Systèmes d'Exploitation", "Mathématiques 3", "Bases de Données 2", "Développement Web", "Anglais Technique 3", "Français Professionnel 3"],
    "S4": ["Intelligence Artificielle", "Sécurité Informatique", "Mathématiques 4", "Cloud et Virtualisation", "Gestion de Projet IT", "Anglais Technique 4", "Français Professionnel 4"],
    "PFA": "PFA 2", "PFA_2A": "PFA 4"
  }
};

const FILIERE_CODES = {
  ISIC: 1, CCN: 2, G2E: 3, GC: 4, GInd: 5, GI: 6,
};

const GaugeChart = ({ value, color }) => {
  const pct = Math.round((value || 0) * 100);
  return (
    <div className="relative flex items-center justify-center" style={{ height: 160 }}>
      <ResponsiveContainer width="100%" height={160}>
        <RadialBarChart cx="50%" cy="75%" innerRadius="70%" outerRadius="100%"
          startAngle={180} endAngle={0} data={[{ value: pct, fill: color }]}>
          <PolarAngleAxis type="number" domain={[0, 100]} tick={false} />
          <RadialBar dataKey="value" cornerRadius={8} background={{ fill: "#f1f5f9" }} />
        </RadialBarChart>
      </ResponsiveContainer>
      <div className="absolute bottom-2 text-center">
        <p className="text-3xl font-bold" style={{ color }}>{pct}%</p>
        <p className="text-xs text-gray-400">Probabilité</p>
      </div>
    </div>
  );
};

const CustomTooltip = ({ active, payload }) => {
  if (active && payload?.length) {
    return (
      <div className="bg-white border border-gray-200 rounded-xl px-3 py-2 text-xs shadow-lg">
        <p className="font-semibold text-gray-700">{payload[0].payload.label}</p>
        <p style={{ color: payload[0].fill }}>Note: <strong>{payload[0].value}/20</strong></p>
      </div>
    );
  }
  return null;
};

// Helper global pour trouver une note avec tolérance sur le nom
const findGrade = (rawGrades, name, semester = null) => {
  if (!rawGrades || !name) return null;
  if (rawGrades[name] !== undefined) return rawGrades[name];
  
  // Normalisation du nom recherché
  const clean = name.toLowerCase()
    .replace(/[0-9]/g, "")
    .split(" et ")[0]
    .split("(")[0]
    .trim();

  // 1. Recherche par correspondance partielle
  const match = Object.keys(rawGrades).find(k => {
    const kClean = k.toLowerCase().replace(/[0-9]/g, "").trim();
    return kClean.includes(clean) || clean.includes(kClean);
  });
  
  if (match) return rawGrades[match];

  // 2. Recherche spécifique pour les langues et PFA
  if (name.includes("Anglais")) {
    const k = Object.keys(rawGrades).find(x => x.includes("Anglais"));
    if (k) return rawGrades[k];
  }
  if (name.includes("Français")) {
    const k = Object.keys(rawGrades).find(x => x.includes("Francais") || x.includes("Français"));
    if (k) return rawGrades[k];
  }
  if (name.includes("PFA")) {
    const k = Object.keys(rawGrades).find(x => x.includes("PFA"));
    if (k) return rawGrades[k];
  }

  return null;
};

const GradesBarChart = ({ grades, semester, filiere }) => {
  const semKey = `S${semester}`;
  const modules = FILIERES_MODULES[filiere]?.[semKey] || FILIERES_MODULES["ISIC"][semKey] || [];
  
  const data = modules.map((m) => {
    const note = findGrade(grades, m, semester);

    return {
      label: m.length > 20 ? m.substring(0, 17) + "..." : m,
      fullLabel: m,
      note: note,
      fill: note === null ? "#e5e7eb"
        : note >= 14 ? "#16a34a"
        : note >= 10 ? "#d97706"
        : "#dc2626",
    };
  }).filter((d) => d.note !== null);

  if (!data.length) return (
    <p className="text-xs text-gray-400 text-center py-8">Aucune note disponible</p>
  );

  return (
    <ResponsiveContainer width="100%" height={160}>
      <BarChart data={data} barSize={16}>
        <XAxis dataKey="label" tick={{ fontSize: 9, fill: "#9ca3af" }} axisLine={false} tickLine={false} />
        <YAxis domain={[0, 20]} tick={{ fontSize: 9, fill: "#9ca3af" }} axisLine={false} tickLine={false} />
        <Tooltip content={<CustomTooltip />} cursor={{ fill: "rgba(0,0,0,0.03)" }} />
        <Bar dataKey="note" radius={[3, 3, 0, 0]}>
          {data.map((entry, i) => <Cell key={i} fill={entry.fill} />)}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
};

const PredictionPage = () => {
  const [students, setStudents] = useState([]);
  const [selectedId, setSelectedId] = useState("");
  const [student, setStudent] = useState(null);
  const [predictions, setPredictions] = useState({});
  const [prediction3A, setPrediction3A] = useState(null);
  const [grades, setGrades] = useState(null);
  const [loading, setLoading] = useState(false);
  const [loadingStudents, setLoadingStudents] = useState(true);
  const [search, setSearch] = useState("");
  const [showResults, setShowResults] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    getStudents()
      .then(setStudents)
      .catch(() => setError("Impossible de charger les étudiants."))
      .finally(() => setLoadingStudents(false));
  }, []);

  const runPrediction = async (currentGrades, currentStudent) => {
    setLoading(true);
    setError("");
    try {
      const filiere = currentStudent.filiere?.toUpperCase() || "ISIC";
      const modulesMapping = FILIERES_MODULES[filiere] || FILIERES_MODULES["ISIC"];
      
      const features1A = {
        Absences_S1: currentGrades["Absences_S1"] || 0,
        Absences_S2: currentGrades["Absences_S2"] || 0,
        Redoublant: currentStudent.Redoublant || 0,
        Modules_Non_Valides: currentStudent.Modules_Non_Valides || 0,
        Filiere_Code: FILIERE_CODES[filiere] || FILIERE_CODES["ISIC"] || 1,
      };

      modulesMapping.S1.slice(0, 5).forEach((m, i) => {
        features1A[`Module_S1_${i + 1}`] = findGrade(currentGrades, m) || 0;
      });
      features1A.Anglais_Tech_1 = findGrade(currentGrades, modulesMapping.S1[5]) || 0;
      features1A.Francais_Pro_1 = findGrade(currentGrades, modulesMapping.S1[6]) || 0;

      modulesMapping.S2.slice(0, 5).forEach((m, i) => {
        features1A[`Module_S2_${i + 1}`] = findGrade(currentGrades, m) || 0;
      });
      features1A.Anglais_Tech_2 = findGrade(currentGrades, modulesMapping.S2[5]) || 0;
      features1A.Francais_Pro_2 = findGrade(currentGrades, modulesMapping.S2[6]) || 0;
      features1A.PFA_2 = findGrade(currentGrades, modulesMapping.PFA) || 0;

      const notesS1Values = [
        features1A.Module_S1_1, features1A.Module_S1_2, features1A.Module_S1_3,
        features1A.Module_S1_4, features1A.Module_S1_5,
        features1A.Anglais_Tech_1, features1A.Francais_Pro_1,
      ].filter(n => n > 0);
      features1A.Moyenne_S1 = notesS1Values.length ? (notesS1Values.reduce((a, b) => a + b, 0) / notesS1Values.length) : 10;

      const notesS2Values = [
        features1A.Module_S2_1, features1A.Module_S2_2, features1A.Module_S2_3,
        features1A.Module_S2_4, features1A.Module_S2_5,
        features1A.Anglais_Tech_2, features1A.Francais_Pro_2, features1A.PFA_2,
      ].filter(n => n > 0);
      features1A.Moyenne_S2 = notesS2Values.length ? (notesS2Values.reduce((a, b) => a + b, 0) / notesS2Values.length) : 10;
      features1A.Moyenne_Annuelle = (features1A.Moyenne_S1 + features1A.Moyenne_S2) / 2;

      const features2A = {
        Absences_S3: currentGrades["Absences_S3"] || 0,
        Absences_S4: currentGrades["Absences_S4"] || 0,
        Redoublant_2A: currentGrades["Redoublant_2A"] || 0,
      };
      
      const beFiliere = filiere.toLowerCase() === "gi" ? "ite" 
                     : filiere.toLowerCase() === "g2e" ? "gee"
                     : filiere.toLowerCase() === "gc" ? "civil"
                     : filiere.toLowerCase() === "gind" ? "industriel"
                     : filiere.toLowerCase();

      const [mlResult, result3A] = await Promise.all([
        predictML({ ...features1A, student_id: currentStudent.id || 0, modele_utilise: "RandomForest" }),
        predict3A({ 
          ...features1A, 
          ...features2A, 
          student_id: currentStudent.id || 0, 
          filiere: beFiliere,
          modele_utilise: "RandomForest" 
        })
      ]);

      const predsMap = {};
      if (mlResult) predsMap["RandomForest"] = mlResult;
      setPredictions(predsMap);
      setPrediction3A(result3A);
    } catch (err) {
      setError(`Erreur de prédiction: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleSelect = async (id) => {
    if (!id) return;
    setSelectedId(id);
    setLoading(true);
    setError("");
    setPredictions({});
    setPrediction3A(null);
    setGrades(null);
    setStudent(null);

    try {
      const [studentData, gradesData, predsData] = await Promise.all([
        getStudent(id),
        getStudentGrades(id).catch(() => []),
        getStudentPredictions(id).catch(() => []),
      ]);

      setStudent(studentData);
      if (!studentData) throw new Error("Student data not found");
      
      const rawGrades = {};
      if (Array.isArray(gradesData)) {
        gradesData.forEach((g) => { rawGrades[g.matiere] = g.note; });
      } else if (gradesData && typeof gradesData === "object") {
        Object.values(gradesData).forEach((ms) => {
          if (ms && typeof ms === "object") {
            Object.entries(ms).forEach(([m, n]) => { rawGrades[m] = n; });
          }
        });
      }
      setGrades(rawGrades);
      
      await runPrediction(rawGrades, studentData);

    } catch (err) {
      console.error("Erreur handleSelect:", err);
      setError(`Erreur lors du chargement: ${err.message || "Problème serveur"}`);
    } finally {
      setLoading(false);
    }
  };

  const filteredStudents = students.filter((s) =>
    `${s.nom} ${s.prenom} ${s.cne}`.toLowerCase().includes(search.toLowerCase())
  );

  const activePred = predictions["RandomForest"] || Object.values(predictions)[0];
  const activeCfg = activePred ? STATUS_CONFIG[activePred.statut_couleur] : null;

  return (
    <Layout>
      <div className="min-h-full p-6 space-y-5">
        <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }}>
          <h1 className="text-2xl font-bold text-gray-800">Prédiction Individuelle</h1>
          <p className="text-sm text-gray-400 mt-0.5">Analysez la réussite d'un étudiant avec notre modèle ML prédictif</p>
        </motion.div>

        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}
          className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
          <h2 className="text-sm font-semibold text-gray-700 mb-3">Sélectionner un étudiant</h2>
          <div className="flex flex-col sm:flex-row gap-3">
            <div className="relative flex-1">
              <div className="relative">
                <svg className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
                <input 
                  value={search} 
                  onChange={(e) => { setSearch(e.target.value); setShowResults(true); }}
                  onFocus={() => setShowResults(true)}
                  placeholder="Rechercher par nom, prénom, CNE..."
                  className="w-full pl-9 pr-4 py-2.5 border border-gray-200 rounded-xl text-sm text-gray-700 bg-gray-50 outline-none focus:border-blue-400 focus:bg-white transition-all" 
                />
              </div>

              <AnimatePresence>
                {showResults && search.length >= 1 && (
                  <motion.div 
                    initial={{ opacity: 0, y: 5 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: 5 }}
                    className="absolute left-0 right-0 top-full mt-2 bg-white border border-gray-100 rounded-xl shadow-xl z-50 max-h-64 overflow-y-auto"
                  >
                    {filteredStudents.length > 0 ? (
                      filteredStudents.map(s => (
                        <div 
                          key={s.id}
                          onClick={() => {
                            handleSelect(s.id);
                            setSearch(`${s.prenom} ${s.nom}`);
                            setShowResults(false);
                          }}
                          className="px-4 py-3 hover:bg-gray-50 cursor-pointer flex items-center justify-between group border-b border-gray-50 last:border-0"
                        >
                          <div>
                            <p className="text-sm font-bold text-gray-800">{s.prenom} {s.nom}</p>
                            <p className="text-[10px] text-gray-400 uppercase font-bold">{s.filiere} • {s.cne}</p>
                          </div>
                          <div className="w-6 h-6 rounded-lg bg-blue-50 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
                            <svg className="w-3 h-3 text-blue-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                            </svg>
                          </div>
                        </div>
                      ))
                    ) : (
                      <div className="p-4 text-center text-gray-400 text-xs italic">Aucun résultat trouvé</div>
                    )}
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
            
            <select value={selectedId} onChange={(e) => handleSelect(e.target.value)}
              className="flex-1 border border-gray-200 rounded-xl px-3 py-2.5 text-sm text-gray-700 bg-gray-50 outline-none focus:border-blue-400 transition-all">
              <option value="">-- Choisir un étudiant --</option>
              {filteredStudents.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.prenom} {s.nom} — {s.filiere} ({s.cne})
                </option>
              ))}
            </select>
          </div>
          {loadingStudents && (
            <div className="text-xs text-gray-400 mt-2 flex items-center gap-1">
              <div className="w-3 h-3 border border-blue-300 border-t-blue-500 rounded-full animate-spin" />
              Chargement...
            </div>
          )}
        </motion.div>

        {loading && (
          <div className="flex flex-col items-center justify-center py-16">
            <div className="w-10 h-10 border-2 border-blue-200 border-t-blue-500 rounded-full animate-spin mb-3" />
            <p className="text-sm text-gray-400">Analyse ML en cours...</p>
          </div>
        )}

        {error && !loading && (
          <div className="bg-red-50 border border-red-200 rounded-xl p-4 text-sm text-red-500">
            {error}
          </div>
        )}

        <AnimatePresence>
          {student && !loading && (
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
              className="space-y-5">

              {/* Student info */}
              <div className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm flex items-center gap-4">
                <div className="w-12 h-12 rounded-xl flex items-center justify-center text-base font-bold text-white shrink-0"
                  style={{ background: "linear-gradient(135deg, #1e56a0, #e87722)" }}>
                  {(student.prenom?.[0] || "") + (student.nom?.[0] || "")}
                </div>
                <div className="flex-1">
                  <h2 className="text-base font-bold text-gray-800">{student.prenom} {student.nom}</h2>
                  <div className="flex flex-wrap gap-3 mt-1">
                    <span className="text-xs text-gray-500">CNE: <strong>{student.cne}</strong></span>
                    <span className="text-xs px-2 py-0.5 rounded-full font-semibold"
                      style={{ background: "#eff6ff", color: "#1e56a0" }}>
                      {student.filiere}
                    </span>
                    <span className="text-xs text-gray-500">Année {student.annee}</span>
                    <span className="text-xs text-gray-500">
                      Moy. S1: <strong>{student.Moyenne_S1 ?? "—"}/20</strong>
                    </span>
                    <span className="text-xs text-gray-500">
                      Moy. S2: <strong>{student.Moyenne_S2 ?? "—"}/20</strong>
                    </span>
                  </div>
                </div>
              </div>

              {!activePred && (
                <div className="bg-white border border-gray-200 rounded-xl p-8 shadow-sm text-center">
                  <div className="w-14 h-14 rounded-full bg-gray-100 flex items-center justify-center mx-auto mb-3">
                    <svg className="w-7 h-7 text-gray-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                    </svg>
                  </div>
                  <h3 className="text-sm font-semibold text-gray-600 mb-1">Prédiction non disponible</h3>
                  <p className="text-xs text-gray-400">
                    Aucune prédiction n'a pu être générée pour cet étudiant.
                  </p>
                </div>
              )}

              {activePred && activeCfg && (
                <div className="space-y-4">
                  <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
                    {/* Gauge */}
                    <div className="bg-white rounded-xl border-2 p-5 shadow-sm text-center"
                      style={{ borderColor: activeCfg.border, background: activeCfg.bg }}>
                      <div className="flex items-center justify-center gap-2 mb-2">
                        <span className="text-lg">{activeCfg.icon}</span>
                        <h3 className="text-sm font-bold" style={{ color: activeCfg.color }}>{activeCfg.title}</h3>
                      </div>
                      <GaugeChart value={activePred.probabilite} color={activeCfg.color} />
                      <span className="inline-block mt-2 px-4 py-1.5 rounded-full text-sm font-bold"
                        style={{ background: activeCfg.badgeBg, color: activeCfg.badgeColor }}>
                        {activeCfg.label}
                      </span>
                      
                      <div className="mt-4 flex flex-col gap-1">
                        <p className="text-sm text-gray-600">
                          Note Annuelle Prédite : <strong style={{ color: activeCfg.color }}>
                            {activePred.note_predite?.toFixed(2)}/20
                          </strong>
                        </p>
                        <p className="text-[10px] text-gray-400 font-medium">Réussite probable pour l'année en cours</p>
                      </div>

                      {/* Profil Comportemental */}
                      {activePred.profil_comportement && (
                        <div className="mt-4 pt-4 border-t border-gray-100 text-left">
                          <p className="text-[10px] text-gray-400 uppercase font-bold tracking-wider mb-2">Profil Comportemental</p>
                          <div className="flex items-center gap-2 mb-2">
                            <span className="text-sm font-bold text-gray-700">{activePred.profil_comportement.label}</span>
                            <span className={`text-[10px] px-1.5 py-0.5 rounded font-bold ${
                              activePred.profil_comportement.score_danger >= 2 ? "bg-red-100 text-red-600" : "bg-green-100 text-green-600"
                            }`}>
                              Danger: {activePred.profil_comportement.score_danger}/5
                            </span>
                          </div>
                          <ul className="space-y-1">
                            {activePred.profil_comportement.remarques.map((rem, idx) => (
                              <li key={idx} className="text-[10px] text-gray-500 leading-tight flex gap-1">
                                <span className="text-gray-300">•</span> {rem}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>

                    {/* Facteurs de risque */}
                    <div className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
                      <h3 className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
                        <svg className="w-4 h-4 text-orange-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                        </svg>
                        Facteurs de risque
                      </h3>
                      {activePred.facteurs_risque?.length ? (
                        <div className="space-y-2">
                          {activePred.facteurs_risque.map((f, i) => (
                            <div key={i} className="flex items-start gap-2 p-2 rounded-lg bg-orange-50 border border-orange-100">
                              <div className="w-1.5 h-1.5 rounded-full bg-orange-400 mt-1.5 shrink-0" />
                              <p className="text-xs text-gray-700">{f}</p>
                            </div>
                          ))}
                        </div>
                      ) : (
                        <p className="text-xs text-gray-400">Aucun facteur de risque détecté ✅</p>
                      )}
                    </div>

                    {/* Recommandations */}
                    <div className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
                      <h3 className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
                        <svg className="w-4 h-4 text-blue-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                        </svg>
                        Recommandations
                      </h3>
                      {activePred.recommandations?.length ? (
                        <div className="space-y-2">
                          {activePred.recommandations.map((r, i) => (
                            <div key={i} className="flex items-start gap-2">
                              <div className="w-5 h-5 rounded-full flex items-center justify-center text-xs font-bold shrink-0 mt-0.5"
                                style={{ background: activeCfg.badgeBg, color: activeCfg.badgeColor }}>
                                {i + 1}
                              </div>
                              <p className="text-xs text-gray-600">{r}</p>
                            </div>
                          ))}
                        </div>
                      ) : (
                        <p className="text-xs text-gray-400">Aucune recommandation disponible</p>
                      )}
                    </div>
                  </div>

                  {/* Prediction 3ème Année */}
                  {prediction3A && (
                    <div className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
                      <div className="flex items-center justify-between mb-4 pb-4 border-b border-gray-100">
                        <div>
                          <h3 className="text-base font-bold text-gray-800">Projection 3ème Année</h3>
                          <p className="text-xs text-gray-400 mt-0.5">Basé sur les prérequis et le profil académique actuel</p>
                        </div>
                        <div className="text-right">
                          <span className={`text-xs font-bold px-3 py-1 rounded-full ${
                            prediction3A.statut_global === "VERT" ? "bg-green-100 text-green-700" :
                            prediction3A.statut_global === "JAUNE" ? "bg-yellow-100 text-yellow-700" :
                            "bg-red-100 text-red-700"
                          }`}>
                            {prediction3A.statut_global === "VERT" ? "EXCELLENT" :
                             prediction3A.statut_global === "JAUNE" ? "À SURVEILLER" : "À RISQUE"}
                          </span>
                        </div>
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        {/* Modules list */}
                        <div className="space-y-3">
                          <h4 className="text-xs font-bold text-gray-500 uppercase">Validation par Module</h4>
                          <div className="space-y-2">
                            {Object.entries(prediction3A.modules_3A).map(([key, mod]) => (
                              <div key={key} className="p-3 rounded-lg border border-gray-100 bg-gray-50/50">
                                <div className="flex items-center justify-between mb-1">
                                  <div className="flex flex-col">
                                    <span className="text-sm font-medium text-gray-700">{mod.label_fr}</span>
                                    <span className="text-[10px] text-gray-400">{mod.raison}</span>
                                  </div>
                                  <div className="text-right">
                                    <div className={`text-sm font-bold ${mod.valide ? "text-green-600" : "text-red-600"}`}>
                                      {mod.score_final}/20
                                    </div>
                                    <div className="text-[10px] text-gray-400 font-bold uppercase">Note Prédite</div>
                                  </div>
                                </div>
                                <div className="flex items-center gap-3 mt-2">
                                  <div className="flex-1 h-1.5 bg-gray-200 rounded-full overflow-hidden">
                                    <div className="h-full transition-all" 
                                      style={{ width: `${mod.probabilite * 100}%`, backgroundColor: mod.valide ? "#16a34a" : "#dc2626" }} />
                                  </div>
                                  <span className="text-[10px] text-gray-500 font-bold w-12 text-right">
                                    {Math.round(mod.probabilite * 100)}% prob.
                                  </span>
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>

                        {/* Summary & Stats */}
                        <div className="space-y-4">
                          <div className="bg-blue-50 rounded-xl p-4 border border-blue-100">
                            <h4 className="text-xs font-bold text-blue-700 uppercase mb-2">Résumé Analytique</h4>
                            <p className="text-sm text-blue-900 leading-relaxed italic">
                              "{prediction3A.resume}"
                            </p>
                          </div>

                          <div className="grid grid-cols-2 gap-3">
                            <div className="p-3 rounded-xl bg-white border border-gray-100 shadow-sm">
                              <p className="text-[10px] text-gray-400 font-bold uppercase mb-1">Note S5 Estimée</p>
                              <p className="text-2xl font-bold text-gray-800">{prediction3A.note_s5_predite}/20</p>
                            </div>
                            <div className="p-3 rounded-xl bg-white border border-gray-100 shadow-sm">
                              <p className="text-[10px] text-gray-400 font-bold uppercase mb-1">Note PFE Estimée</p>
                              <p className="text-2xl font-bold text-gray-800">{prediction3A.note_pfe_predite}/20</p>
                            </div>
                            <div className="p-3 rounded-xl bg-white border border-gray-100 shadow-sm">
                              <p className="text-[10px] text-gray-400 font-bold uppercase mb-1">Taux de Validation</p>
                              <p className="text-2xl font-bold text-gray-800">{prediction3A.taux_validation}%</p>
                            </div>
                            <div className="p-3 rounded-xl bg-white border border-gray-100 shadow-sm">
                              <p className="text-[10px] text-gray-400 font-bold uppercase mb-1">Modules Valides</p>
                              <p className="text-2xl font-bold text-gray-800">{prediction3A.nb_valides}/{prediction3A.nb_total}</p>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Graphiques des notes */}
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                    <div className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
                      <div className="flex items-center justify-between mb-3">
                        <h3 className="text-sm font-semibold text-gray-700">Notes Semestre 1</h3>
                        <span className="text-xs text-gray-400">
                          Moy: <strong style={{ color: "#1e56a0" }}>
                            {student.Moyenne_S1 ?? "—"}/20
                          </strong>
                        </span>
                      </div>
                      <GradesBarChart grades={grades} semester={1} filiere={student.filiere} />
                    </div>
                    <div className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
                      <div className="flex items-center justify-between mb-3">
                        <h3 className="text-sm font-semibold text-gray-700">Notes Semestre 2</h3>
                        <span className="text-xs text-gray-400">
                          PFA: <strong style={{ color: "#1e56a0" }}>
                            {findGrade(grades, (FILIERES_MODULES[student.filiere] || FILIERES_MODULES["ISIC"]).PFA) ?? "—"}/20
                          </strong>
                        </span>
                      </div>
                      <GradesBarChart grades={grades} semester={2} filiere={student.filiere} />
                    </div>
                  </div>

                  {/* 2ème Année (Si données présentes) */}
                  {(grades?.Absences_S3 || grades?.Absences_S4 || student.annee >= 2) && (
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                      <div className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
                        <h3 className="text-sm font-semibold text-gray-700 mb-3">Notes Semestre 3</h3>
                        <GradesBarChart grades={grades} semester={3} filiere={student.filiere} />
                      </div>
                      <div className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
                        <h3 className="text-sm font-semibold text-gray-700 mb-3">Notes Semestre 4</h3>
                        <GradesBarChart grades={grades} semester={4} filiere={student.filiere} />
                      </div>
                    </div>
                  )}

                  {/* Tableau des notes */}
                  <div className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
                    <h3 className="text-sm font-semibold text-gray-700 mb-3">Détail complet des notes</h3>
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                      {[
                        { title: "Semestre 1", modules: (FILIERES_MODULES[student.filiere] || FILIERES_MODULES["ISIC"]).S1 },
                        { title: "Semestre 2", modules: (FILIERES_MODULES[student.filiere] || FILIERES_MODULES["ISIC"]).S2 },
                        { title: "Semestre 3", modules: (FILIERES_MODULES[student.filiere] || FILIERES_MODULES["ISIC"]).S3 },
                        { title: "Semestre 4", modules: (FILIERES_MODULES[student.filiere] || FILIERES_MODULES["ISIC"]).S4 },
                      ].filter(s => s.modules).map((sem) => (
                        <div key={sem.title} className="mb-4">
                          <p className="text-[10px] font-bold text-gray-500 uppercase tracking-wider mb-2">
                            {sem.title}
                          </p>
                          <table className="w-full">
                            <tbody>
                              {sem.modules.map((m) => {
                                const note = findGrade(grades, m);
                                if (note === null) return null;
                                const color = note >= 14 ? "#16a34a" : note >= 10 ? "#d97706" : "#dc2626";
                                const bg = note >= 14 ? "#dcfce7" : note >= 10 ? "#fef3c7" : "#fee2e2";
                                return (
                                  <tr key={m} className="border-b border-gray-50">
                                    <td className="py-1.5 text-xs text-gray-600">{m}</td>
                                    <td className="py-1.5 text-right">
                                      <span className="text-xs font-bold px-2 py-0.5 rounded-full"
                                        style={{ background: bg, color }}>
                                        {note?.toFixed(1) || "0.0"}/20
                                      </span>
                                    </td>
                                  </tr>
                                );
                              })}
                            </tbody>
                          </table>
                        </div>
                      ))}
                    </div>

                    {/* Résumé */}
                    <div className="mt-4 pt-4 border-t border-gray-100 grid grid-cols-2 sm:grid-cols-4 gap-3">
                      {[
                        { label: "Moyenne S1", value: student.Moyenne_S1 ? `${student.Moyenne_S1.toFixed(2)}/20` : "—" },
                        { label: "Moyenne S2", value: student.Moyenne_S2 ? `${student.Moyenne_S2.toFixed(2)}/20` : "—" },
                        { label: "Modules non validés", value: student.Modules_Non_Valides ?? "—" },
                        { label: "Redoublant", value: student.Redoublant ? "Oui" : "Non" },
                      ].map((item) => (
                        <div key={item.label} className="text-center p-3 bg-gray-50 rounded-xl">
                          <p className="text-[10px] text-gray-400 mb-1 uppercase font-bold">{item.label}</p>
                          <p className="text-sm font-bold text-gray-800">{item.value ?? "—"}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}
            </motion.div>
          )}
        </AnimatePresence>

        {!student && !loading && !error && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.3 }}
            className="flex flex-col items-center justify-center py-20 text-center">
            <div className="w-20 h-20 rounded-2xl bg-blue-50 flex items-center justify-center mx-auto mb-4">
              <svg className="w-10 h-10" style={{ color: "#1e56a0" }} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
              </svg>
            </div>
            <h3 className="text-base font-semibold text-gray-600 mb-2">Sélectionnez un étudiant</h3>
            <p className="text-sm text-gray-400 max-w-sm">
              Choisissez un étudiant pour analyser sa probabilité de réussite avec notre modèle ML
            </p>
          </motion.div>
        )}
      </div>
    </Layout>
  );
};

export default PredictionPage;