from fastapi import FastAPI
from voxguard.api.routes.calls import router as calls_router
from voxguard.api.routes.findings import router as findings_router
from voxguard.api.routes.jobs import router as jobs_router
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

app.include_router(
    calls_router,
    prefix="/api/v1",
)
app.include_router(
    findings_router,
    prefix="/api/v1",
)
app.include_router(
    jobs_router,
    prefix="/api/v1",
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
