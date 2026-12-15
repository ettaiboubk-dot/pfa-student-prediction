"""Run in a fresh process against a temporary SQLite database."""
import os
import secrets
import tempfile
from pathlib import Path


def main():
    with tempfile.TemporaryDirectory() as tmp:
        credentials = dict(email="admin@example.org", password=secrets.token_hex(24))
        os.environ.update(SECRET_KEY=secrets.token_hex(32),
                          ADMIN_EMAIL=credentials["email"], ADMIN_PASSWORD=credentials["password"],
                          DATABASE_URL="sqlite:///" + (Path(tmp) / "check.db").as_posix())
        from fastapi.testclient import TestClient
        from src.main import app, Base, engine, SessionLocal
        from src.models.student import Student
        from sqlalchemy.schema import CreateTable
        from sqlalchemy.dialects.mysql import dialect
        try:
            for table in Base.metadata.sorted_tables:
                CreateTable(table).compile(dialect=dialect())
            print("MySQL DDL compiled:", len(Base.metadata.tables))
            with TestClient(app) as client:
                def check(path, expected=200, **kwargs):
                    response = client.request("POST" if "json" in kwargs else "GET", path, **kwargs)
                    print(path, response.status_code)
                    if response.status_code != expected:
                        raise RuntimeError(f"{path}: expected {expected}")
                    return response.json()
                check("/health/live")
                if check("/health/ready").get("service") != "pfa-student":
                    raise RuntimeError("Wrong service")
                check("/students/", 401)
                check("/predictions/ml/predict", 401, json={"student_id": 1})
                check("/auth/register", 422, json=dict(credentials, nom="Demo", prenom="Test", role="super_admin"))
                check("/auth/login", 401, json=dict(credentials, password=secrets.token_hex(18)))
                token = check("/auth/login", json=credentials)["access_token"]
                auth = {"Authorization": "Bearer " + token}
                check("/auth/me", 401)
                check("/auth/me", headers=auth)
                with SessionLocal() as db:
                    db.add(Student(id=1, nom="Demo", prenom="Test", filiere="isic"))
                    db.commit()
                data = {f"Module_S{s}_{i}": 13 for s in (1,2) for i in range(1,6)}
                data.update(student_id=1, Moyenne_S1=13, Moyenne_S2=13, PFA_2=14)
                prediction = check("/predictions/ml/predict", headers=auth, json=data)
                if not prediction.get("prediction_id") or not 0 <= prediction["probabilite"] <= 1:
                    raise RuntimeError("Invalid prediction")
                csv = Path(__file__).resolve().parents[1] / "preuves" / "Demo-PredictEdu.csv"
                batch = client.post("/predictions/batch", headers=auth,
                                    files={"file": (csv.name, csv.read_bytes(), "text/csv")})
                batch.raise_for_status()
                rows = batch.json()["predictions"]
                if len(rows) != 6 or any(row.get("label") not in {"Réussi", "Échec"} for row in rows):
                    raise RuntimeError("Invalid prediction batch")
                print("Batch", batch.status_code, [row["statut_couleur"] for row in rows])
                metrics = client.get("/metrics")
                if metrics.status_code != 200 or "pfa_http_requests_total" not in metrics.text or credentials["email"] in metrics.text:
                    raise RuntimeError("Unexpected metrics")
                print("metrics OK")
        finally:
            engine.dispose()


if __name__ == "__main__":
    main()
