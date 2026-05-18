from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field
import joblib
import pandas as pd

app = FastAPI(
    title="AGRIVA EWS - Tugas Vercel", 
    description="API Sistem Peringatan Dini Gagal Panen (Bagian E. TUGAS)"
)

# Memuat 3 Pipeline Cluster Cerdas Agriva
try:
    pipe_0 = joblib.load("pipeline_ews_biner_cluster_0.pkl")
    pipe_1 = joblib.load("pipeline_ews_biner_cluster_1.pkl")
    pipe_2 = joblib.load("pipeline_ews_biner_cluster_2.pkl")
except Exception as e:
    pipe_0 = pipe_1 = pipe_2 = None

# Skema Input disesuaikan dengan 9 Fitur saat Training ML
class AgrivaInput(BaseModel):
    region_name: str = Field(..., description="Nama Wilayah/Provinsi")
    Rainfall: float = Field(..., description="Curah Hujan")
    SPI_3_months: float = Field(..., description="Standardized Precipitation Index (3 Bulanan)")
    Temperature: float = Field(..., description="Suhu Rata-rata")
    WSI: float = Field(..., description="Water Satisfaction Index (Ketersediaan Air)")
    Solar_Radiation: float = Field(..., description="Radiasi Matahari")
    Soil_Moisture: float = Field(..., description="Kelembaban Tanah")
    FPAR: float = Field(..., description="Fraction of Photosynthetically Active Radiation")
    FPAR_zscore: float = Field(..., description="Z-Score FPAR")
    month_extracted: int = Field(..., description="Ekstraksi Bulan (1-12)", ge=1, le=12)
    cluster: int = Field(..., description="ID Cluster Wilayah (0, 1, atau 2)", ge=0, le=2)

@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")

@app.post("/predict/", tags=["EWS Prediction"])
def predict_agriva(data: AgrivaInput):
    if pipe_0 is None:
        raise HTTPException(status_code=500, detail="File pipeline .pkl tidak ditemukan di server Vercel!")

    # 1. Pilih model pipeline berdasarkan cluster input
    if data.cluster == 0:
        model = pipe_0
    elif data.cluster == 1:
        model = pipe_1
    else:
        model = pipe_2

    # 2. Bungkus ke DataFrame dengan nama kolom yang SAMA PERSIS saat training
    input_df = pd.DataFrame([{
        'Rainfall': data.Rainfall,
        'SPI - 3 months': data.SPI_3_months,
        'Temperature': data.Temperature,
        'Water Satisfaction Index (WSI)': data.WSI,
        'Solar Radiation': data.Solar_Radiation,
        'Soil Moisture (gapfilled historical time series)': data.Soil_Moisture,
        'FPAR': data.FPAR,
        'FPAR - zscore': data.FPAR_zscore,
        'month_extracted': data.month_extracted
    }])

    # 3. Eksekusi Prediksi ML
    hasil_prediksi = int(model.predict(input_df)[0])
    status_teks = "WARNING (Potensi Gagal Panen)" if hasil_prediksi == 1 else "AMAN (Normal)"

    return {
        "wilayah": data.region_name,
        "cluster_terpilih": data.cluster,
        "hasil_analisis": {
            "kode_raw": hasil_prediksi,
            "kesimpulan": status_teks
        },
        "status_apps": "Sukses ter-deploy di Vercel Cloud Platform"
    }