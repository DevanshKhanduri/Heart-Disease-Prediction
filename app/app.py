from flask import Flask, render_template, request
import joblib
import pandas as pd
from utils import encode_sex, encode_yes_no, one_hot_chestpain, one_hot_recg, one_hot_sts, generate_advice, risk_level
from fpdf import FPDF
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import io
from flask import send_file, make_response
from flask import jsonify

from dotenv import load_dotenv
import os

load_dotenv()  # Load variables from .env file

EMAIL = os.getenv("EMAIL")
PASSWORD = os.getenv("PASSWORD")


#.............................. 

# Initialize Flask app
app = Flask(__name__)

# Load trained model
model = joblib.load('app/model.pkl')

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
    name = request.form['name']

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
    result = "Heart Disease Detected!" if prediction == 1 else "No Heart Disease Detected."
    output = f"{result}\nEstimated Risk Level: {level} ({prob*100:.1f}%)"
    if advice:
        output += "\n\nAdvice:\n" + "\n".join(advice)

    # Render template with form values retained
    return render_template(
        'index.html',
        prediction_text=output,
        age=age, sex=sex, bp=bp, chol=chol,
        cpt=cpt, ea=ea, fbs=fbs, recg=recg,
        mhr=mhr, oldpeak=oldpeak, sts=sts,
        name=name
    )

# ----------------- ✅ Common PDF Generator -----------------
def generate_pdf_report(name, age, sex, bp, chol, fbs, recg, mhr, ea, oldpeak, sts, prediction_text):
    """Generates a complete PDF report and returns it as bytes."""
    def safe_text(text):
        return str(text).encode('latin-1', 'replace').decode('latin-1')

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, txt="Heart Disease Prediction Report", ln=True, align='C')
    pdf.ln(10)

    # ---------------- Patient Details ----------------
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Patient Details:", ln=True)
    current_y = pdf.get_y()
    pdf.line(10, current_y, 200, current_y)
    pdf.ln(5)

    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(0, 10, safe_text(
        f"Name: {name}\n"
        f"Age: {age}\n"
        f"Sex: {sex}\n"
        f"Blood Pressure: {bp}\n"
        f"Cholesterol: {chol}\n"
        f"Fasting Blood Sugar: {fbs}\n"
        f"Rest ECG: {recg}\n"
        f"Max Heart Rate: {mhr}\n"
        f"Exercise Induced Angina: {ea}\n"
        f"Oldpeak: {oldpeak}\n"
        f"ST Slope: {sts}\n"
    ))

    # ---------------- Prediction ----------------
    pdf.ln(10)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Prediction Result:", ln=True)
    pdf.set_font("Arial", "", 12)

    # Ensure proper newlines in multi-line prediction text
    cleaned_text = safe_text(prediction_text.replace('<br>', '\n').replace('<b>', '').replace('</b>', ''))
    pdf.multi_cell(0, 10, cleaned_text)

    # ---------------- Footer Note ----------------
    pdf.ln(10)
    pdf.set_font("Arial", "I", 10)
    pdf.multi_cell(0, 8, safe_text(
        "Note: This prediction is based on a machine learning model and should not replace "
        "professional medical advice. Please consult a doctor for confirmation."
    ))

    # Return as bytes (for download or email)
    return pdf.output(dest='S').encode('latin-1', 'replace')


# ----------------- ✅ Download PDF -----------------
@app.route('/download_pdf', methods=['POST'])
def download_pdf():
    pdf_bytes = generate_pdf_report(
        name=request.form.get('name', 'N/A'),
        age=request.form.get('age', 'N/A'),
        sex=request.form.get('sex', 'N/A'),
        bp=request.form.get('bp', 'N/A'),
        chol=request.form.get('chol', 'N/A'),
        fbs=request.form.get('fbs', 'N/A'),
        recg=request.form.get('recg', 'N/A'),
        mhr=request.form.get('mhr', 'N/A'),
        ea=request.form.get('ea', 'N/A'),
        oldpeak=request.form.get('oldpeak', 'N/A'),
        sts=request.form.get('sts', 'N/A'),
        prediction_text=request.form.get('prediction_text', 'N/A')
    )

    safe_name = request.form.get('name', 'patient')
    response = make_response(pdf_bytes)
    response.headers.set('Content-Type', 'application/pdf')
    response.headers.set('Content-Disposition', f'attachment; filename={safe_name}_heart_report.pdf')
    return response


# ----------------- ✅ Send Email with Same PDF -----------------
@app.route('/send_email', methods=['POST'])
def send_email():
    try:
        user_email = request.form['email']

        pdf_bytes = generate_pdf_report(
            name=request.form.get('name', ''),
            age=request.form.get('age', ''),
            sex=request.form.get('sex', ''),
            bp=request.form.get('bp', ''),
            chol=request.form.get('chol', ''),
            fbs=request.form.get('fbs', ''),
            recg=request.form.get('recg', ''),
            mhr=request.form.get('mhr', ''),
            ea=request.form.get('ea', ''),
            oldpeak=request.form.get('oldpeak', ''),
            sts=request.form.get('sts', ''),
            prediction_text=request.form.get('prediction_text', '')
        )

        sender_email = EMAIL   
        app_password = PASSWORD   
        subject = "Your Heart Disease Prediction Report"
        body = (
            "Dear User,\n\n"
            "Please find attached your complete heart disease prediction report.\n\n"
            "Best Regards,\nHeartCare System"
        )

        msg = MIMEMultipart()
        msg["From"] = sender_email
        msg["To"] = user_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        # Attach the PDF
        attachment = MIMEApplication(pdf_bytes, _subtype="pdf")
        attachment.add_header("Content-Disposition", "attachment", filename="Heart_Report.pdf")
        msg.attach(attachment)

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(sender_email, app_password)
            server.send_message(msg)

        # ✅ Return JSON confirmation instead of opening new page
        return jsonify({"success": True, "message": "✅ Report sent successfully!"})

    except Exception as e:
        return jsonify({"success": False, "message": f"❌ Error sending email: {e}"})



if __name__ == '__main__':
    app.run(debug=True)
