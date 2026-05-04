import api from "./api";

// GET /v2/students/ — Liste filtrée selon le rôle
export const getStudents = async () => {
  const res = await api.get("/v2/students/");
  return res.data;
};

// GET /v2/students/{id}/stats — Données complètes d'un étudiant
export const getStudent = async (id) => {
  const res = await api.get(`/v2/students/${id}/stats`);
  // Adapter la structure retournée
  const data = res.data;
  return {
    id: data.etudiant?.id,
    nom: data.etudiant?.nom,
    prenom: data.etudiant?.prenom,
    filiere: data.etudiant?.filiere,
    annee: data.etudiant?.annee,
    cne: data.etudiant?.cne,
    // Moyennes depuis les stats
    Moyenne_S1: data.moyennes_par_semestre?.S1 || null,
    Moyenne_S2: data.moyennes_par_semestre?.S2 || null,
    Moyenne_Annuelle: data.moyennes_par_semestre
      ? Object.values(data.moyennes_par_semestre).reduce((a, b) => a + b, 0) /
        Object.values(data.moyennes_par_semestre).length
      : null,
  };
};

// GET /grades/student/{id}
export const getStudentGrades = async (studentId) => {
  const res = await api.get(`/grades/student/${studentId}`);
  return res.data;
};

// GET /predictions/student/{id}
export const getStudentPredictions = async (studentId) => {
  try {
    const res = await api.get(`/predictions/student/${studentId}`);
    return res.data;
  } catch {
    return [];
  }
};

// POST /predictions/ — Lancer une prédiction manuellement
export const createPrediction = async (data) => {
  const res = await api.post("/predictions/", data);
  return res.data;
};

// POST /predictions/ml/predict — Prédiction ML réelle
export const predictML = async (features) => {
  try {
    const response = await api.post("/predictions/ml/predict", features);
    return response.data;
  } catch (error) {
    console.error("Erreur predictML:", error);
    return null;
  }
};

export const predict3A = async (features) => {
  try {
    const response = await api.post("/predictions/ml/predict-3a", features);
    return response.data;
  } catch (error) {
    console.error("Erreur predict3A:", error);
    return null;
  }
};
export const predictML3A = async (data) => {
  const res = await api.post("/predictions/ml/predict-3a", data);
  return res.data;
};

// POST /predictions/ml/batch — Prédiction par lot
export const predictMLBatch = async (students) => {
  const res = await api.post("/predictions/ml/batch", { students });
  return res.data;
};

// GET /predictions/ml/metriques
export const getModelMetrics = async () => {
  const res = await api.get("/predictions/ml/metriques");
  return res.data;
};

// GET /predictions/dashboard/couleurs
export const getPredictionColors = async () => {
  const res = await api.get("/predictions/dashboard/couleurs");
  return res.data;
};