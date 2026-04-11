
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
from sklearn.preprocessing import LabelEncoder
import xgboost as xgb
import mlflow
import mlflow.sklearn
import warnings
warnings.filterwarnings('ignore')

# Connect
engine = create_engine('postgresql://retailiq:retailiq123@localhost:5432/retailiq')

# Build features from SQL
query = """
SELECT 
    customer_id,
    COUNT(order_id) as total_orders,
    SUM(total_revenue) as total_spent,
    AVG(total_revenue) as avg_order_value,
    AVG(item_count) as avg_items_per_order,
    MAX(ordered_at) as last_order_date,
    MIN(ordered_at) as first_order_date,
    SUM(freight) as total_freight,
    COUNT(CASE WHEN order_status = 'delivered' THEN 1 END) as delivered_orders,
    COUNT(CASE WHEN order_status = 'cancelled' THEN 1 END) as cancelled_orders,
    STDDEV(total_revenue) as revenue_stddev,
    MAX(total_revenue) as max_order_value,
    MIN(total_revenue) as min_order_value,
    COUNT(DISTINCT customer_city) as cities_ordered_from
FROM fct_orders
GROUP BY customer_id, customer_city
"""

df = pd.read_sql(query, engine)
print(f"Loaded {len(df):,} customers")

# Feature engineering
df['last_order_date'] = pd.to_datetime(df['last_order_date'])
df['first_order_date'] = pd.to_datetime(df['first_order_date'])
reference_date = df['last_order_date'].max()
df['recency_days'] = (reference_date - df['last_order_date']).dt.days
df['customer_age_days'] = (df['last_order_date'] - df['first_order_date']).dt.days
df['cancel_rate'] = df['cancelled_orders'] / df['total_orders']
df['freight_ratio'] = df['total_freight'] / df['total_spent']

# Define churn: no order in last 180 days
df['churned'] = (df['recency_days'] > 180).astype(int)
print(f"Churned customers: {df['churned'].sum():,} ({df['churned'].mean()*100:.1f}%)")

# Features
features = [
    'total_freight', 'delivered_orders', 'max_order_value',
    'avg_items_per_order', 'freight_ratio', 'total_spent',
    'avg_order_value', 'total_orders'
]

X = df[features].fillna(0)
y = df['churned']

# Split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"Training: {len(X_train):,} | Test: {len(X_test):,}")

# MLflow tracking
mlflow.set_experiment("retailiq_churn")

with mlflow.start_run(run_name="xgboost_churn"):
    # Train XGBoost
    model = xgb.XGBClassifier(
    n_estimators=500,
    max_depth=7,
    learning_rate=0.03,
    subsample=0.8,
    colsample_bytree=0.7,
    min_child_weight=5,
    gamma=0.1,
    reg_alpha=0.1,
    reg_lambda=1.5,
    scale_pos_weight=0.4,
    random_state=42,
    eval_metric='auc'
    )
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, y_prob)

    # Log to MLflow
    mlflow.log_param("n_estimators", 100)
    mlflow.log_param("max_depth", 5)
    mlflow.log_metric("auc_roc", auc)
    mlflow.sklearn.log_model(model, "churn_model")

    print("\n--- Model Results ---")
    print(f"AUC-ROC Score: {auc:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))

    # Feature importance
    importance = pd.DataFrame({
        'feature': features,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)

    print("\nTop Features:")
    print(importance.to_string(index=False))

print("\nModel training complete!")
