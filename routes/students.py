from fastapi import APIRouter, HTTPException, Depends
from models.schemas import StudentCreate, StudentUpdate
from utils.auth_utils import get_current_user
from database import get_db
from datetime import datetime

router = APIRouter()


def fmt(s: dict) -> dict:
    return {
        "student_id": s["student_id"],
        "name": s["name"],
        "class_name": s.get("class_name", ""),
        "email": s.get("email"),
        "created_at": s.get("created_at", datetime.utcnow()).isoformat(),
    }


@router.post("/", status_code=201)
async def create(body: StudentCreate, _=Depends(get_current_user)):
    db = get_db()
    if db is None:
        raise HTTPException(status_code=503, detail="Database unavailable")
    if await db.students.find_one({"student_id": body.student_id}):
        raise HTTPException(status_code=400, detail="Student ID already registered")
    await db.students.insert_one({
        "student_id": body.student_id,
        "name": body.name,
        "class_name": body.class_name,
        "email": body.email,
        "face_descriptor": body.face_descriptor,
        "created_at": datetime.utcnow(),
    })
    return {"message": "Student registered", "student_id": body.student_id}


@router.get("/")
async def list_all(_=Depends(get_current_user)):
    db = get_db()
    if db is None:
        raise HTTPException(status_code=503, detail="Database unavailable")
    rows = await db.students.find({}, {"face_descriptor": 0}).to_list(2000)
    return [fmt(s) for s in rows]


@router.get("/{student_id}")
async def get_one(student_id: str, _=Depends(get_current_user)):
    db = get_db()
    if db is None:
        raise HTTPException(status_code=503, detail="Database unavailable")
    s = await db.students.find_one({"student_id": student_id}, {"face_descriptor": 0})
    if not s:
        raise HTTPException(status_code=404, detail="Student not found")
    return fmt(s)


@router.put("/{student_id}")
async def update(student_id: str, body: StudentUpdate, _=Depends(get_current_user)):
    db = get_db()
    if db is None:
        raise HTTPException(status_code=503, detail="Database unavailable")
    updates = {k: v for k, v in body.model_dump(by_alias=True).items() if v is not None}
    if "class" in updates:
        updates["class_name"] = updates.pop("class")
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    result = await db.students.update_one({"student_id": student_id}, {"$set": updates})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"message": "Student updated"}


@router.delete("/{student_id}")
async def delete(student_id: str, _=Depends(get_current_user)):
    db = get_db()
    if db is None:
        raise HTTPException(status_code=503, detail="Database unavailable")
    result = await db.students.delete_one({"student_id": student_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"message": "Student deleted"}
