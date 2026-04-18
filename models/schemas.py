from pydantic import BaseModel, Field
from typing import Optional, List


class LoginRequest(BaseModel):
    username: str
    password: str


class StudentCreate(BaseModel):
    student_id: str
    name: str
    class_name: str = Field(..., alias="class")
    email: Optional[str] = None
    face_descriptor: List[float]

    model_config = {"populate_by_name": True}


class StudentUpdate(BaseModel):
    name: Optional[str] = None
    class_name: Optional[str] = Field(None, alias="class")
    email: Optional[str] = None
    face_descriptor: Optional[List[float]] = None

    model_config = {"populate_by_name": True}


class RecognizeRequest(BaseModel):
    face_descriptor: List[float]
    class_name: Optional[str] = None
