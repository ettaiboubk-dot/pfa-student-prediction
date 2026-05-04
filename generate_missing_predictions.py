#!/usr/bin/env python
"""Generate missing predictions for all students"""

from src.utils.database import SessionLocal
from src.models.student import Student
from src.models.prediction import Prediction
import os

# Import the prediction function
from src.routers.students import _auto_predict

db = SessionLocal()

# Check models - use relative path from current working directory
model_path = os.path.join(os.getcwd(), "models", "RandomForest.pkl")

if not os.path.exists(model_path):
    print("❌ RandomForest model not found!")
    db.close()
    exit(1)

# Get all students
students = db.query(Student).all()
print(f"📊 Total students: {len(students)}")

# Check for missing predictions
missing_count = 0
for student in students:
    pred = db.query(Prediction).filter(Prediction.student_id == student.id).first()
    if not pred:
        missing_count += 1

print(f"❌ Students without prediction: {missing_count}")

if missing_count > 0:
    print(f"\n🔄 Generating predictions for {missing_count} students...")
    generated = 0
    failed = 0
    
    for student in students:
        pred = db.query(Prediction).filter(Prediction.student_id == student.id).first()
        if not pred:
            try:
                new_pred = _auto_predict(student.id, db)
                if new_pred:
                    generated += 1
                    if generated % 10 == 0:
                        print(f"  ✅ Generated {generated} predictions")
                else:
                    failed += 1
            except Exception as e:
                failed += 1
                print(f"  ❌ Failed for student {student.id}: {e}")
    
    print(f"\n✅ Generation complete!")
    print(f"   Generated: {generated}")
    print(f"   Failed: {failed}")
else:
    print("✅ All students have predictions!")

db.close()
