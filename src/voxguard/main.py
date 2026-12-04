from fastapi import FastAPI

app = FastAPI(
    title="VoxGuard AI",
    description="Autonomous Voice Agent Safety and Invariant Verification Platform",
    version="0.1.0",
    telemetry={
        "tracing": False,
        "metrics": False,
        "logs": False,
    },
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to VoxGuard AI",
        "status": "running",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "voxguard-ai",
        "version": "0.1.0",
    }
