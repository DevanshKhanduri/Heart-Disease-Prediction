
# Heart Disease Prediction Web App 🫀

A Flask-based web application that predicts the risk of heart disease using a trained **Random Forest Classifier**. The app provides a **probability-based risk level** and personalized advice based on the user's input.

---

## **Features**

- Predicts **Heart Disease presence** based on user input.
- Shows **estimated risk level** (Low, Moderate, High).
- Provides **health advice** based on inputs (e.g., blood pressure, cholesterol, ST depression).
- Generates a **downloadable PDF report** containing prediction results and advice.
- Allows users to **send the report via email** directly from the app.
- Retains form inputs after prediction for easy editing.
- Clean, user-friendly web interface.
- Modular structure with **utils.py** for reusable functions.

---

## **Dataset**

- The dataset contains **918 rows** and **12 columns/features**.
- Features include: [Age, Sex, RestingBP, RestingBP, FastingBS, MaxHR, ExerciseAngina, Oldpeak, ChestPainType, RestingECG, ST_Slope]
- Target: `Heart Disease` (0 = no disease, 1 = disease)

---

## **Project Structure**

```
HEART DISEASE PREDICTION PROJECT/
│
├── app/                                  # Contains the Flask web app code
│   ├── static/                           # Folder for static files like CSS
│   │   └── style.css                     # Stylesheet for frontend design
│   ├── templates/                        # Folder for HTML templates
│   │   └── index.html                    # Main HTML page for user input and results
│   ├── app.py                            # Flask app: handles routing and predictions
│   ├── model.pkl                         # Trained ML model saved using pickle
│   ├── requirements.in                   # Base list of dependencies
│   └── utils.py                          # Helper functions for data processing or predictions
│
├── Data/                                 # Folder containing raw or processed datasets
│   └── heart_disease.csv                 # Dataset used for training/testing the model
│
├── images/                               # Folder for visual outputs and graphs
│   ├── confusion_matrix.png              # Confusion matrix showing model performance
│   └── feature_importance.png            # Feature importance of each feature
│
├── Notebooks/                            # Jupyter notebooks for data analysis and modeling
│   └── train_model.ipynb                 # Notebook for training, evaluating, and saving the model
│
├── venv/                                 # Virtual environment directory for dependency isolation
│
├── .env                                  # Stores secrets (email, password, API keys)
│
├── .gitignore                            # Tells Git what to ignore
│
├── README.md                             # Project description, setup instructions, usage guide
├── requirements.txt                      # Complete list of required Python packages
```

---

## **Installation**

1. Clone this repository:

```bash
git clone <your-repo-url>
cd HeartDiseaseApp
```

2. Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate       # Windows
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

> Make sure `requirements.txt` includes at least:
> ```
> flask
> pandas
> numpy
> scikit-learn
> joblib
> ```

4. Ensure the trained model file (`model.pkl`) is in the project root.

---

## **Usage**

1. Run the Flask app:

```bash
python app/app.py
```

2. Open your browser and go to:

```
http://127.0.0.1:5000/
```

3. Fill in the form with your details:

- Age
- Gender
- Blood Pressure
- Cholesterol
- Chest Pain Type (ASY, ATA, NAP, TA)
- Exercise Angina (Yes / No)
- Fasting Blood Sugar (Yes / No)
- Resting ECG
- Max Heart Rate
- Oldpeak
- ST Slope

4. Click **Predict** to see:

- Heart Disease Prediction
- Estimated Risk Level (probability)
- Personalized advice

5. After viewing your prediction:

- Click Download PDF to save your prediction results and advice as a PDF file.
- Enter your email address in the provided field.
- Click Send Report to receive the prediction results and advice directly in your email inbox.

---

## **How It Works**

- The app uses a **Random Forest Classifier** trained on a heart disease dataset.  
- Inputs are **encoded and one-hot encoded** to match model training.  
- The model predicts **disease presence** and outputs **probability**.  
- The probability is translated into a **risk level** (Low, Moderate, High).  
- Additional **advice** is given based on blood pressure, cholesterol, and ST depression (Oldpeak).
- After the prediction, the app allows you to **download a PDF report**, which includes.  
- You can also **send the report to your email** directly from the app.

---

## **Example Output**

```
Heart Disease Detected! ⚠️
Estimated Risk Level: Moderate risk (39.0%)

Advice:
⚠️ High blood pressure detected: Monitor regularly.
⚠️ High cholesterol: Consider diet modifications.
```

---

## **Results**

### **Confusion Matrix**

![Confusion Matrix](./images/confusion_matrix.png)


### **Feature Importance**

![Feature Importance](./images/feature_importance.png)

---

## **Future Improvements**

- Add **feature importance visualization**.  
- Deploy the app online (Heroku, Render, Railway).  
- Enable **user login** to save past predictions.
- Compare **different models** (Logistic Regression, XGBoost) for better accuracy.

---

## **License**

This project is for **educational purposes**. Not intended for medical diagnosis. Always consult a doctor for health concerns.

---

## **Author**

Devansh Khanduri
