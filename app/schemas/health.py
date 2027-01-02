from pydantic import BaseModel

# GET /health output contract
class HealthResponse(BaseModel):
    status: str
    app_name: str
    environment: str
    version: str

class DbHealthResponse(BaseModel):
    status: str
    database: str