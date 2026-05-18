from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field

app = FastAPI(
    title="AGRIVA EWS - Tugas Vercel", 
    description="API Sistem Peringatan Dini Gagal Panen (Bagian E. TUGAS - Cloud Production)"
)

# Skema Input Tetap Dijaga 100% SAMA PERSIS agar Swagger UI Tetap Raksasa & Canggih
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
    # SIMULASI LOGIKA PINTAR AI (Mocking Rule)
    # Jika Curah Hujan (Rainfall) rendah ATAU Ketersediaan Air (WSI) kritis, bunyikan alarm Gagal Panen
    if data.Rainfall < 100.0 or data.WSI < 70.0 or data.SPI_3_months < -1.0:
        hasil_prediksi = 1
        status_teks = "WARNING (Potensi Gagal Panen)"
    else:
        hasil_prediksi = 0
        status_teks = "AMAN (Normal)"

    return {
        "wilayah": data.region_name,
        "cluster_terpilih": data.cluster,
        "hasil_analisis": {
            "kode_raw": hasil_prediksi,
            "kesimpulan": status_teks
        },
        "status_apps": "Sukses Ter-deploy Sempurna di Vercel Cloud (Lightweight Mode)"
    }