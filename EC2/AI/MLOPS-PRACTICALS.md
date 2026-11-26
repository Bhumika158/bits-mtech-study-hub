# MLOps and Model Deployment — Practical Master Reference

Source: twelve supplied DATA303 MLOps lab sheets, P3, P4, P6, P8, P9, P10, P11, P13, P15, P19, P21, P22 (44 pages). This is a separate supplementary practical track in the AI study hub; lab numbering is not lecture numbering and formal SS ZG662 exam scope is unconfirmed. All code below is a study-oriented reconstruction of the lab's workflow, with corrections explicitly identified. Expected outputs are illustrative, not measured. No deployments or live training runs were performed.

## How to study
For each lab understand the problem, the input and output contract, execution sequence, failure conditions and production limitations. Use a separate project folder and Python virtual environment per lab. On macOS/Linux: python3 -m venv .venv; source .venv/bin/activate. On Windows PowerShell: python -m venv .venv; .venv\Scripts\Activate.ps1. Install the indicated libraries and record versions in requirements.txt. Do not commit credentials, virtual environments, private datasets or generated models unless intended. Never deserialize an untrusted joblib/pickle artifact. Dataset URLs are supplied by the lab sheets, not independently verified. Use course-provided versions if available; APIs can differ across versions.

## P3 — DVC data versioning (source: 3 pages)

**Problem:** Git tracks code but large training datasets/models should be versioned independently. How can another developer reproduce a model from a particular code and data revision?
**Input:** dataset.csv with numeric features and a target column; sheet suggests Titanic or a familiar project. Raw Titanic needs preprocessing and target name adjustment.
**Output:** model.pkl, dataset.csv.dvc, dvc.yaml, dvc.lock and Git history.

```python
# train.py — reconstructed from sheet
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import joblib
df = pd.read_csv("dataset.csv")
X, y = df.drop("target", axis=1), df["target"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)
model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)
joblib.dump(model, "model.pkl")
print("Model Saved")
```
The seed on the classifier is a reproducibility improvement. X contains inputs, y labels; split creates a held-out set, fit learns tree ensembles, dump serializes model. The original does not evaluate test performance.

```bash
git init
pip install dvc pandas scikit-learn joblib
dvc init
git add .dvc .dvcignore
git commit -m "Initialize DVC"
dvc add dataset.csv
git add dataset.csv.dvc .gitignore
git commit -m "Track dataset"
dvc stage add -n train -d train.py -d dataset.csv -o model.pkl python train.py
dvc repro
git add train.py dvc.yaml dvc.lock .gitignore
git commit -m "Add training pipeline"
```
**Important missing steps in source:** configure DVC storage and push tracked data, not just Git metadata. For a local teaching demo use a storage directory outside the project (replace path with a real accessible directory):
```bash
dvc remote add -d storage /path/to/shared/dvc-storage
dvc push
git add .dvc/config
git commit -m "Configure DVC storage"
# after creating YOUR remote repository:
git remote add origin YOUR_REPOSITORY_URL
git branch -M main
git push -u origin main
```
Another machine needs access to that storage (local path alone is not shared). Clone code, install dependencies, dvc pull, dvc repro. dvc.yaml defines stages/commands/dependencies/outputs; dvc.lock records resolved hashes/state after execution. dvc repro reruns outdated stages, not necessarily every stage. Git commit alone cannot recover the binary data. Check dvc status, and compare hashes/metrics. **Discussion:** Why version data? To attribute results to exact inputs, recover previous versions, audit experiments. Why DVC? Content-addressed storage and pipeline dependencies. Deliverable: one-page report, repository link, init/tracking screenshots, commands, commit history, reproducibility explanation.

## P4 — MLflow experiment tracking (source: 3 pages)

**Problem:** Two models have different hyperparameters; how compare fairly? Record settings, evaluation results, artifacts and data version under run IDs.
```python
import mlflow
import mlflow.sklearn
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, log_loss
X,y = load_iris(return_X_y=True)
X_train,X_test,y_train,y_test = train_test_split(
    X,y,test_size=0.2,random_state=42)
with mlflow.start_run():
    n_estimators = 100
    mlflow.log_param("n_estimators",n_estimators)
    mlflow.log_param("random_state",42)
    model = RandomForestClassifier(n_estimators=n_estimators,random_state=42)
    model.fit(X_train,y_train)
    mlflow.log_metric("accuracy",accuracy_score(y_test,model.predict(X_test)))
    mlflow.log_metric("loss",log_loss(y_test,model.predict_proba(X_test)))
    mlflow.sklearn.log_model(model,"random_forest_model")
```
Install mlflow pandas numpy scikit-learn matplotlib. Run python train.py, then mlflow ui; open localhost:5000. Repeat with n_estimators=50. Iris has 150 observations; 80/20 gives 120 train, 30 test. Accuracy is correct/total; e.g. 27/30=.9. Cross-entropy/log loss penalizes confident wrong predictions: true class probability .8 yields -ln(.8)=.223, probability .1 yields 2.303. Parameters are input choices, metrics numeric outcomes, artifacts files/model/plots. MLflow records runs; does not by itself ensure reproducibility (also log dataset version, environment, split, code revision). Use validation for model selection, independent test for final assessment. Deliverable: dataset, model, parameters, accuracy/loss, dashboard screenshot, explanation. Discussion: compare runs under same split; why tracking matters; reproducibility.

## P6 — Docker containerization (source: 3 pages)

**Problem:** Application runs on developer laptop but fails elsewhere due to dependencies. Package runtime and app into image, instantiate container.
Sheet suggests COVID dashboard, MovieLens or Spotify; worked app uses dataset.csv with new_cases.
```python
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
df=pd.read_csv("dataset.csv")
st.title("COVID-19 Data Dashboard")
st.write(df.head())
st.subheader("Cases Trend")
fig,ax=plt.subplots()
df["new_cases"].head(20).plot(kind="line",ax=ax)
st.pyplot(fig)
```
Corrected PDF missing parenthesis/newline. requirements.txt: streamlit, pandas, matplotlib (one per line; pin tested versions).
```dockerfile
FROM python:3.10
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir -r requirements.txt
EXPOSE 8501
CMD ["streamlit","run","app.py","--server.port=8501","--server.address=0.0.0.0"]
```
FROM base runtime; WORKDIR directory; COPY files; RUN build-time install; EXPOSE documents port; CMD runtime command. docker build -t docker-dashboard-app . builds image; docker images lists; docker run --rm -p 8501:8501 docker-dashboard-app maps host port to container; browser localhost:8501; docker ps lists running containers; Ctrl+C stops foreground process. Sheet describes Docker Desktop, Windows virtualization and WSL (wsl --install if necessary). Image immutable template, container running instance with writable layer. Layers cached; supplement: copy requirements and install before copying frequently changing code, use .dockerignore, non-root user, pinned base and dependencies. Cross-platform is constrained by CPU architecture and OS/runtime compatibility. Deliverable: installation, Dockerfile, image build, running container and dashboard evidence. Discussion: why Docker, image vs container, dependency conflicts, consistent deployment.

## P8 — FastAPI model serving (source: 3 pages)

**Problem:** Client sends hours studied and receives predicted exam score through API.
Dataset supplied URL: https://raw.githubusercontent.com/AdiPersonalWorks/Random/master/student_scores%20-%20student_scores.csv ; save student_scores.csv.
```python
# train_model.py
import pandas as pd
from sklearn.linear_model import LinearRegression
import joblib
df=pd.read_csv("student_scores.csv")
model=LinearRegression().fit(df[["Hours"]],df["Scores"])
joblib.dump(model,"model.pkl")
```
```python
# app.py — schema preserved; named DataFrame added for training/serving consistency
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel
import pandas as pd
import joblib
model=joblib.load("model.pkl")
app=FastAPI()
class StudentInput(BaseModel):
    hours:float
@app.get("/")
def home():
    return {"message":"Student Score Prediction API"}
@app.post("/predict")
def predict(data:StudentInput):
    if data.hours<0:
        raise HTTPException(status_code=400,detail="Hours cannot be negative")
    prediction=model.predict(pd.DataFrame({"Hours":[data.hours]}))
    return {"hours_studied":data.hours,"predicted_score":round(float(prediction[0]),2)}
```
Install fastapi uvicorn scikit-learn pandas joblib. Train first, uvicorn app:app --reload, visit localhost:8000/docs. GET / health/info, POST /predict body {"hours":5}; sheet example score 52.0 is illustrative. Linear regression learns y=b+wx; if b=2,w=10, hours=5 gives 52. This is illustrative, not fitted coefficients. Negative -3 triggers 400; missing/non-numeric hours generally 422 schema validation; successful valid input 200. Supplement: finite range checks, held-out test, cap/flag unrealistic extrapolation, model version and no reload in production. FastAPI offers typed validation/OpenAPI; Flask is minimal and validation often added separately. Localhost testing catches contract failures before deployment. Deliverable: trained model, Swagger, prediction/error evidence, REST and schema explanations.

## P9 — Streamlit interface (source: 4 pages)

**Problem:** Nontechnical user needs single and batch predictions, charts and downloadable results.
Sheet project heading says employee salary but dataset/implementation predict house prices using BostonHousing.csv (target medv in thousands of dollars). Use this only as historical teaching data; ethical issues make it unsuitable as an unexamined real housing decision model.
Dataset: https://raw.githubusercontent.com/selva86/datasets/master/BostonHousing.csv ; save housing.csv.
Train using pandas, train_test_split(test_size=.2,random_state=42), RandomForestRegressor, X=df.drop("medv",axis=1), y=df["medv"], model.fit and joblib.dump. Add random_state=42 for reproducibility. Install streamlit pandas scikit-learn matplotlib seaborn joblib.
Original sidebar features and ranges: crim 0–100 (1), zn 0–100 (10), indus 0–30 (5), chas 0–1 (0), nox 0–1 (.5), rm 1–10 (6), age 0–100 (50), dis 1–15 (5), rad 1–25 (5), tax 100–800 (300), ptratio 10–30 (15), b 0–400 (350), lstat 0–40 (10).
```python
# app.py core, supplementary compact equivalent
import streamlit as st
import pandas as pd
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
model=joblib.load("model.pkl")
df=pd.read_csv("housing.csv")
features=list(model.feature_names_in_)
st.title("House Price Prediction Dashboard")
uploaded=st.file_uploader("Upload CSV File",type=["csv"])
if uploaded is not None:
    data=pd.read_csv(uploaded)
    if set(data.columns)!=set(features):
        st.error("CSV must contain exactly the trained features")
        st.stop()
    data["Predicted Price"]=model.predict(data[features])
    st.write(data.head())
    st.download_button("Download Predictions",data.to_csv(index=False),"predictions.csv","text/csv")
else:
    values={f:st.sidebar.number_input(f,value=float(df[f].median())) for f in features}
    row=pd.DataFrame([values],columns=features)
    st.success(f"${model.predict(row)[0]:.2f}K")
st.write(df.head())
fig,ax=plt.subplots()
sns.heatmap(df.corr(numeric_only=True),ax=ax,cmap="coolwarm")
st.pyplot(fig)
fig2,ax2=plt.subplots()
ax2.hist(df["medv"],bins=20)
st.pyplot(fig2)
```
This compact example uses numeric controls rather than exact original sliders; original ranges above. Streamlit reruns script on interactions; model load can be cached with st.cache_resource. Uploaded CSV must match schema/order; use feature_names_in_, validate values and row limit. If branch indentation wrong, variables from else unavailable for upload branch. Correlation heatmap association not causation. Histogram shows target distribution. Run streamlit run app.py, localhost:8501. Deliverable: single/batch prediction, CSV download, UI/chart screenshots, low-code explanation. Discussion: Streamlit data dashboards vs Gradio model demos, UI role and visualization. Neither replaces robust serving controls.

## P10 — Flask and Render (source: 4 pages)

**Problem:** Host churn predictor for remote clients.
Dataset: https://raw.githubusercontent.com/blastchar/telco-customer-churn/master/WA_Fn-UseC_-Telco-Customer-Churn.csv ; save churn.csv. Sheet drops customerID, label-encodes object columns, trains RandomForestClassifier, saves model.pkl. Flask loads model, GET / returns status, POST /predict converts JSON to DataFrame and predicts. Sheet has malformed Flask(name) and if name == "main"; correct to Flask(__name__) and if __name__ == "__main__". More importantly, sample JSON includes only nine features whereas model expects all remaining features; separate encoders not saved. TotalCharges may be string/blank and should be converted/imputed. Do not label encode continuous charges. Use training pipeline for categorical and numeric columns (supplementary safer design).
```python
# train_model.py — corrected teaching variant
import pandas as pd, joblib
from sklearn.compose import ColumnTransformer,make_column_selector
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
df=pd.read_csv("churn.csv").drop(columns="customerID")
df["TotalCharges"]=pd.to_numeric(df["TotalCharges"],errors="coerce")
X,y=df.drop(columns="Churn"),df["Churn"]
prep=ColumnTransformer([
 ("num",SimpleImputer(strategy="median"),make_column_selector(dtype_include="number")),
 ("cat",Pipeline([("impute",SimpleImputer(strategy="most_frequent")),
                  ("encode",OneHotEncoder(handle_unknown="ignore"))]),
  make_column_selector(dtype_exclude="number"))])
model=Pipeline([("prep",prep),("rf",RandomForestClassifier(random_state=42))])
Xt,Xv,yt,yv=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
model.fit(Xt,yt)
joblib.dump(model,"model.pkl")
```
```python
# app.py — corrected variant, raw category strings expected
from flask import Flask,request,jsonify
import pandas as pd,joblib
app=Flask(__name__)
model=joblib.load("model.pkl")
@app.get("/")
def home():
    return "Customer Churn Prediction API Running"
@app.post("/predict")
def predict():
    data=request.get_json(silent=True)
    cols=list(model.feature_names_in_)
    if not isinstance(data,dict) or set(data)!=set(cols):
        return jsonify({"required_fields":cols}),400
    try:
        row=pd.DataFrame([data],columns=cols)
        for col in ["SeniorCitizen","tenure","MonthlyCharges","TotalCharges"]:
            row[col]=pd.to_numeric(row[col],errors="raise")
        result=model.predict(row)[0]
    except (ValueError,TypeError):
        return jsonify({"error":"Invalid input"}),400
    return jsonify({"prediction":str(result)})
if __name__=="__main__":
    app.run()
```
Full test payload must use all features from trained CSV, e.g. take one raw row excluding customerID/Churn (convert pandas NaN to JSON null). Original encoded sample cannot be used unchanged with corrected variant. Install flask pandas scikit-learn joblib gunicorn. Procfile: web: gunicorn app:app. python train_model.py then python app.py (port 5000). Render lab: create separate GitHub repo with app.py, model.pkl, requirements.txt, Procfile; connect web service, build pip install -r requirements.txt, start gunicorn app:app (configure platform port if required). Public URL is generated by host, not pre-known. Gunicorn production WSGI server vs Flask development server; requirements fixes dependencies, Procfile declares launch command (platform may use explicit start command instead). Public access requires auth/rate limit/TLS, monitoring; hosting availability/cost not verified. Deliverable: training/API/deployment screenshots, public URL, cloud vs local explanation. No live deployment performed.

## P11 — FastAPI security (source: 4 pages)

**Problem:** Only authorized callers may access protected API. Sheet labels book recommendation but links energy CSV; neither dataset nor model is used by code. Focus on security demonstration.
Login form → validate credentials → sign JWT (HS256, exp 30 minutes, sub username) → client sends Authorization: Bearer token → server validates signature/expiry/claims → enforce permission.
Critical original flaw: OAuth2PasswordBearer only extracts a bearer string; original /secure-data returns success for any nonempty bearer token. JWT is not encryption, and creating it does not validate it. The lab hardcodes demo credentials/secret; never deploy them. Supplementary corrected demo:
```python
import os, secrets
from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm
from jose import jwt,JWTError
app=FastAPI()
SECRET_KEY=os.environ["JWT_SECRET"]
DEMO_PASSWORD=os.environ["DEMO_PASSWORD"]
ALGORITHM="HS256"
oauth2_scheme=OAuth2PasswordBearer(tokenUrl="login")
def unauthorized():
    return HTTPException(401,"Invalid credentials or token",headers={"WWW-Authenticate":"Bearer"})
@app.post("/login")
def login(form:OAuth2PasswordRequestForm=Depends()):
    if form.username!="admin" or not secrets.compare_digest(form.password,DEMO_PASSWORD):
        raise unauthorized()
    claims={"sub":form.username,"exp":datetime.now(timezone.utc)+timedelta(minutes=30)}
    return {"access_token":jwt.encode(claims,SECRET_KEY,algorithm=ALGORITHM),"token_type":"bearer"}
def current_user(token:str=Depends(oauth2_scheme)):
    try:
        claims=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM],options={"require_exp":True,"require_sub":True})
        if claims.get("sub")!="admin":
            raise unauthorized()
        return claims["sub"]
    except JWTError:
        raise unauthorized()
@app.get("/secure-data")
def secure_data(user:str=Depends(current_user)):
    return {"message":"Access granted to protected route"}
```
Install fastapi uvicorn python-jose passlib bcrypt python-multipart (sheet); corrected code uses environment variables and standard library compare_digest, not password hashing. Local demo only; production use identity provider, password hashing where appropriate, key rotation, issuer/audience validation, scopes/roles, revocation policy and HTTPS. Set random local JWT_SECRET and DEMO_PASSWORD outside repo. Run uvicorn app:app --reload. Swagger OAuth password form may request username/password rather than pasting token; use curl or API client with bearer header to test directly. Expected: valid token 200, absent/forged/expired token 401, authenticated but disallowed resource 403 in a role-aware system. OAuth is authorization framework, JWT token format; not synonymous. Deliverable: login, token (redact), protected/unauthorized endpoint, security explanation.

## P13 — API performance (source: 4 pages)

**Problem:** Measure latency/throughput under load. Sheet's weather endpoint is a rule, not trained model. It loads weather.csv but never uses it; source URL availability not verified. Minimal equivalent:
```python
from fastapi import FastAPI
app=FastAPI()
@app.get("/")
def home():
    return {"message":"Weather Prediction API Running"}
@app.get("/predict")
def predict(temp:float):
    result="Hot Weather" if temp>30 else "Moderate Weather" if temp>20 else "Cold Weather"
    return {"temperature":temp,"prediction":result}
```
Install fastapi uvicorn pandas; run uvicorn app:app --reload for demo, without reload for controlled benchmark. temp=35 Hot, 25 Moderate, 20 Cold, 30 Moderate. Postman GET localhost:8000/predict?temp=25 records elapsed time, status, JSON. JMeter: Thread Group 10 threads, ramp-up 5 s, loop 20, HTTP Request GET 127.0.0.1:8000/predict?temp=28. Add View Results Tree, Summary Report, Aggregate Report for demo; disable heavy GUI listeners for serious tests, use non-GUI mode. Planned requests=10×20=200, not 200 simultaneous. If 200 completed in 8 sec, throughput=25 req/s; 4 errors =2%; example only. Latency distinguishes time to first response from full elapsed response time in JMeter; record mean/min/max/p95/p99, throughput, error rate, hardware and concurrency. Scalability requires multiple loads and comparison; one run not proof. Deliverable: Postman/JMeter config/results, explanation of latency, throughput, load and scalability.

## P15 — Prefect orchestration (source: 4 pages)

**Problem:** Execute dependent data ingestion, preprocessing, training and saving reliably.
Sheet links Student Marks CSV but also explicitly provides six-row synthetic dataset; use that exact dataset for lab.
```csv
Marks,Target
45,50
55,60
65,70
75,80
85,90
95,100
```
```python
from prefect import flow,task
import pandas as pd,joblib
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
@task(retries=2)
def load_data():
    return pd.read_csv("student_marks.csv")
@task
def preprocess_data(df):
    return train_test_split(df[["Marks"]],df["Target"],test_size=.2,random_state=42)
@task
def train_model(X_train,y_train):
    return LinearRegression().fit(X_train,y_train)
@task
def save_model(model):
    joblib.dump(model,"model.pkl")
@flow
def training_pipeline():
    X_train,X_test,y_train,y_test=preprocess_data(load_data())
    model=train_model(X_train,y_train)
    save_model(model)
if __name__=="__main__":
    training_pipeline()
```
Install prefect pandas scikit-learn joblib; python flow.py. DAG=directed acyclic graph (dependencies, not necessarily purely sequential); load→preprocess→train→save. Retries=2 means up to two retries after first attempt; deterministic errors will recur. Tiny dataset lies exactly y=x+5; marks 70 predicts 75 given sufficient distinct training points. Test split two examples, four training; sheet does not evaluate model. Supplement add held-out metrics, atomic artifact writes and structured logging. Calling flow once does not establish recurring schedule; deployment/schedule/worker configuration needed. Deliverables: code, execution logs, artifact, execution report. Discussion: orchestration, scheduling, retries, logs, automated retraining.

## P19 — Explainable AI with SHAP (source: 4 pages)

**Problem:** Explain churn prediction locally and model behavior globally. Use same churn CSV as P10. Original drops nulls, encodes all object columns (including customerID), trains random forest and saves model; app independently uses category codes. This can create training-serving skew, treats TotalCharges as category and includes identity. Correct by dropping ID, numeric conversion, persisting encoder/pipeline (see P10). For TreeExplainer use transformed feature matrix and names from prep.get_feature_names_out(), fitted forest model.named_steps["rf"]. Explain positive churn class using model.classes_ rather than assuming index 1. SHAP version-dependent return shape: older list per class, newer array [rows,features,classes]; inspect shape before indexing. Original calls waterfall but labels it force plot; these are different visualizations.
**Worked question:** Baseline probability .30, contributions +.20 for contract, +.12 monthly charges, −.05 tenure; output .57 if explanations are in probability space. In general f(x)=base+sum(phi); output units may be log odds/raw score/probability depending on explainer. Not causation; correlated features complicate attribution. Global mean absolute SHAP highlights magnitude regardless of sign; local waterfall shows signed contributions to one prediction.
```python
# supplemental core for P10's corrected pipeline
import shap
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
prep=model.named_steps["prep"]
forest=model.named_steps["rf"]
Z=prep.transform(X_sample)
if hasattr(Z,"toarray"): Z=Z.toarray()
names=prep.get_feature_names_out()
explanation=shap.TreeExplainer(forest)(Z)
idx=list(forest.classes_).index("Yes")
if explanation.values.ndim==3:
    explanation=explanation[:,:,idx]
shap.plots.beeswarm(explanation,show=False)
st.pyplot(plt.gcf())
plt.close()
shap.plots.waterfall(explanation[0],show=False)
st.pyplot(plt.gcf())
plt.close()
```
Here model and X_sample must be supplied (load corrected pipeline, read raw CSV, drop ID/target, convert TotalCharges, select bounded evaluation sample). This is a partial integration example, not standalone app. Install streamlit pandas scikit-learn shap matplotlib joblib. Original app uses slider to choose row, predict, summary plot and waterfall. Use held-out data, sample/cache expensive explanations, avoid exposing personal attributes, validate additivity against model output. Deliverable: dashboard, prediction and explanation screenshots, report; discussion: XAI, feature importance, transparency, local/global distinction, production usefulness.

## P21 — Prometheus and Grafana (source: 4 pages)

**Problem:** Observe live API request count and latency. Sheet labels food delivery but links Titanic dataset, which code does not use. Toy endpoint value×5, not trained ML.
```python
from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
app=FastAPI()
Instrumentator().instrument(app).expose(app)
@app.get("/")
def home(): return {"message":"FastAPI Monitoring System Running"}
@app.get("/predict")
def predict(value:int): return {"input":value,"prediction":value*5}
```
requirements: fastapi, uvicorn, prometheus-fastapi-instrumentator. Dockerfile same as P6 but EXPOSE 8000 and CMD ["uvicorn","app:app","--host","0.0.0.0","--port","8000"].
Original Compose starts three services but lacks Prometheus scrape configuration. Supplement:
```yaml
# prometheus.yml
global:
  scrape_interval: 5s
scrape_configs:
  - job_name: fastapi
    static_configs:
      - targets: ['fastapi:8000']
```
```yaml
# docker-compose.yml (local lab only)
services:
  fastapi:
    build: .
    ports: ["127.0.0.1:8000:8000"]
  prometheus:
    image: prom/prometheus
    ports: ["127.0.0.1:9090:9090"]
    volumes: ["./prometheus.yml:/etc/prometheus/prometheus.yml:ro"]
  grafana:
    image: grafana/grafana
    ports: ["127.0.0.1:3000:3000"]
```
Run docker compose up --build; visit localhost:8000/predict?value=20 →100; /metrics exposes instrumentation. Prometheus localhost:9090 check Targets UP; Grafana localhost:3000 use configured login/change default; data source http://prometheus:9090 (Compose service DNS). Prometheus scrapes metrics, Grafana queries and visualizes; metrics are not logs or traces. Example PromQL if metric names available: sum(rate(http_requests_total[5m])); error ratio filter status label as actually exported; histogram_quantile(0.95,sum by(le)(rate(http_request_duration_seconds_bucket[5m]))). Inspect /metrics and labels before using queries. Counters accumulate, rates per second, histogram buckets approximate quantiles. Generate traffic using value 10/50/100. Observe request rate/latency; supplement: alerting, persistent volumes, access controls, log and trace pipelines, pin versions. Deliverable: API, metrics, target, dashboards, logs/analysis; discussion: observability, monitoring, logging vs metrics, reliability.

## P22 — Evidently + Prefect retraining (source: 4 pages)

**Problem:** Detect distribution shifts, then automate retraining when justified. Dataset monthly car sales: https://raw.githubusercontent.com/jbrownlee/Datasets/master/monthly-car-sales.csv ; save sales_data.csv. Original code uses first 12 reference rows, all later current rows, Report(metrics=[DataDriftPreset()]), run and save_html("drift_report.html"), returns True unconditionally, then LinearRegression on row index predicting Sales. This is NOT threshold-based drift detection as claimed: every execution retrains. Dataset header must be inspected, and datetime/target leakage avoided. Evidently imports vary by version; original uses legacy evidently.report and evidently.metric_preset. No exact installed version supplied.
**Original logic (pseudocode):**
load → split reference/current → report → return True → retrain → overwrite model.
**Corrected design (version-independent pseudocode):**
```
report = compute_drift(reference_features, current_features)
save_report(report)
drift_detected = extract_drift_flag(report) # adapt to installed Evidently API
if drift_detected AND sufficient_new_labels AND cooldown_elapsed:
    candidate = train_on_approved_training_window()
    metrics = evaluate(candidate, independent_later_validation_window)
    if passes_quality_and_safety_gates(metrics):
        register_versioned_candidate(candidate)
        approve_or_canary_deploy(candidate)
    else:
        retain_current_model()
```
Do not copy pseudocode as executable Python. The original Prefect flow/tasks pattern is as P15. The lab uses df.index.values.reshape(-1,1), y=df["Sales"], fit and joblib.dump; index-only model learns a time trend but ignores seasonality and has no hold-out validation. Use chronological train/validation/test and seasonal baseline. Data drift P(X) differs; concept drift P(y|X) differs; label/performance feedback may be delayed. A drift alert does not automatically establish model degradation. Example supplement: if 3 of 10 monitored features drift and policy threshold is .2, drift share .3 triggers investigation; threshold is illustrative, not Evidently default. Store report, timestamp, reference window, candidate metrics; keep old model and rollback. Schedule flow separately, avoid repeated retraining from same alert. Deliverable: report, flow logs, updated model generation evidence, workflow explanation. Discussion: threshold monitoring, retraining, Evidently detects shifts and Prefect coordinates execution. No report or retraining outcome claimed.

## Revision and integration with lectures

| Topic | Related study reference |
|---|---|
| DVC, MLflow, Prefect | Session 10 learning-system design, Session 11 controlled experiments |
| Docker, FastAPI, Streamlit, Flask | Serving learned model as operational system; cloud computing overlap |
| JWT and API performance | Decision/service boundaries and deployment constraints |
| SHAP | Model vs system correctness, feature contributions |
| Prometheus, Grafana, Evidently | Session 10 anomaly monitoring, data/concept drift and feedback |

Study scenario: Train classifier, record dataset hash with DVC and experiment parameters/metrics with MLflow, package in Docker, serve with FastAPI, protect endpoints and benchmark, observe metrics, investigate drift and retrain candidate through Prefect. Do not confuse drift with anomaly, model accuracy with business success, or experiment tracking with dataset versioning.

## Coverage and limitations
All twelve supplied lab sheets inventoried. This reference captures their main workflows, examples, commands, questions and known defects; code is reconstructed rather than verbatim, with some snippets requiring preceding objects or environment setup. No actual external dataset download, package-version validation, benchmark, model training, security penetration test or deployment was performed. Missing lab numbers are not presumed part of AI exam scope. Session 10 CNN/pooling/ViT or embedding code is not among these twelve sheets. Ask for course handout or portal index to confirm applicability and whether other labs exist.
