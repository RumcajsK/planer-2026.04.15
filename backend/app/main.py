from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .schemas import ScheduleRequest, ScheduleResponse
from .scheduler import calculate_schedule

app = FastAPI(title="Intelligent Day Planner API")

# Enable CORS for the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Intelligent Day Planner API"}

@app.post("/schedule", response_model=ScheduleResponse)
def schedule_day(request: ScheduleRequest):
    return calculate_schedule(request)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
