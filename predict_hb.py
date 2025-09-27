import pandas as pd
import joblib
import serial
import time

# Load preprocessor and model
preprocessor = joblib.load("artifacts/preprocessor.pkl")
model = joblib.load("artifacts/gb_model.pkl")

# User input
age = int(input("Enter Age (years): "))
gender = input("Enter Gender (M/F): ").strip().upper()

# Serial setup
ser = serial.Serial("COM3", 9600)  # Adjust port as needed
time.sleep(2)

print("\n🟡 Waiting for session START...\n")

collecting = False
ir_values = []
red_values = []

while True:
    line = ser.readline().decode("utf-8").strip()

    if line == "START":
        print("🟢 Session started. Collecting data...\n")
        collecting = True
        ir_values = []
        red_values = []

    elif line == "END":
        print("✅ Session complete. Averaging and predicting...\n")
        collecting = False

        if len(ir_values) > 0:
            ir_avg = sum(ir_values) / len(ir_values)
            red_avg = sum(red_values) / len(red_values)

            # 🔸 Print final average values
            print(f"📊 Final IR Average: {round(ir_avg, 2)}")
            print(f"📊 Final RED Average: {round(red_avg, 2)}\n")

            # Create input DataFrame
            X = pd.DataFrame([{
                "Red": red_avg,
                "IR": ir_avg,
                "Age (year)": age,
                "Gender": gender
            }])

            # Preprocess & predict
            X_processed = preprocessor.transform(X)
            hb_pred = round(model.predict(X_processed)[0], 2)

            print(f"🧪 Predicted Hb: {hb_pred} g/dL\n")

            # Send result to Arduino
            ser.write(f"{hb_pred}\n".encode())
        else:
            print("⚠️ No valid data collected.")

        break

    elif collecting and "IR:" in line and "RED:" in line:
        try:
            parts = line.replace("IR:", "").replace("RED:", "").split()
            ir = float(parts[0])
            red = float(parts[1])
            ir_values.append(ir)
            red_values.append(red)
        except:
            continue
