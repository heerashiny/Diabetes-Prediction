# 🩺 Diabetes Prediction & Food Advisory System

A full-stack machine learning web application that predicts diabetes risk from patient health data and helps users make better food choices through an integrated food image recognition system — built end-to-end with Flask, Scikit-learn, and TensorFlow.

---

## 🎯 Overview

This project combines two ML pipelines into one working application:

1. **Diabetes Risk Prediction** — a Logistic Regression model trained on patient health metrics (glucose, BMI, insulin, age, pregnancies, etc.) to predict diabetes risk in real time.
2. **Food Recognition System** — a custom-trained Convolutional Neural Network (CNN), with a MobileNetV2 (pretrained on ImageNet) fallback for foods outside the custom model's classes, that identifies food from an uploaded image and returns dietary guidance tailored to the user's diabetes risk profile.

The result is an interactive health assistant: users register, get a diabetes risk prediction, and can then scan meals to receive personalized food recommendations, all wrapped in a Flask web app with user accounts and downloadable PDF health reports.

---

## ✨ Key Features

- 🔐 **User authentication** — registration, login, and password recovery (SQLite-backed)
- 🧪 **Diabetes risk prediction** — Logistic Regression model on the Pima Indians Diabetes dataset
- 📷 **Food image scanning** — custom CNN classifier with a MobileNetV2 fallback for broader food recognition
- 🥗 **Personalized food guidance** — dedicated recommendation pages (recommended foods, foods to avoid, exercise tips, pregnancy-specific advice) based on prediction results
- 📄 **PDF health report generation** — users can download a summary of their results via ReportLab
- 💾 **Saved foods tracker** — users can save scanned foods to review later
- 👤 **User profile management** — track age, height, weight, and health details over time

---

## 🛠️ Tech Stack

| Category | Tools |
|---|---|
| Backend | Python, Flask |
| Machine Learning | Scikit-learn (Logistic Regression), TensorFlow/Keras (CNN, MobileNetV2) |
| Data Handling | Pandas, NumPy |
| Database | SQLite |
| Report Generation | ReportLab |
| Image Processing | Pillow (PIL) |

---

## 📊 Dataset

**Pima Indians Diabetes Dataset** (`diabetes.csv`)
- Health indicators used: Pregnancies, Glucose, Blood Pressure, Skin Thickness, Insulin, BMI, Diabetes Pedigree Function, Age
- Target: binary diabetes outcome (positive/negative)

Food recognition is trained on a custom image dataset covering everyday food categories (fruits, vegetables, proteins, dairy, and sugary foods).

---

## ⚙️ How It Works

1. **User registers/logs in** → account and health profile stored in SQLite
2. **User submits health metrics** → Logistic Regression model returns a diabetes risk prediction
3. **User scans a food image** → custom CNN attempts classification first; if confidence is below threshold, the app falls back to MobileNetV2 for broader recognition
4. **App returns dietary guidance** → recommended foods, foods to avoid, and exercise tips based on the user's risk profile
5. **User can download a PDF report** summarizing their results

---

## 🚀 Running Locally

```bash
# Clone the repository
git clone https://github.com/heerashiny/Diabetes-Prediction.git
cd Diabetes-Prediction

# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

The app will be available at `http://localhost:5000`.

> Note: On first run, if a trained food-classification model isn't found, the app will automatically retrain the CNN using `train_model.py`.

---

## 📁 Project Structure

```
├── app.py               # Main Flask application (routes, auth, prediction logic)
├── train_model.py       # CNN training script for food image classification
├── diabetes.csv         # Pima Indians Diabetes dataset
├── model.pkl            # Trained Logistic Regression model
├── database.db          # SQLite database (users, profiles, saved foods)
├── requirements.txt     # Project dependencies
```

---

## 🔮 Future Improvements

- Expand the food image dataset for broader recognition coverage
- Add model evaluation metrics (accuracy, precision, recall) to the README for transparency
- Migrate from SQLite to a production-grade database for deployment
- Add unit tests for prediction and recommendation logic

---

## 👤 Author

**Heera Shiny**
B.Tech, Artificial Intelligence and Data Science
[LinkedIn](https://www.linkedin.com/in/heerashiny-234838297) · [GitHub](https://github.com/heerashiny)
