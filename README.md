# EduGuard AI

EduGuard AI uses Django, SQLite and logistic regression to estimate dropout risk after the first semester. Staff can review predictions and record follow-up actions.

[Live website](https://paramaroy.pythonanywhere.com/) · [Download project ZIP](https://github.com/PARAMAROY2005/EduGuard_AI/archive/refs/heads/main.zip)

## Student and guardian directory

The [demo folder](demo/) contains 24 fictional student and guardian profiles in SQLite and CSV formats. The setup commands below create the same records locally. Alternatively, copy the demo SQLite file to the project root as `db.sqlite3` before migration if no database exists there. Never overwrite a live database.

Sign in as the local superuser, open **Students**, select **DEMO-001** and choose **Predict**. After you enter the academic and financial details, the result shows the matching guardian by student ID. Choose **Feedback and follow-up** to record an outcome and next review date. Demo contacts have calling and messaging disabled.

Staff need view guardian, view feedback and add feedback permissions for the full follow-up workflow. Keep live databases and private contact lists outside version control.

## Local setup (Windows PowerShell, Python 3.13)
Use the original environment if available. Otherwise create a virtual environment and install the pinned requirements.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py load_students --demo
python manage.py createsuperuser
python manage.py check
python manage.py test
python manage.py runserver
```
Open http://127.0.0.1:8000/. Predict and Dashboard require staff login (the superuser works). Use fictional student names. The demo loader skips existing IDs.

## Model
Original supplied model preserved. UCI dataset: https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success . 4424 rows; 3630 known final outcomes; 8 features; stratified 80/20 split. Original reported test accuracy 90.08%, dropout precision 88%, recall 86%, F1 87%. These are historical test metrics, not a guarantee of real-world performance. Keep the original scikit-learn version when loading the model. Retraining is optional and changes the model; update displayed metrics if they change.

## Limitations
No LMS timestamps, so time decay is not implemented. Financial feature timing is not established. Risk bands (30/70%) and intervention rules are demonstration choices, not validated clinical or institutional thresholds. Do not use real student data without institutional privacy and security review.

## Deployment (PythonAnywhere or equivalent persistent WSGI host)
See [deployment instructions](DEPLOYMENT.md).

## Analytics & Insights

Staff can open /analytics/ from the navigation bar. The period filter covers calendar months including the current month. Reload the page to include newly saved assessments. Each assessment counts once, even if the student has earlier records. Only aggregate counts reach the charts.

The model evaluation section uses predictor/evaluation.json. To refresh this snapshot after changing the dataset, run python ml/evaluate_analytics.py with the pinned requirements. This repeats the training split without overwriting the deployed model. Keep the features and training parameters aligned with ml/train_model.py. The graphs directory contains standalone PNGs for reports.

No database changes or external chart services are required for this feature.
