# TODO Breakdown - PFA Student Prediction Fixes

Based on approved plan. Progress tracked here.

## Step 1: Fix predict.py encoding/syntax
- [x] Read predict_fixed.py if exists
- [x] Create full corrected predict.py

## Step 2: MLService in main.py lifespan
- [x] Edit main.py to import and load ml_service

## Step 3: Frontend port 8001 → 8000
- [x] Edit frontend/src/services/api.js

## Step 4: Use MLService in predictions.py
- [ ] Refactor predictions.py to use ml_service.predict()

## Step 5: Test stack
- [ ] Install deps, run backend/frontend
- [ ] Test /predictions/ml/predict endpoint
- [ ] Update original TODO.md

**Progress: 3/5**
