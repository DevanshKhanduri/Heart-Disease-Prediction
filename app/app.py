from flask import Flask, render_template, request
import joblib
import pandas as pd
from utils import encode_sex, encode_yes_no, one_hot_chestpain, one_hot_recg, one_hot_sts, generate_advice, risk_level

# Initialize Flask app
app = Flask(__name__)

# Load trained model
model = joblib.load('model.pkl')

MODEL_COLUMNS = ['Age', 'Sex', 'RestingBP', 'Cholesterol',
                 'FastingBS', 'MaxHR', 'ExerciseAngina',
                 'Oldpeak', 'ChestPainType_ASY', 'ChestPainType_ATA',
                 'ChestPainType_NAP', 'ChestPainType_TA', 'RestingECG_LVH',
                 'RestingECG_Normal', 'RestingECG_ST', 'ST_Slope_Down',
                 'ST_Slope_Flat', 'ST_Slope_Up']

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    # Get form inputs
    age = int(request.form['age'])
    sex = request.form['sex']
    bp = float(request.form['bp'])
    chol = float(request.form['chol'])
    cpt = request.form['cpt']
    ea = request.form['ea']
    fbs = request.form['fbs']
    recg = request.form['recg']
    mhr = float(request.form['mhr'])
    oldpeak = float(request.form['oldpeak'])
    sts = request.form['sts']

    # Encode inputs
    sex_encoded = encode_sex(sex)
    ea_encoded = encode_yes_no(ea)
    fbs_encoded = encode_yes_no(fbs)
    cpt_dict = one_hot_chestpain(cpt)
    recg_dict = one_hot_recg(recg)
    sts_dict = one_hot_sts(sts)

    # Build input dictionary
    input_data = {
        'Age': age,
        'Sex': sex_encoded,
        'RestingBP': bp,
        'Cholesterol': chol,
        'FastingBS': fbs_encoded,
        'MaxHR': mhr,
        'ExerciseAngina': ea_encoded,
        'Oldpeak': oldpeak
    }
    input_data.update(cpt_dict)
    input_data.update(recg_dict)
    input_data.update(sts_dict)

    # Ensure correct column order
    df_input = pd.DataFrame([input_data])[MODEL_COLUMNS]

    # Prediction
    prediction = model.predict(df_input)[0]
    prob = model.predict_proba(df_input)[0][1]

    # Risk level and advice
    level = risk_level(prob)
    advice = generate_advice(bp, chol, oldpeak)

    # Build final output
    result = "Heart Disease Detected! ⚠️" if prediction == 1 else "No Heart Disease Detected. ✅"
    output = f"{result}\nEstimated Risk Level: {level} ({prob*100:.1f}%)"
    if advice:
        output += "\n\nAdvice:\n" + "\n".join(advice)

    # Render template with form values retained
    return render_template(
        'index.html',
        prediction_text=output,
        age=age, sex=sex, bp=bp, chol=chol,
        cpt=cpt, ea=ea, fbs=fbs, recg=recg,
        mhr=mhr, oldpeak=oldpeak, sts=sts
    )

if __name__ == '__main__':
    app.run(debug=True)
