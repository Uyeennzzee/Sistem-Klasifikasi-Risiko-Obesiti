# intervention_system.py - SIMPAN DALAM FOLDER UTAMA
def generate_smart_interventions(risk_level, user_factors):
    """Hasilkan intervensi pintar berdasarkan kombinasi risiko dan faktor"""

    risk_level_original = risk_level
    if 'rendah' in risk_level.lower():
        risk_level = 'Risiko_Rendah'
    elif 'sederhana' in risk_level.lower():
        risk_level = 'Risiko_Sederhana'
    elif 'tinggi' in risk_level.lower():
        risk_level = 'Risiko_Tinggi'
    else:
        risk_level = risk_level_original.strip().title().replace('','_')

    # risk_level = risk_level.replace('', '_')
    # DEFINE TONE/URGENCY SETIAP TAHAP RISIKO
    urgency_levels = {
        'Risiko_Rendah': {
            'tone': 'positive',
            'keyword': 'TERUSKAN',
            'icon': '✅',
            'urgency': 'pengekalan'
        },
        'Risiko_Sederhana': {
            'tone': 'warning',
            'keyword': 'PANTAU',
            'icon': '🎯',
            'urgency': 'pencegahan'
        },
        'Risiko_Tinggi': {
            'tone': 'critical',
            'keyword': 'SEGERA',
            'icon': '🚨',
            'urgency': 'intervensi'
        }
    }

    # INTERVENSI UNTUK SETIAP FAKTOR DALAM BAHASA MELAYU
    factor_interventions = {
        'aktiviti_rendah': {
            'Risiko_Rendah': "✅ **TERUSKAN usaha**: Kekalkan sesi senaman sedia ada, tambah rutin jika perlu + senaman harian seperti naik tangga, berkebun dan berjalan ke kedai boleh dilakukan",
            'Risiko_Sederhana': "🎯 **PANTAU aktiviti**: Lakukan senaman secara tetap dan berkala sekurang-kurangnya 3-5 hari seminggu + Lakukan senaman aerobik/bersukan",
            'Risiko_Tinggi': "🚨 **SEGERA tingkatkan**: Kurangkan penggunaan gadjet dan gantikan dengan aktiviti riadah + Bersenam sekurang-kurangnya 2-3 kali seminggu, tambah kekerapan senaman jika perlu + Dapat meningkatkan kekuatan otot, fleksibiliti dan ketahanan otot + Contoh senaman : regangan/bangkit tubi (10)"
        },

        'pemakanan_tidak_seimbang': {
            'Risiko_Rendah': "✅ **TERUSKAN amalan**: Teruskan mengambil makanan berkhasiat dan seimbang + ",
            'Risiko_Sederhana': "🎯 **PANTAU pemakanan**: Pantau pengambilan gula dan lemak + Pastikan meminum air kosong sekurang-kurangnya 8 gelas sehari",
            'Risiko_Tinggi': "🚨 **SEGERA ubah**: Amalkan pengambilan makanan berkhasiat dan seimbang + Kurangkan pengambilan gula tambahan dan lemak berlebihan + Banyakkan minum air kosong sekurang-kurangnya 8 gelas sehari + Makan apabila lapar, berhenti sebelum kenyang"
        },

        'tidur_tidak_cukup': {
            'Risiko_Rendah': "✅ **TERUSKAN tidur berkualiti**: Kekalkan tidur yang mencukupi + Kekalkan menyelaras waktu tidur anda + Kekalkan tidur dalam persekitaran yang sesuai ",
            'Risiko_Sederhana': "🎯 **PANTAU pola tidur**: Elakkan mengambil makanan yang berat beberapa jam sebelum tidur + Elakkan mengambil nikotin, kaffein dan alkohol + Sediakan persekitaran yang sesuai sebelum tidur + Sediakan badan anda untuk tidur",
            'Risiko_Tinggi': "🚨 **SEGERA perbaiki**: Lakukan aktiviti ringan sebelum tidur + Tidak mengambil makanan yang berat beberapa jam sebelum tidur + Tidak mengambil nikotin, kaffein dan alkohol + Sediakan persekitaran yang sesuai sebelum tidur"
        },

        'sejarah_keluarga': {
            'Risiko_Rendah': "✅ **TERUSKAN pencegahan**: Saringan kendiri berkala + kekalkan gaya hidup sihat",
            'Risiko_Sederhana': "🎯 **PANTAU risiko genetik**: Mengambil tahu sejarah keluarga terhadap obesiti + Memantau gaya hidup",
            'Risiko_Tinggi': "🚨 **SEGERA ambil tindakan**: Penilaian risiko genetik secara menyeluruh + konsultasi pakar di klinik kesihatan bagi menangani risiko obesiti"
        },



        'perubahan_berat': {
            'Risiko_Rendah': "✅ **TERUSKAN stabil**: Pantau berat badan bulanan + kekalkan gaya hidup aktif",
            'Risiko_Sederhana': "🎯 **PANTAU trend berat**: Pantaulah berat badan anda sekali seminggu + Mengamalkan gaya hidup sihat",
            'Risiko_Tinggi': "🚨 **SEGERA stabilkan**: Pengurusan berat badan harus dilakukan"
        },

        'umur_risiko': {
            'Risiko_Rendah': "✅ **TERUSKAN kesedaran**: Mengambil tahu tentang obesiti dan cara mencegah",
            'Risiko_Sederhana': "🎯 **PANTAU perubahan**: Membuat pemerhatian terhadap perubahan metabolik berkaitan usia",
            'Risiko_Tinggi': "🚨 **SEGERA adaptasi**: Menyesuaikan gaya hidup sihat untuk selari dengan perubahan metabolik usia"
        }
    }

    # GENERATE INTERVENSI BERDASARKAN FAKTOR YANG ADA
    interventions = []
    urgency_info = urgency_levels.get(risk_level, urgency_levels[risk_level])



    for factor, is_present in user_factors.items():
        if is_present and factor in factor_interventions:
            intervention_level = risk_level
            if risk_level == 'Risiko_Rendah':
                intervention_level = 'Risiko_Rendah'
            elif risk_level == 'Risiko_Sederhana':
                intervention_level = 'Risiko_Sederhana'
            elif risk_level == 'Risiko_Tinggi':
                intervention_level = 'Risiko_Tinggi'

            intervention_text = factor_interventions[factor].get(intervention_level,
                                                                 factor_interventions[factor][risk_level])
            interventions.append(intervention_text)

    # JIKA TIADA FAKTOR RISIKO (semua sihat)
    if not interventions:
        if risk_level == 'Risiko_Rendah':
            interventions.append("🌟 **TAHAP KESIHATAN CEMERLANG**: Teruskan amalan gaya hidup sihat semasa!")
        elif risk_level == 'Risiko_Sederhana':
            interventions.append(
                "📊 **PEMANTAUAN STANDARD**: Pantau kesihatan secara berkala walaupun tiada faktor risiko spesifik")
        else:
            interventions.append(
                "⚠️ **PENILAIAN SEMULA**: Walaupun tiada faktor risiko spesifik, tahap risiko tinggi memerlukan penilaian menyeluruh")

    return interventions, urgency_info


def analyze_user_factors(user_data):
    """Analisis faktor risiko berdasarkan input pengguna"""
    factors = {
        'aktiviti_rendah': False,
        'pemakanan_tidak_seimbang': False,
        'tidur_tidak_cukup': False,
        'sejarah_keluarga': False,
        'perubahan_berat': False,
        'umur_risiko': False
    }

    # Analisis berdasarkan data user
    # 1. Aktiviti rendah
    if 'Berapa_kerap_anda_melakukan_aktiviti_fizikal_atau_senaman_dalam_seminggu' in user_data:
        activity_freq = user_data['Berapa_kerap_anda_melakukan_aktiviti_fizikal_atau_senaman_dalam_seminggu']
        if activity_freq in [3, 4]:  # Tidak pernah atau 1-2 kali seminggu
            factors['aktiviti_rendah'] = True

    # 2. Pemakanan tidak seimbang
    if 'Adakah_anda_kerap_mengambil_makanan_segera_atau_makanan_diproses' in user_data:
        fast_food = user_data['Adakah_anda_kerap_mengambil_makanan_segera_atau_makanan_diproses']
        if fast_food in [1, 2, 3]:  # Kerap, beberapa kali seminggu, kadang-kadang
            factors['pemakanan_tidak_seimbang'] = True

    # 3. Tidur tidak cukup
    if 'Berapa_jam_tidur_anda_setiap_malam' in user_data:
        sleep_hours = user_data['Berapa_jam_tidur_anda_setiap_malam']
        if sleep_hours in [1, 2]:  # Kurang dari 4 jam atau 4-6 jam
            factors['tidur_tidak_cukup'] = True

    # 4. Sejarah keluarga
    if 'Adakah_anda_mempunyai_sejarah_keluarga_yang_menghidap_diabetes' in user_data:
        if user_data['Adakah_anda_mempunyai_sejarah_keluarga_yang_menghidap_diabetes'] == 1:
            factors['sejarah_keluarga'] = True



    # 6. Perubahan berat
    if 'Adakah_berat_badan_anda_berubah_secara_ketara_dalam_setahun_yang_lalu' in user_data:
        weight_change = user_data['Adakah_berat_badan_anda_berubah_secara_ketara_dalam_setahun_yang_lalu']
        if weight_change in [2, 3, 4]:  # Berat bertambah, menurun, atau perubahan ketara
            factors['perubahan_berat'] = True

    # 7. Umur risiko
    if 'Umur' in user_data:
        age = user_data['Umur']
        if age in [4, 5]:  # 27-29 tahun atau 30 tahun ke atas
            factors['umur_risiko'] = True

    return factors