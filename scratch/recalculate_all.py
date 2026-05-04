from src.utils.database import SessionLocal
from src.models.student import Student
from src.ml_models.predict import predict
from src.routers.students import _auto_predict

def recalculate_all():
    db = SessionLocal()
    try:
        students = db.query(Student).all()
        count = 0
        for s in students:
            # Force le recalcul complet avec les nouvelles règles
            _auto_predict(s.id, db)
            count += 1
        db.commit()
        print(f"SUCCESS: Recalculated predictions for {count} students.")
    except Exception as e:
        print(f"ERROR: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    recalculate_all()
