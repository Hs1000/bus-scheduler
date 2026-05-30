from pydantic import BaseModel

class Bus(BaseModel):
    bus_id: str
    operator: str
    direction: str
    departure_time: int
