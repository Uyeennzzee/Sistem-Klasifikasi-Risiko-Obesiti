import mysql.connector
from mysql.connector import Error
import time
import random
from config import DB_CONFIG, TABLE_USERS, TABLE_EVENT, TABLE_RESULT, COL_USERNAME, COL_PREDICTION_ID, COL_KEPUTUSAN


class Database:
    def __init__(self):
        self.connection = None
        self.connect()

    def connect(self):
        try:
            self.connection = mysql.connector.connect(**DB_CONFIG)
            print("✅ Database connection established")
            return True
        except Error as e:
            print(f"❌ Error connecting to database: {e}")
            return False

    def save_prediction(self, username, ml_result, features, confidence=None):
        """Save prediction to tableevent and tableresult"""
        if not self.connection:
            if not self.connect():
                return None, "Database connection failed"

        try:
            cursor = self.connection.cursor()

            # Generate unique prediction_id
            timestamp = int(time.time())
            random_suffix = random.randint(1000, 9999)
            prediction_id = f"{username}_{timestamp}_{random_suffix}"

            # 1. Save to tableresult (with confidence if provided)
            if confidence is not None:
                cursor.execute(f"""
                    INSERT INTO {TABLE_RESULT} ({COL_PREDICTION_ID}, {COL_KEPUTUSAN}, confidence)
                    VALUES (%s, %s, %s)
                """, (prediction_id, ml_result, float(confidence)))
            else:
                cursor.execute(f"""
                    INSERT INTO {TABLE_RESULT} ({COL_PREDICTION_ID}, {COL_KEPUTUSAN})
                    VALUES (%s, %s)
                """, (prediction_id, ml_result))

            # 2. Save to tableevent (27 features)
            cursor.execute(f"""
                INSERT INTO {TABLE_EVENT} (
                    {COL_PREDICTION_ID}, {COL_USERNAME}, {COL_KEPUTUSAN},
                    umur, tinggi_cm, berat_kg, bmi,
                    bersenam_jenis, bersenam_kekerapan, bersenam_intensiti, bersenam_kampus,
                    buah_sayur_hidangan, karbo_kekerapan, protein_sumber,
                    makanan_segera, makanan_gula, kalori_lebih,
                    jam_tidur, rehat_cukup, masalah_tidur,
                    diabetes_keluarga, obesiti_keluarga,
                    merokok, masalah_tiga_serangkai, berat_berubah,
                    program_turun_berat, tahu_nutrisi, sokongan_sosial,
                    kemudahan_kampus, makanan_kafeteria
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s
                )
            """, (
                prediction_id, username, ml_result,
                features['umur'], features['tinggi_cm'], features['berat_kg'], features['bmi'],
                features['bersenam_jenis'], features['bersenam_kekerapan'], features['bersenam_intensiti'],
                features['bersenam_kampus'],
                features['buah_sayur_hidangan'], features['karbo_kekerapan'], features['protein_sumber'],
                features['makanan_segera'], features['makanan_gula'], features['kalori_lebih'],
                features['jam_tidur'], features['rehat_cukup'], features['masalah_tidur'],
                features['diabetes_keluarga'], features['obesiti_keluarga'],
                features['merokok'], features['masalah_tiga_serangkai'], features['berat_berubah'],
                features['program_turun_berat'], features['tahu_nutrisi'], features['sokongan_sosial'],
                features['kemudahan_kampus'], features['makanan_kafeteria']
            ))

            self.connection.commit()
            cursor.close()
            return prediction_id, "Prediction saved successfully"

        except Error as e:
            if self.connection:
                self.connection.rollback()
            return None, f"Failed to save prediction: {str(e)}"

    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()


db = Database()