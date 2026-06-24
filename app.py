# app.py
from flask import Flask, render_template, request
import pandas as pd
import joblib

app = Flask(__name__)

# ================= LOAD MODEL & ARTIFACTS =================
model = joblib.load("rf_model.pkl")
model_columns = joblib.load("model_columns.pkl")
best_threshold = joblib.load("best_threshold.pkl")


# ================= PREPROCESS FUNCTION =================
def preprocess_data(data: pd.DataFrame):
    """
    Preprocess dữ liệu giống hệt giai đoạn train
    """
    data = data.copy()

    # Map Yes/No -> 1/0
    if "DoesOvertime" in data.columns:
        data["DoesOvertime"] = data["DoesOvertime"].map({"Yes": 1, "No": 0})

    # One-hot encoding
    categorical_cols = [
        "Department", "Designation", "MaritalStatus",
        "City", "EducationQualification", "Gender"
    ]

    data_encoded = pd.get_dummies(
        data,
        columns=categorical_cols,
        drop_first=True
    )

    # Bool -> int
    bool_cols = data_encoded.select_dtypes(include="bool").columns
    data_encoded[bool_cols] = data_encoded[bool_cols].astype(int)

    # Drop cột không dùng cho ML
    drop_cols = ["EmployeeID", "FullName", "DateOfJoining", "LeftCompany"]
    data_encoded.drop(columns=drop_cols, errors="ignore", inplace=True)

    # Align columns với lúc train
    data_encoded = data_encoded.reindex(
        columns=model_columns,
        fill_value=0
    )

    return data_encoded


# ================= ROUTES =================
@app.route("/", methods=["GET"])
def hcm_home():
    """
    Trang ERP HCM mock + upload file
    """
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    """
    Nhận file upload và dự đoán + hiển thị bảng + chi tiết nhân viên
    """
    file = request.files.get("file")

    if not file or file.filename == "":
        return "❌ No file uploaded", 400

    # ===== 1. Read uploaded CSV =====
    data = pd.read_csv(file)

    # ===== 2. Check cột bắt buộc =====
    required_cols = ["EmployeeID", "FullName", "Department", "Designation"]
    missing_cols = [c for c in required_cols if c not in data.columns]

    if missing_cols:
        return f"❌ Missing columns: {missing_cols}", 400

    # ===== 3. Data cho TABLE (gọn) =====
    table_df = data[required_cols].copy()

    # ===== 4. Data cho MODAL (full) =====
    full_df = data.copy()

    # ===== 5. Preprocess & Predict =====
    X = preprocess_data(data)
    probs = model.predict_proba(X)[:, 1]

    table_df["Probability"] = probs.round(3)
    table_df["Prediction"] = table_df["Probability"].apply(
        lambda x: "High Risk" if x >= best_threshold else "Low Risk"
    )

    # gắn kết quả vào full data để xem chi tiết
    full_df["Probability"] = table_df["Probability"]
    full_df["Prediction"] = table_df["Prediction"]

    # ===== 6. Convert for Jinja =====
    employees = table_df.to_dict(orient="records")
    employees_full = full_df.to_dict(orient="records")

    return render_template(
        "result.html",
        employees=employees,              # dùng cho bảng
        employees_full=employees_full,    # dùng cho modal chi tiết
        total=len(employees),
        high_risk=sum(1 for e in employees if e["Prediction"] == "High Risk"),
        low_risk=sum(1 for e in employees if e["Prediction"] == "Low Risk")
    )


# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)
