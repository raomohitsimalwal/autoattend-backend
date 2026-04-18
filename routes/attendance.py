from fastapi import APIRouter, HTTPException, Depends, Query
from models.schemas import RecognizeRequest
from utils.auth_utils import get_current_user
from utils.face_utils import find_match
from database import get_db
from datetime import datetime, date as dt_date
from typing import Optional
from bson import ObjectId

router = APIRouter()


@router.post("/recognize")
async def recognize(body: RecognizeRequest, _=Depends(get_current_user)):
    db = get_db()
    if db is None:
        raise HTTPException(status_code=503, detail="Database unavailable")
    query: dict = {}
    if body.class_name:
        query["class_name"] = body.class_name
    students = await db.students.find(query).to_list(5000)
    if not students:
        return {"matched": False, "message": "No students registered yet"}
    matched, dist = find_match(body.face_descriptor, students)
    if not matched:
        return {"matched": False, "message": "Face not recognized", "distance": round(dist, 4)}
    today = dt_date.today().isoformat()
    existing = await db.attendance.find_one({"student_id": matched["student_id"], "date": today})
    if existing:
        return {
            "matched": True,
            "already_marked": True,
            "student_id": matched["student_id"],
            "name": matched["name"],
            "class_name": matched.get("class_name", ""),
            "distance": round(dist, 4),
        }
    now = datetime.utcnow()
    await db.attendance.insert_one({
        "student_id": matched["student_id"],
        "name": matched["name"],
        "class_name": matched.get("class_name", ""),
        "date": today,
        "time": now.strftime("%H:%M:%S"),
        "status": "present",
        "marked_at": now,
    })
    return {
        "matched": True,
        "already_marked": False,
        "student_id": matched["student_id"],
        "name": matched["name"],
        "class_name": matched.get("class_name", ""),
        "time": now.strftime("%H:%M:%S"),
        "distance": round(dist, 4),
    }


@router.get("/stats/summary")
async def summary(_=Depends(get_current_user)):
    db = get_db()
    if db is None:
        raise HTTPException(status_code=503, detail="Database unavailable")
    today = dt_date.today().isoformat()
    total_students = await db.students.count_documents({})
    today_present = await db.attendance.count_documents({"date": today})
    total_att = await db.attendance.count_documents({})
    pipeline = [
        {"$group": {"_id": "$date", "count": {"$sum": 1}}},
        {"$sort": {"_id": -1}},
        {"$limit": 7},
    ]
    trend = await db.attendance.aggregate(pipeline).to_list(7)
    return {
        "total_students": total_students,
        "today_present": today_present,
        "today_absent": max(total_students - today_present, 0),
        "total_attendance": total_att,
        "today": today,
        "daily_trend": [{"date": r["_id"], "count": r["count"]} for r in trend],
    }


@router.get("/")
async def get_records(
    date: Optional[str] = Query(None),
    class_name: Optional[str] = Query(None),
    student_id: Optional[str] = Query(None),
    _=Depends(get_current_user),
):
    db = get_db()
    if db is None:
        raise HTTPException(status_code=503, detail="Database unavailable")
    q: dict = {}
    if date:
        q["date"] = date
    if class_name:
        q["class_name"] = class_name
    if student_id:
        q["student_id"] = student_id
    rows = await db.attendance.find(q, {"_id": 0}).sort("marked_at", -1).to_list(5000)
    return rows


@router.delete("/{record_id}")
async def delete_record(record_id: str, _=Depends(get_current_user)):
    db = get_db()
    if db is None:
        raise HTTPException(status_code=503, detail="Database unavailable")
    result = await db.attendance.delete_one({"_id": ObjectId(record_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Record not found")
    return {"message": "Record deleted"}
