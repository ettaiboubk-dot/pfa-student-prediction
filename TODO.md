# TODO - Completion des tâches PFA Student Prediction

## Plan approuvé - Fixes d'intégration mineurs

- [ ] 1. Fix encoding UTF-8 dans src/ml_models/predict.py (réécrire strings françaises)
- [ ] 2. Init MLService.load() dans src/main.py lifespan (chargement unique des modèles)
- [ ] 3. Changer port frontend api.js de 8001 → 8000
- [ ] 4. Utiliser MLService dans src/api/routes/predictions.py (au lieu de load per-request)
- [ ] 5. Tester stack complet (backend + frontend + ML)

## Étapes suivantes (après fixes)
- pip install -r requirements.txt
- uvicorn src.main:app --reload --port 8000
- cd frontend && npm install && npm run dev
- Test POST /predictions/ml/predict
- Load data via load_data.py or batch CSV

**Progress: 0/5**

