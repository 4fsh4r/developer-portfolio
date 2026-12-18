"""REST API for RackMate simulation."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from engine import ArmSimulator, Inventory

app = FastAPI(title="RackMate Robotics API",
              description="Simulation-first IT hardware sorting and asset inventory API.",
              version="1.0.0")
inventory = Inventory()
arm = ArmSimulator(inventory)


class AssetRequest(BaseModel):
    label: str = Field(min_length=1, max_length=120)
    category: str
    serial_number: str = Field(default="", max_length=120)
    condition: str = Field(default="uninspected", max_length=40)


class PickPlaceRequest(BaseModel):
    asset_id: int = Field(gt=0)


@app.get("/health")
def health():
    return {"status": "ok", "service": "RackMate", "mode": "simulation"}


@app.get("/robot/status")
def robot_status():
    return arm.status()


@app.post("/robot/stop")
def emergency_stop():
    return arm.emergency_stop()


@app.post("/robot/reset")
def reset_stop():
    return arm.reset_stop()


@app.get("/assets")
def get_assets():
    return inventory.list_assets()


@app.post("/assets")
def create_asset(payload: AssetRequest):
    try:
        return inventory.add_asset(payload.label, payload.category,
                                   payload.serial_number, payload.condition)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/tasks/pick-place")
def pick_place(payload: PickPlaceRequest):
    try:
        return arm.execute(payload.asset_id)
    except ValueError as exc:
        code = 404 if "not found" in str(exc).lower() else 422
        raise HTTPException(status_code=code, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.get("/tasks")
def get_tasks():
    return inventory.list_tasks()
