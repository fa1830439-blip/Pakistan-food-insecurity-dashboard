# Pakistan-food-insecurity-dashboard
# Pakistan District Food Insecurity Early-Warning Dashboard

## Business Problem
This project identifies Pakistani districts that may need urgent
food-security attention based on food insecurity, nutrition,
poverty, food prices, water access, and infrastructure indicators.

## Objective
To rank districts by food-insecurity risk and highlight priority
areas for government and humanitarian action.

## Data Sources
- Pakistan Bureau of Statistics
- Pakistan National Nutrition Survey
- WFP / IPC Pakistan
- FEWS NET

## Method
- Cleaned and combined district-level indicators.
- Created an urgency label using high food-insecurity thresholds.
- Trained a Random Forest Classifier.
- Ranked districts by predicted urgency probability.

## Key Results
- Top high-risk districts.
- Main factors associated with food insecurity.
- Model performance metrics.

## Dashboard
Add dashboard screenshots here.

## How to Run
1. Install requirements:
pip install -r requirements.txt

2. Run the analysis:
python src/food_insecurity_analysis.py

## Limitations
- Data years may differ across sources.
- District boundaries may change.
- The model highlights priority districts; it does not prove causes.
