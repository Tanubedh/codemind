from pydantic import BaseModel

class CodeInput(BaseModel):
    code: str
    time_taken: float