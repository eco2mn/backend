from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import auth, power, sensors, admin
from config.settings import settings

app = FastAPI(
    title="Edge Data Monitoring API",
    description="Нарны цахилгаан болон сенсорын мониторинг систем",
    version="1.0.0"
)

# CORS тохиргоо
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "https://monitoring.edge.mn"],  # Next.js frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes бүртгэх
app.include_router(auth.router)
app.include_router(power.router)
app.include_router(sensors.router)
app.include_router(admin.router)

@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "Edge Data Monitoring API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
