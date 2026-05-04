from src.utils.database import SessionLocal
from src.models.user import User, RoleEnum

def fix_users():
    db = SessionLocal()
    users_data = [
        ('Fertat', 'Mohamed', RoleEnum.chef_departement_TRI),
        ('Sadek', 'El Mostafa', RoleEnum.chef_departement_STIN),
        ('Hassani', 'Sanae', RoleEnum.chef_filiere_ISIC),
        ('KARTIT', 'Ali', RoleEnum.chef_filiere_CCN),
        ('Baidada', 'Chafik', RoleEnum.chef_filiere_2ITE),
        ('Boutahar', 'Abderrahim', RoleEnum.chef_filiere_G2E),
        ('ElBouzekri', 'Adiba', RoleEnum.chef_filiere_GI),
        ('ASSIF', 'Safaa', RoleEnum.chef_filiere_GC)
    ]
    
    for nom, prenom, role in users_data:
        # Case insensitive search or exact match
        u = db.query(User).filter(User.nom == nom).filter(User.prenom == prenom).first()
        if not u:
            # Try reverse or partial
            u = db.query(User).filter(User.nom.ilike(f"%{nom}%")).filter(User.prenom.ilike(f"%{prenom}%")).first()
            
        if u:
            u.role = role
            u.is_active = "YES"
            print(f"Updated {u.prenom} {u.nom} to {role}")
        else:
            print(f"User {prenom} {nom} not found in database")
            
    db.commit()
    db.close()

if __name__ == "__main__":
    fix_users()
