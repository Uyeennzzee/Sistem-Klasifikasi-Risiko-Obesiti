import pickle
import numpy as np
import os
from config import MODEL_PATH


class Predictor:
    def __init__(self):
        self.model = None
        self.load_model()

    def load_model(self):
        """Load risk_prediction_model.pkl"""
        try:
            if os.path.exists(MODEL_PATH):
                with open(MODEL_PATH, 'rb') as f:
                    self.model = pickle.load(f)
                print(f"✅ Model loaded: {type(self.model).__name__}")

                # Check model info
                if hasattr(self.model, 'n_features_in_'):
                    print(f"   Model expects {self.model.n_features_in_} features")
            else:
                print(f"❌ Model file not found: {MODEL_PATH}")
                self.model = None
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            self.model = None

    def predict(self, features_dict):
        """
        Predict with model using 24 features
        Model expects: bmi + 23 other features (27 total - umur, tinggi_cm, berat_kg)
        """
        if self.model is None:
            return self.mock_predict(features_dict)

        try:
            # Prepare 24 features for model (remove umur, tinggi_cm, berat_kg)
            features_for_model = [
                features_dict['bmi'],  # BMI
                # Exercise (4)
                features_dict['bersenam_jenis'],
                features_dict['bersenam_kekerapan'],
                features_dict['bersenam_intensiti'],
                features_dict['bersenam_kampus'],
                # Nutrition (3)
                features_dict['buah_sayur_hidangan'],
                features_dict['karbo_kekerapan'],
                features_dict['protein_sumber'],
                # Unhealthy food (3)
                features_dict['makanan_segera'],
                features_dict['makanan_gula'],
                features_dict['kalori_lebih'],
                # Sleep (3)
                features_dict['jam_tidur'],
                features_dict['rehat_cukup'],
                features_dict['masalah_tidur'],
                # Family history (2)
                features_dict['diabetes_keluarga'],
                features_dict['obesiti_keluarga'],
                # Health behavior (3)
                features_dict['merokok'],
                features_dict['masalah_tiga_serangkai'],
                features_dict['berat_berubah'],
                # Knowledge & support (3)
                features_dict['program_turun_berat'],
                features_dict['tahu_nutrisi'],
                features_dict['sokongan_sosial'],
                # Campus environment (2)
                features_dict['kemudahan_kampus'],
                features_dict['makanan_kafeteria']
            ]

            # Convert to numpy array
            X = np.array(features_for_model).reshape(1, -1)

            # Make prediction
            prediction = self.model.predict(X)
            prediction_label = int(prediction[0])

            # Map to classification
            result = self.map_prediction(prediction_label)

            # Get confidence if available
            confidence = None
            if hasattr(self.model, 'predict_proba'):
                proba = self.model.predict_proba(X)
                confidence = float(np.max(proba[0])) * 100

            print(f"✅ Prediction: {result}")
            return result, confidence

        except Exception as e:
            print(f"❌ Model prediction error: {e}")
            return self.mock_predict(features_dict)

    def map_prediction(self, prediction_label):
        """Map numeric prediction to classification"""
        # Adjust based on your model's classes
        label_mapping = {
            0: "Normal",
            1: "Overweight",
            2: "Obese",
            3: "Underweight"
        }
        return label_mapping.get(prediction_label, f"Class_{prediction_label}")

    def mock_predict(self, features_dict):
        """Fallback prediction if model fails"""
        bmi = float(features_dict.get('bmi', 22.0))

        if bmi < 18.5:
            result = "Underweight"
        elif bmi < 23:
            result = "Normal"
        elif bmi < 27.5:
            result = "Overweight"
        else:
            result = "Obese"

        print(f"🔮 Mock prediction: {result} (BMI: {bmi})")
        return result, 85.0


predictor = Predictor()