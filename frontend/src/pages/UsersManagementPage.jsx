import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import Layout from "../components/Layout";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";

// ─── Config départements & filières ───────────────────────────────────────────
const DEPARTEMENTS = {
  TRI: {
    label: "TRI",
    fullName: "Technologies et Réseaux Informatiques",
    color: "#1B3A6B",
    bg: "bg-blue-50",
    text: "text-blue-700",
    border: "border-blue-200",
    filieres: [
      { code: "ISIC", label: "ISIC", fullName: "Ingénierie en Systèmes d'Information et de Communication" },
      { code: "CCN",  label: "CCN",  fullName: "Cybersécurité & Confiance Numérique" },
      { code: "2ITE", label: "2ITE", fullName: "Ingénierie Informatique et Technologies Émergentes" },
    ],
  },
  STIN: {
    label: "STIN",
    fullName: "Sciences et Technologies de l'Ingénieur",
    color: "#e87722",
    bg: "bg-orange-50",
    text: "text-orange-700",
    border: "border-orange-200",
    filieres: [
      { code: "G2E", label: "G2E", fullName: "Génie Énergétique et Électrique" },
      { code: "GI",  label: "GI",  fullName: "Génie Industriel" },
      { code: "GC",  label: "GC",  fullName: "Génie Civil" },
    ],
  },
};

// Les données seront chargées dynamiquement via l'API

// ─── Helpers ──────────────────────────────────────────────────────────────────
function initials(prenom, nom) {
  return `${prenom?.[0] ?? ""}${nom?.[0] ?? ""}`.toUpperCase();
}

function Avatar({ prenom, nom, color = "#1B3A6B", size = "w-10 h-10" }) {
  return (
    <div className={`${size} rounded-full flex items-center justify-center flex-shrink-0 text-white text-sm font-bold`}
      style={{ backgroundColor: color }}>
      {initials(prenom, nom)}
    </div>
  );
}

// ─── Modal de changement ───────────────────────────────────────────────────────
function ChangeChefModal({ type, target, enseignants, onClose, onSave }) {
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(false);

  const filtered = enseignants.filter(e => {
    const q = search.toLowerCase();
    return `${e.prenom} ${e.nom} ${e.email}`.toLowerCase().includes(q);
  });

  const handleSave = async () => {
    if (!selected) return;
    setLoading(true);
    await onSave(selected);
    setLoading(false);
  };

  const title = type === "departement"
    ? `Changer le chef du département ${target}`
    : `Changer le chef de la filière ${target}`;

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
        className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-50 p-4"
        onClick={onClose}
      >
        <motion.div
          initial={{ scale: 0.95, y: 20 }} animate={{ scale: 1, y: 0 }} exit={{ scale: 0.95 }}
          onClick={e => e.stopPropagation()}
          className="bg-white rounded-2xl p-6 w-full max-w-md shadow-xl"
        >
          {/* Header */}
          <div className="flex items-start justify-between mb-5">
            <div>
              <h2 className="text-lg font-bold text-gray-800">{title}</h2>
              <p className="text-sm text-gray-500 mt-1">Sélectionnez un enseignant pour ce poste</p>
            </div>
            <button onClick={onClose} className="p-1.5 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100 transition-colors">
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          {/* Search */}
          <input
            value={search} onChange={e => setSearch(e.target.value)}
            placeholder="Rechercher un enseignant..."
            className="w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm mb-3 focus:outline-none focus:ring-2 focus:ring-[#1B3A6B]/20"
          />

          {/* List */}
          <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
            {filtered.length === 0 ? (
              <p className="text-sm text-gray-400 text-center py-4">Aucun enseignant trouvé</p>
            ) : filtered.map(e => (
              <button
                key={e.id}
                onClick={() => setSelected(e)}
                className={`w-full flex items-center gap-3 p-3 rounded-xl transition-all text-left ${
                  selected?.id === e.id
                    ? "bg-[#1B3A6B] text-white"
                    : "hover:bg-gray-50 border border-gray-100"
                }`}
              >
                <Avatar prenom={e.prenom} nom={e.nom}
                  color={selected?.id === e.id ? "#ffffff30" : "#1B3A6B"}
                  size="w-8 h-8"
                />
                <div className="flex-1 min-w-0">
                  <p className={`text-sm font-medium ${selected?.id === e.id ? "text-white" : "text-gray-800"}`}>
                    {e.prenom} {e.nom}
                  </p>
                  <p className={`text-xs truncate ${selected?.id === e.id ? "text-white/70" : "text-gray-400"}`}>
                    {e.email}
                  </p>
                </div>
                {selected?.id === e.id && (
                  <svg className="w-4 h-4 text-white flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M5 13l4 4L19 7" />
                  </svg>
                )}
              </button>
            ))}
          </div>

          {/* Actions */}
          <div className="flex gap-3 mt-5">
            <button onClick={onClose}
              className="flex-1 border border-gray-200 rounded-xl py-2.5 text-sm text-gray-600 hover:bg-gray-50 transition-colors">
              Annuler
            </button>
            <button onClick={handleSave} disabled={!selected || loading}
              className="flex-1 bg-[#1B3A6B] text-white rounded-xl py-2.5 text-sm font-medium hover:bg-[#152d54] transition-colors disabled:opacity-40 disabled:cursor-not-allowed flex items-center justify-center gap-2">
              {loading
                ? <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                : "Confirmer le changement"
              }
            </button>
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
}

// ─── Card Chef Département ─────────────────────────────────────────────────────
function ChefDeptCard({ dept, chef, onChangeClick, allUsers }) {
  const cfg = DEPARTEMENTS[dept];
  
  // Fallback: if no chef assigned, maybe show someone who has the role but didn't match perfectly
  const displayedChef = chef;

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden"
    >
      {/* Dept header */}
      <div className="px-5 py-4 border-b border-gray-100 flex items-center gap-3"
        style={{ background: `linear-gradient(135deg, ${cfg.color}10, ${cfg.color}05)` }}>
        <div className="w-10 h-10 rounded-xl flex items-center justify-center text-white text-sm font-bold flex-shrink-0"
          style={{ backgroundColor: cfg.color }}>
          {dept}
        </div>
        <div>
          <p className="text-sm font-bold text-gray-800">Département {cfg.label}</p>
          <p className="text-xs text-gray-500">{cfg.fullName}</p>
        </div>
      </div>

      {/* Chef info */}
      <div className="p-5">
        <p className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-3">Chef de département</p>
        {displayedChef ? (
          <div className="flex items-center gap-4">
            <Avatar prenom={displayedChef.prenom} nom={displayedChef.nom} color={cfg.color} />
            <div className="flex-1 min-w-0">
              <p className="text-sm font-semibold text-gray-800">{displayedChef.prenom} {displayedChef.nom}</p>
              <p className="text-xs text-gray-400 truncate">{displayedChef.email}</p>
              <div className="flex items-center gap-2 mt-1">
                <span className={`inline-block text-[10px] px-2 py-0.5 rounded-full font-bold uppercase ${displayedChef.is_active === "YES" ? "bg-green-100 text-green-700" : "bg-red-100 text-red-700"}`}>
                  {displayedChef.is_active === "YES" ? "Actif" : "Désactivé"}
                </span>
                <span className={`inline-block text-[10px] px-2 py-0.5 rounded-full font-bold uppercase ${cfg.bg} ${cfg.text}`}>
                  Chef {dept}
                </span>
              </div>
            </div>
            <div className="flex flex-col gap-1">
              <button
                onClick={() => onChangeClick(dept, displayedChef)}
                className="flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-lg text-[10px] font-bold text-white transition-colors hover:opacity-90 bg-[#1B3A6B]"
              >
                MODIFIER
              </button>
              {displayedChef.is_active === "YES" && (
                <button
                  onClick={() => onChangeClick(dept, displayedChef, "deactivate")}
                  className="flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-lg text-[10px] font-bold text-white transition-colors hover:bg-red-600 bg-red-500"
                >
                  DÉSACTIVER
                </button>
              )}
            </div>
          </div>
        ) : (
          <div className="flex flex-col gap-3">
            <p className="text-sm text-gray-400 italic">Aucun chef assigné</p>
            <button 
              onClick={() => onChangeClick(dept, null, "assign")}
              className="w-full py-2 rounded-xl text-xs font-bold text-white uppercase tracking-wider transition-all hover:shadow-md"
              style={{ backgroundColor: cfg.color }}
            >
              Assigner un chef
            </button>
          </div>
        )}
      </div>

      {/* Filières list */}
      <div className="px-5 pb-5">
        <p className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2">Filières</p>
        <div className="flex flex-wrap gap-2">
          {cfg.filieres.map(f => (
            <span key={f.code}
              className={`text-xs px-2.5 py-1 rounded-full font-medium ${cfg.bg} ${cfg.text} border ${cfg.border}`}>
              {f.label}
            </span>
          ))}
        </div>
      </div>
    </motion.div>
  );
}

// ─── Card Chef Filière ─────────────────────────────────────────────────────────
function ChefFiliereCard({ filiere, chef, onChangeClick, deptColor }) {
  const deptCfg = Object.values(DEPARTEMENTS).find(d => d.filieres.some(f => f.code === filiere.code));
  const color = deptColor || deptCfg?.color || "#1B3A6B";

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-2xl shadow-sm border border-gray-100 p-5"
    >
      {/* Filière badge */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg flex items-center justify-center text-white text-xs font-bold"
            style={{ backgroundColor: color }}>
            {filiere.code.slice(0, 2)}
          </div>
          <div>
            <p className="text-sm font-bold text-gray-800">{filiere.label}</p>
            <p className="text-xs text-gray-400 max-w-[180px] truncate">{filiere.fullName}</p>
          </div>
        </div>
      </div>

      {/* Chef */}
      <p className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2">Chef de filière</p>
      {chef ? (
        <div className="flex items-center gap-3">
          <Avatar prenom={chef.prenom} nom={chef.nom} color={color} size="w-9 h-9" />
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-gray-800">{chef.prenom} {chef.nom}</p>
            <p className="text-[10px] text-gray-400 truncate">{chef.email}</p>
            <div className="flex gap-1 mt-1">
              <span className={`text-[9px] px-1.5 py-0.5 rounded-full font-bold uppercase ${chef.is_active === "YES" ? "bg-green-100 text-green-700" : "bg-red-100 text-red-700"}`}>
                {chef.is_active === "YES" ? "Actif" : "OFF"}
              </span>
            </div>
          </div>
          <div className="flex flex-col gap-1">
            <button onClick={() => onChangeClick(filiere.code, chef)} className="p-1.5 rounded-lg bg-gray-100 text-gray-500 hover:bg-[#1B3A6B] hover:text-white transition-all">
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z" /></svg>
            </button>
            {chef.is_active === "YES" && (
              <button onClick={() => onChangeClick(filiere.code, chef, "deactivate")} className="p-1.5 rounded-lg bg-red-50 text-red-400 hover:bg-red-500 hover:text-white transition-all">
                <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636" /></svg>
              </button>
            )}
          </div>
        </div>
      ) : (
        <div className="flex flex-col gap-3">
          <p className="text-sm text-gray-400 italic">Non assigné</p>
          <button 
            onClick={() => onChangeClick(filiere.code, null, "assign")}
            className="w-full py-1.5 rounded-lg text-[10px] font-bold text-white uppercase tracking-wider transition-all hover:shadow-sm"
            style={{ backgroundColor: color }}
          >
            Assigner un chef
          </button>
        </div>
      )}
    </motion.div>
  );
}

// ─── Page principale ───────────────────────────────────────────────────────────
export default function UsersManagementPage() {
  const { user, isAdmin, isChefDepartement } = useAuth();
  const [allUsers, setAllUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modal, setModal] = useState(null); 
  const [toast, setToast] = useState(null);

  const fetchUsers = async () => {
    try {
      setLoading(true);
      const res = await api.get("/users");
      setAllUsers(res.data);
    } catch (err) {
      showToast("Erreur lors du chargement des utilisateurs", "error");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchUsers();
  }, []);

  const showToast = (msg, type = "success") => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3000);
  };

  // Logic for filtering users into categories
  const chefsDept = allUsers.filter(u => 
    String(u.role).toLowerCase().includes("chef_departement_")
  );
  const chefsFiliere = allUsers.filter(u => 
    String(u.role).toLowerCase().includes("chef_filiere_")
  );

  const getChefDept = (dept) => chefsDept.find(u => 
    String(u.role).toUpperCase().includes(dept.toUpperCase())
  );
  const getChefFiliere = (fcode) => chefsFiliere.find(u => 
    String(u.role).toUpperCase().includes(fcode.toUpperCase())
  );

  // Determine which departments are visible to the current user
  let visibleDepts = ["TRI", "STIN"];
  if (isChefDepartement()) {
    const myDept = user?.role?.includes("TRI") ? "TRI" : "STIN";
    visibleDepts = [myDept];
  }
  const handleAction = async (action, userId, data = {}) => {
    try {
      if (action === "deactivate") {
        await api.delete(`/users/${userId}`);
        showToast("Utilisateur désactivé");
      } else {
        await api.put(`/users/${userId}`, data);
        showToast("Utilisateur mis à jour");
      }
      fetchUsers();
      setModal(null);
    } catch (err) {
      showToast("Opération échouée", "error");
    }
  };

  const pageTitle = "Gestion des Utilisateurs";
  const pageSubtitle = "Visualisez et gérez les comptes administratifs (Chefs de Dép. et Filière)";

  return (
    <Layout>
      <div className="p-6 space-y-8 max-w-5xl">

        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-800">{pageTitle}</h1>
            <p className="text-sm text-gray-500 mt-1">{pageSubtitle}</p>
          </div>
          <button 
            onClick={fetchUsers}
            className="flex items-center gap-2 px-4 py-2 bg-gray-100 hover:bg-gray-200 text-gray-600 rounded-xl text-xs font-bold transition-all"
          >
            <svg className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
            ACTUALISER
          </button>
        </div>

        {/* ── SECTION CHEFS DE DÉPARTEMENT ── */}
        {user?.role === "super_admin" && ( 
          <section className="space-y-4">
            <div className="flex items-center gap-3">
              <div className="w-1 h-6 rounded-full bg-[#1B3A6B]" />
              <h2 className="text-base font-bold text-gray-700">Chefs de département</h2>
            </div>
            {loading ? (
              <div className="flex justify-center py-10">
                 <div className="w-8 h-8 border-4 border-blue-500 border-t-transparent rounded-full animate-spin" />
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                {["TRI", "STIN"].map(dept => (
                  <ChefDeptCard
                    key={dept}
                    dept={dept}
                    chef={getChefDept(dept)}
                    onChangeClick={(d, current, action) => setModal({ action, target: d, current })}
                  />
                ))}
              </div>
            )}
          </section>
        )}

        {/* ── SECTION CHEFS DE FILIÈRE ── */}
        {visibleDepts.map(dept => {
          const cfg = DEPARTEMENTS[dept];
          return (
            <section key={dept} className="space-y-4">
              <div className="flex items-center gap-3">
                <div className="w-1 h-6 rounded-full" style={{ backgroundColor: cfg.color }} />
                <h2 className="text-base font-bold text-gray-700">
                  Chefs de filière — Département {dept}
                </h2>
                <span className={`text-xs px-2.5 py-1 rounded-full font-medium ${cfg.bg} ${cfg.text}`}>
                  {cfg.filieres.length} filières
                </span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {cfg.filieres.map(filiere => (
                  <ChefFiliereCard
                    key={filiere.code}
                    filiere={filiere}
                    chef={getChefFiliere(filiere.code)}
                    deptColor={cfg.color}
                    onChangeClick={(code, current, action) => setModal({ action, target: code, current })}
                  />
                ))}
              </div>
            </section>
          );
        })}
      </div>

      {/* Modal de modification simple (Exemple : changer le rôle ou activer) */}
      {modal && modal.action !== "deactivate" && (
        <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl p-6 w-full max-w-md shadow-xl">
             <h2 className="text-lg font-bold text-gray-800 mb-2">{modal.action === "assign" ? "Assigner un nouveau poste" : "Modifier Utilisateur"}</h2>
             {modal.action === "assign" && (
               <div className="mb-4">
                 <label className="text-xs font-bold text-gray-400 uppercase">Choisir un utilisateur existant</label>
                 <select 
                   onChange={e => {
                     const selected = allUsers.find(u => u.id === parseInt(e.target.value));
                     setModal({ ...modal, current: selected });
                   }}
                   className="w-full mt-1 border border-gray-200 rounded-xl px-4 py-2.5 text-sm outline-none bg-gray-50"
                 >
                    <option value="">-- Sélectionner un membre --</option>
                    {allUsers.map(u => (
                      <option key={u.id} value={u.id}>{u.prenom} {u.nom} ({u.email})</option>
                    ))}
                 </select>
               </div>
             )}
             
             <div className="space-y-4">
               <div>
                 <label className="text-xs font-bold text-gray-400 uppercase">Poste à assigner</label>
                 <select 
                   defaultValue={modal.current?.role || (modal.target ? (modal.target.length === 2 || modal.target.length === 3 || modal.target.length === 4 ? `chef_departement_${modal.target}` : `chef_filiere_${modal.target}`) : "")}
                   onChange={e => (modal.newRole = e.target.value)}
                   className="w-full mt-1 border border-gray-200 rounded-xl px-4 py-2.5 text-sm outline-none"
                 >
                    <option value="">-- Choisir un rôle --</option>
                    <option value="super_admin">Super Admin</option>
                    <option value="chef_departement_TRI">Chef Dép. TRI</option>
                    <option value="chef_departement_STIN">Chef Dép. STIN</option>
                    <option value="chef_filiere_ISIC">Chef Fil. ISIC</option>
                    <option value="chef_filiere_CCN">Chef Fil. CCN</option>
                    <option value="chef_filiere_2ITE">Chef Fil. 2ITE</option>
                    <option value="chef_filiere_G2E">Chef Fil. G2E</option>
                    <option value="chef_filiere_GI">Chef Fil. GI</option>
                    <option value="chef_filiere_GC">Chef Fil. GC</option>
                 </select>
               </div>
               <div>
                 <label className="text-xs font-bold text-gray-400 uppercase">Statut</label>
                 <select 
                   defaultValue={modal.current?.is_active || "YES"}
                   onChange={e => (modal.newStatus = e.target.value)}
                   className="w-full mt-1 border border-gray-200 rounded-xl px-4 py-2.5 text-sm outline-none"
                 >
                    <option value="YES">Actif</option>
                    <option value="NO">Désactivé</option>
                 </select>
               </div>
             </div>
             <div className="flex gap-3 mt-6">
                <button onClick={() => setModal(null)} className="flex-1 py-2.5 rounded-xl border border-gray-200 text-sm">Annuler</button>
                <button 
                  onClick={() => handleAction("update", modal.current?.id, { role: modal.newRole || modal.current?.role, is_active: modal.newStatus || modal.current?.is_active })}
                  disabled={!modal.current}
                  className="flex-1 py-2.5 rounded-xl bg-[#1B3A6B] text-white text-sm font-bold disabled:opacity-50"
                >
                  Sauvegarder
                </button>
             </div>
          </div>
        </div>
      )}

      {/* Confirmation Désactivation */}
      {modal && modal.action === "deactivate" && (
        <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl p-6 w-full max-w-sm shadow-xl text-center">
             <div className="w-16 h-16 bg-red-100 text-red-600 rounded-full flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" /></svg>
             </div>
             <h2 className="text-lg font-bold text-gray-800">Désactiver le compte ?</h2>
             <p className="text-sm text-gray-500 mt-2">L'utilisateur {modal.current.prenom} ne pourra plus se connecter.</p>
             <div className="flex gap-3 mt-6">
                <button onClick={() => setModal(null)} className="flex-1 py-2.5 rounded-xl border border-gray-200 text-sm">Annuler</button>
                <button 
                  onClick={() => handleAction("deactivate", modal.current.id)}
                  className="flex-1 py-2.5 rounded-xl bg-red-600 text-white text-sm font-bold"
                >
                  Désactiver
                </button>
             </div>
          </div>
        </div>
      )}

      {/* Toast */}
      <AnimatePresence>
        {toast && (
          <motion.div
            initial={{ opacity: 0, y: 40 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: 40 }}
            className={`fixed bottom-6 right-6 px-4 py-3 rounded-xl shadow-lg text-sm font-medium text-white z-50 flex items-center gap-2 ${
              toast.type === "error" ? "bg-red-500" : "bg-green-500"
            }`}
          >
            {toast.type === "error"
              ? <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
              : <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" /></svg>
            }
            {toast.msg}
          </motion.div>
        )}
      </AnimatePresence>
    </Layout>
  );
}