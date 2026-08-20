from flask import Flask, request
import pandas as pd
import joblib
from datetime import datetime

app = Flask(__name__)

# Load the trained Medi-Mate AI model
model = joblib.load("medi_mate_model.pkl")
encoder = joblib.load("medi_mate_encoder.pkl")


@app.route("/", methods=["GET", "POST"])
def home():

    result = ""

    if request.method == "POST":

        patient_name = request.form["patient_name"]
        medication = request.form["medication"]
        doses = int(request.form["doses"])
        missed = int(request.form["missed"])
        morning_time = request.form.get("morning_time", "")
        evening_time = request.form.get("evening_time", "")

        # Calculate adherence
        total_doses = doses * 7

        if total_doses > 0:
            taken_doses = total_doses - missed
            adherence = (taken_doses / total_doses) * 100
        else:
            adherence = 0
     # AI prediction using the trained ML model
        late_doses = 0
        consecutive_misses = 0

        morning_adherence = adherence
        afternoon_adherence = adherence
        night_adherence = adherence

        input_data = pd.DataFrame([[
            missed,
            late_doses,
            consecutive_misses,
            morning_adherence,
            afternoon_adherence,
            night_adherence,
            adherence
        ]], columns=[
            "missed_last_7_days",
            "late_last_7_days",
            "consecutive_misses",
            "morning_adherence",
            "afternoon_adherence",
            "night_adherence",
            "adherence_percentage"
        ])

        prediction = model.predict(input_data)

        predicted_risk = encoder.inverse_transform(prediction)[0]
       
        # Caregiver alert
        if predicted_risk.lower() == "high":
            caregiver_alert = """
            <div style="
                background-color: #ffe6e6;
                border: 2px solid #ff4d4d;
                border-radius: 10px;
                padding: 15px;
                margin-top: 15px;
            ">
                <h3>🚨 Caregiver Alert</h3>
                <p>
                    Patient adherence is low and the AI has detected
                    a high-risk medication adherence pattern.
                </p>
                <p>
                    Please consider contacting the patient and
                    ensuring medication is taken as prescribed.
                </p>
            </div>
            """
        else:
            caregiver_alert = ""

        # Determine risk level
        if adherence >= 90:
            risk = "Low Risk 🟢"
        elif adherence >= 75:
            risk = "Moderate Risk 🟡"
        else:
            risk = "High Risk 🔴"
            # Save patient analysis to history
        history_file = r"C:\Users\DELL\medi_mate_history.csv"

        history_data = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "patient_name": patient_name,
            "medication": medication,
            "doses_per_day": doses,
            "missed_doses": missed,
            "adherence_percentage": round(adherence, 2),
            "risk_level": risk,
            "ai_predicted_risk": predicted_risk
        }

        history_df = pd.DataFrame([history_data])

        import os

        if os.path.exists(history_file):
            history_df.to_csv(
                history_file,
                mode="a",
                header=False,
                index=False
            )
        else:
            history_df.to_csv(
                history_file,
                index=False
            )
# Personalized recommendation
        if adherence >= 90:
            recommendation = (
                "Great job! Your medication adherence is good. "
                "Continue following your medication schedule regularly."
            )

        elif adherence >= 75:
            recommendation = (
                "Your adherence is moderate. "
                "Try setting daily medication reminders and keeping "
                "your medicines in a convenient location."
            )

        else:
            recommendation = (
                "Your adherence is low. "
                "Consider setting multiple reminders, maintaining a "
                "fixed medication routine, and contacting your healthcare "
                "provider if you are frequently missing doses."
            ) 
            # Read patient history
        try:
            history = pd.read_csv(
                r"C:\Users\DELL\medi_mate_history.csv"
            )

            patient_history = history[
                history["patient_name"] == patient_name
            ]

            history_html = patient_history.to_html(
    index=False,
    border=0,
    classes="history-table"
)
    

        except FileNotFoundError:
            history_html = "<p>No previous history available.</p>"
            # Prepare adherence trend
        if not patient_history.empty:
            adherence_values = patient_history["adherence_percentage"].tolist()
            trend_text = " → ".join(
                [f"{value:.2f}%" for value in adherence_values]
            )
        else:
            trend_text = "No adherence history available."

        result = f"""
        <hr>
        <h2>🩺 Patient Overview</h2>

        <p><b>👤 Patient:</b> {patient_name}</p>

        <p><b>💊 Medication:</b> {medication}</p>

        <hr>
        <h3>📈 Adherence Trend</h3>

        <p><b>History:</b> {trend_text}</p>
        <h2>📊 Adherence Analysis</h2>

        <p><b>Patient:</b> {patient_name}</p>

        <p><b>Medication:</b> {medication}</p>

        <p><b>Expected doses in 7 days:</b> {total_doses}</p>

        <p><b>Missed doses:</b> {missed}</p>

        <p><b>Adherence:</b> {adherence:.2f}%</p>

        <p>
            <b>Adherence Status:</b>
            {"🟩" * int(adherence // 10)}
            {"⬜" * (10 - int(adherence // 10))}
        </p>

        <h3>Risk Level: {risk}</h3>

        <h3>🤖 AI Predicted Risk: {predicted_risk}</h3>

        {caregiver_alert}

        <h3>💡 Medi-Mate Recommendation</h3>

        <p>{recommendation}</p>
        <h3>📜 Patient History</h3>

        {history_html}
        <h3>⏰ Medication Reminder Schedule</h3>

        <p>🌅 Morning Dose: <b>{morning_time}</b></p>

        <p>🌙 Evening Dose: <b>{evening_time}</b></p>
      
        """


    return f"""
    <!DOCTYPE html>

    <html>

    <head>

  <title>Medi-Mate AI</title>

   
</head>
    <body>

        <h1>💊 Welcome to Medi-Mate AI</h1>

        <h3>AI-Powered Medication Adherence Assistant</h3>

        <form method="POST">

            <label>Patient Name:</label><br>

            <input type="text" name="patient_name" required>

            <br><br>


            <label>Medication:</label><br>

            <input type="text" name="medication" required>

            <br><br>


            <label>Doses per day:</label><br>

            <input type="number" name="doses" min="1" required>

            <br><br>
            <label>Morning Reminder:</label><br>
            <input type="time" name="morning_time">

            <br><br>

            <label>Evening Reminder:</label><br>
            <input type="time" name="evening_time">

            <br><br>


            <label>Missed doses:</label><br>

            <input type="number" name="missed" min="0" required>

            <br><br>


            <button type="submit">

                Analyze Adherence

            </button>

        </form>
        <hr>

        <h2>🤖 Ask Medi-Mate</h2>

        <form action="/assistant" method="POST">

            <label>Ask a medication-adherence question:</label><br>

            <input
                type="text"
                name="question"
                placeholder="e.g. What if I missed a dose?"
                required
            >

            <br><br>

            <button type="submit">
                Ask Medi-Mate 🤖
            </button>

        </form>

        {result}


    </body>

    </html>
    """
@app.route("/assistant", methods=["POST"])
def assistant():

    question = request.form.get("question", "").lower()

    if "missed" in question or "forgot" in question:
        answer = (
            "If you missed a medication dose, check the medication "
            "instructions or contact your healthcare professional. "
            "Do not take a double dose unless you have been specifically "
            "instructed to do so."
        )

    elif "adherence" in question or "important" in question:
        answer = (
            "Medication adherence means taking your medicines according "
            "to the prescribed schedule. Good adherence can help your "
            "treatment work as intended."
        )

    elif "remember" in question or "reminder" in question:
        answer = (
            "You can use medication reminders, keep your medicine in "
            "an appropriate visible place, and follow a consistent routine. "
            "Medi-Mate can also display your reminder schedule."
        )

    elif "high risk" in question or "risk" in question:
        answer = (
            "A high adherence-risk result means the current medication "
            "pattern may require attention. Consider contacting your "
            "healthcare professional for appropriate guidance."
        )

    else:
        answer = (
            "I can help with general medication-adherence questions. "
            "Try asking about missed doses, adherence, reminders, or risk."
        )

    return f"""
    <h2>🤖 Medi-Mate Assistant</h2>

    <p><b>Your question:</b> {question}</p>

    <p><b>Medi-Mate:</b> {answer}</p>

    <br>

    <a href="/">⬅ Back to Medi-Mate</a>
    """

if __name__ == "__main__":

    app.run(debug=True)