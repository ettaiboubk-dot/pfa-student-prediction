from sqlalchemy import Column, Integer, String, Enum, DateTime
from src.utils.database import Base
from datetime import datetime
import enum

class RoleEnum(str, enum.Enum):
    super_admin           = "super_admin"
    directeur_adjoint     = "directeur_adjoint"
    chef_departement_STIN = "chef_departement_STIN"
    chef_departement_TRI  = "chef_departement_TRI"
    chef_filiere_G2E      = "chef_filiere_G2E"
    chef_filiere_GC       = "chef_filiere_GC"
    chef_filiere_GI       = "chef_filiere_GI"
    chef_filiere_ISIC     = "chef_filiere_ISIC"
    chef_filiere_2ITE     = "chef_filiere_2ITE"
    chef_filiere_CCN      = "chef_filiere_CCN"
    etudiant              = "etudiant"

ROLE_FILIERES = {
    RoleEnum.super_admin:           None,
    RoleEnum.directeur_adjoint:     None,
    RoleEnum.chef_departement_STIN: ["gee_genie_electrique", "genie_civil", "genie_industriel"],
    RoleEnum.chef_departement_TRI:  ["isic", "ite_genie_info", "ccn_cybersec"],
    RoleEnum.chef_filiere_G2E:      ["gee_genie_electrique"],
    RoleEnum.chef_filiere_GC:       ["genie_civil"],
    RoleEnum.chef_filiere_GI:       ["genie_industriel"],
    RoleEnum.chef_filiere_ISIC:     ["isic"],
    RoleEnum.chef_filiere_2ITE:     ["ite_genie_info"],
    RoleEnum.chef_filiere_CCN:      ["ccn_cybersec"],
    RoleEnum.etudiant:              [],
}

class User(Base):
    __tablename__ = "users"

    id              = Column(Integer, primary_key=True, index=True)
    nom             = Column(String(100), nullable=False)
    prenom          = Column(String(100), nullable=False)
    email           = Column(String(150), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role            = Column(Enum(RoleEnum), default=RoleEnum.etudiant)
    filiere         = Column(String(20), nullable=True)
    student_id      = Column(Integer, nullable=True)
    is_active       = Column(Enum("YES", "NO"), default="YES")
    created_at      = Column(DateTime, default=datetime.utcnow)