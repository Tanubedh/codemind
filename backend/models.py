from sqlalchemy import Column, Integer, String, Float
from .database import Base

class CodeSubmission(Base):
    __tablename__ = "code_submissions"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String)
    error_count = Column(Integer)
    time_taken = Column(Float)
    frustration_score = Column(Float)