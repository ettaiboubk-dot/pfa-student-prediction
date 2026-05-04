import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip,
  ResponsiveContainer, CartesianGrid, Legend, Cell,
  RadarChart, Radar, PolarGrid, PolarAngleAxis
} from "recharts";
import Layout from "../components/Layout";
import api from "../services/api";

const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload?.length) {
    return (
      <div className="bg-white border border-gray-200 rounded-xl px-3 py-2.5 text-xs shadow-lg">
        {label && <p className="font-bold text-gray-700 mb-1">{label}</p>}
        {payload.map((p, i) => (
          <div key={i} className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full" style={{ background: p.color || p.fill }} />
            <span className="text-gray-600">{p.name}: <strong>{p.value}</strong></span>
          </div>
        ))}
      </div>
    );
  }
  return null;
};

const StatCard = ({ label, value, sub, color, icon, delay }) => (
  <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }}
    transition={{ delay, duration: 0.4 }}
    className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm"
    style={{ borderLeftWidth: 4, borderLeftColor: color }}>
    <div className="flex items-start justify-between">
      <div>
        <p className="text-xs text-gray-400 uppercase tracking-wider mb-1">{label}</p>
        <p className="text-3xl font-bold text-gray-800">{value}</p>
        <p className="text-xs mt-1 font-medium" style={{ color }}>{sub}</p>
      </div>
      <div className="p-2.5 rounded-xl" style={{ background: color + "18" }}>
        <span style={{ color }}>{icon}</span>
      </div>
    </div>
  </motion.div>
);

const AnalysisPage = () => {
  const [stats, setStats] = useState(null);
  const [analysis, setAnalysis] = useState(null);

  useEffect(() => {
    api.get("/dashboard/stats")
      .then((res) => setStats(res.data))
      .catch(() => setStats({ total_etudiants: 0, taux_reussite: 0, taux_moyen: 0, taux_risque: 0 }));

    api.get("/dashboard/analysis")
      .then((res) => setAnalysis(res.data))
      .catch(() => setAnalysis(null));
  }, []);

  const filiereStats = analysis?.filiere_stats || [];
  const moduleAvg = analysis?.module_averages || [];
  const radarData = analysis?.radar_data || [];
  const absencesData = analysis?.absences_data || [];
  const correlationData = analysis?.correlation_data || [];

  return (
    <Layout>
      <div className="min-h-full p-6 space-y-6">
        <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }}
          className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-gray-800">Visualisation et Analyse</h1>
            <p className="text-sm text-gray-400 mt-0.5">Statistiques detaillees basees sur les donnees reelles</p>
          </div>
        </motion.div>

        <div className="grid grid-cols-2 xl:grid-cols-4 gap-4">
          <StatCard delay={0.05} color="#1e56a0" label="Total Etudiants" value={stats?.total_etudiants || 0} sub="Toutes filieres"
            icon={<svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" /></svg>} />
          <StatCard delay={0.1} color="#16a34a" label="Taux Reussite" value={`${stats?.taux_reussite || 0}%`} sub="Predictions ML"
            icon={<svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>} />
          <StatCard delay={0.15} color="#d97706" label="Taux Moyen" value={`${stats?.taux_moyen || 0}%`} sub="Suivi recommande"
            icon={<svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" /></svg>} />
          <StatCard delay={0.2} color="#dc2626" label="Taux Risque" value={`${stats?.taux_risque || 0}%`} sub="Intervention necessaire"
            icon={<svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636" /></svg>} />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }}
            className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
            <h2 className="text-sm font-semibold text-gray-700 mb-4">Repartition par filiere</h2>
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={filiereStats.length > 0 ? filiereStats : []} barSize={20}>
                <XAxis dataKey="filiere" tick={{ fontSize: 11, fill: "#9ca3af" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: "#9ca3af" }} axisLine={false} tickLine={false} />
                <Tooltip content={<CustomTooltip />} cursor={{ fill: "rgba(0,0,0,0.03)" }} />
                <Legend formatter={(v) => <span className="text-xs text-gray-500">{v}</span>} />
                <Bar dataKey="reussite" name="Réussite (>=12)" stackId="a" fill="#16a34a" />
                <Bar dataKey="moyen"    name="Moyen (10-12)"    stackId="a" fill="#d97706" />
                <Bar dataKey="risque"   name="À risque (<10)"   stackId="a" fill="#dc2626" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </motion.div>

          <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.35 }}
            className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
            <h2 className="text-sm font-semibold text-gray-700 mb-4">Moyenne par module</h2>
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={moduleAvg.length > 0 ? moduleAvg : []} barSize={14} layout="vertical">
                <XAxis type="number" domain={[0, 20]} tick={{ fontSize: 10, fill: "#9ca3af" }} axisLine={false} tickLine={false} />
                <YAxis type="category" dataKey="module" tick={{ fontSize: 10, fill: "#6b7280" }} axisLine={false} tickLine={false} width={65} />
                <Tooltip content={<CustomTooltip />} cursor={{ fill: "rgba(0,0,0,0.03)" }} />
                <Bar dataKey="moyenne" name="Moyenne" radius={[0, 4, 4, 0]}>
                  {moduleAvg.map((entry, i) => (
                    <Cell key={i} fill={entry.moyenne >= 14 ? "#16a34a" : entry.moyenne >= 10 ? "#d97706" : "#dc2626"} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </motion.div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4 }}
            className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
            <h2 className="text-sm font-semibold text-gray-700 mb-4">Profil academique moyen (promotion)</h2>
            <ResponsiveContainer width="100%" height={250}>
              <RadarChart data={radarData.length > 0 ? radarData : []}>
                <PolarGrid stroke="#f1f5f9" />
                <PolarAngleAxis dataKey="subject" tick={{ fontSize: 11, fill: "#9ca3af" }} />
                <Radar dataKey="score" name="Moyenne" stroke="#1e56a0" fill="#1e56a0" fillOpacity={0.15} strokeWidth={2} />
                <Tooltip content={<CustomTooltip />} />
              </RadarChart>
            </ResponsiveContainer>
          </motion.div>

          <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.45 }}
            className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
            <h2 className="text-sm font-semibold text-gray-700 mb-4">Distribution des absences</h2>
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={absencesData.length > 0 ? absencesData : []} barSize={40}>
                <XAxis dataKey="range" tick={{ fontSize: 11, fill: "#9ca3af" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: "#9ca3af" }} axisLine={false} tickLine={false} />
                <Tooltip content={<CustomTooltip />} cursor={{ fill: "rgba(0,0,0,0.03)" }} />
                <Bar dataKey="count" name="Etudiants" radius={[6, 6, 0, 0]}>
                  {absencesData.map((entry, i) => (
                    <Cell key={i} fill={i === 0 ? "#16a34a" : i === 1 ? "#d97706" : i === 2 ? "#f97316" : "#dc2626"} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </motion.div>
        </div>

        {correlationData.length > 0 && (
          <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.5 }}
            className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
            <h2 className="text-sm font-semibold text-gray-700 mb-4">Correlation modules et reussite</h2>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr style={{ background: "#f8fafc" }}>
                    {["Module", "Moyenne promo", "Taux reussite", "Impact"].map((h) => (
                      <th key={h} className="text-left text-xs font-semibold text-gray-400 uppercase tracking-wider px-4 py-3">{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {correlationData.map((row, i) => {
                    const impactColor = row.impact === "Tres eleve" ? "#dc2626" : row.impact === "Eleve" ? "#d97706" : row.impact === "Modere" ? "#1e56a0" : "#6b7280";
                    const impactBg = row.impact === "Tres eleve" ? "#fee2e2" : row.impact === "Eleve" ? "#fef3c7" : row.impact === "Modere" ? "#eff6ff" : "#f9fafb";
                    return (
                      <tr key={i} className="border-b border-gray-50 hover:bg-gray-50 transition-colors">
                        <td className="px-4 py-3 text-sm font-medium text-gray-800">{row.module}</td>
                        <td className="px-4 py-3 text-sm text-gray-600">{row.moyenne}/20</td>
                        <td className="px-4 py-3">
                          <div className="flex items-center gap-2">
                            <div className="w-20 h-2 bg-gray-100 rounded-full overflow-hidden">
                              <div className="h-full rounded-full" style={{ width: `${row.correlation * 100}%`, background: impactColor }} />
                            </div>
                            <span className="text-xs font-semibold text-gray-500">{(row.correlation * 100).toFixed(0)}%</span>
                          </div>
                        </td>
                        <td className="px-4 py-3">
                          <span className="text-xs font-semibold px-2.5 py-1 rounded-full" style={{ background: impactBg, color: impactColor }}>
                            {row.impact}
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </motion.div>
        )}
      </div>
    </Layout>
  );
};

export default AnalysisPage;
