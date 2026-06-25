import os
import joblib
import pandas as pd
from flask import Flask, request, render_template

app = Flask(__name__)

# ----------------------------------------------------------
# Cargar el pipeline de producción al iniciar la app
# ----------------------------------------------------------
MODEL_PATH = os.path.join(os.path.dirname(__file__), "modelo_final.pkl")

try:
    pipeline = joblib.load(MODEL_PATH)
    print(f"[OK] Pipeline cargado desde '{MODEL_PATH}'")
except FileNotFoundError:
    pipeline = None
    print(f"[ERROR] No se encontró '{MODEL_PATH}'. Ejecuta export_pipeline.py en tu notebook primero.")

# Columnas en el orden exacto que espera el pipeline
FEATURE_COLS = [
    'duration', 'days_left',
    'airline', 'source_city', 'departure_time',
    'stops', 'arrival_time', 'destination_city', 'class'
]


@app.route("/", methods=["GET", "POST"])
def index():
    prediction = None
    error = None

    if request.method == "POST":
        if pipeline is None:
            error = "El modelo no está disponible. Contacta al administrador."
        else:
            try:
                # Capturar valores del formulario
                input_data = {
                    "duration":         float(request.form["duration"]),
                    "days_left":        int(request.form["days_left"]),
                    "airline":          request.form["airline"],
                    "source_city":      request.form["source_city"],
                    "departure_time":   request.form["departure_time"],
                    "stops":            request.form["stops"],
                    "arrival_time":     request.form["arrival_time"],
                    "destination_city": request.form["destination_city"],
                    "class":            request.form["class"],
                }

                # Construir DataFrame con columnas en el orden correcto
                df_input = pd.DataFrame([input_data], columns=FEATURE_COLS)

                # Predecir
                precio_estimado = pipeline.predict(df_input)[0]

                # Formatear resultado
                prediction = f"INR {precio_estimado:,.0f}"

            except KeyError as e:
                error = f"Campo faltante en el formulario: {e}"
            except ValueError as e:
                error = f"Valor inválido en el formulario: {e}"
            except Exception as e:
                error = f"Error durante la predicción: {e}"

    return render_template("index.html", prediction=prediction, error=error)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)