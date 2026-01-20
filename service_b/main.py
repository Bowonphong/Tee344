# ========================================
# SERVICE B - FastAPI + gRPC Client
# ========================================
# Service นี้ทำหน้าที่เป็น API Gateway
# รับ HTTP requests จาก user และไปขอข้อมูลจาก Service A ผ่าน gRPC

from fastapi import FastAPI, HTTPException
from grpc_client import get_user_info  # นำเข้าฟังก์ชันที่เชื่อมต่อกับ gRPC server

# สร้าง FastAPI application
app = FastAPI()

# ==================== API Endpoints ====================

@app.get("/user/{user_id}")
def read_user(user_id: int):
    """
    Endpoint: GET /user/{user_id}
    
    การทำงาน:
    1. รับ user_id จาก URL path parameter (เป็น integer)
    2. เรียกฟังก์ชัน get_user_info() เพื่อติดต่อ Service A ผ่าน gRPC
    3. ถ้าได้ข้อมูล user กลับมา ให้ return เป็น JSON
    4. ถ้าเกิด error ให้ throw HTTPException (404)
    
    ตัวอย่าง request: GET http://localhost:8001/user/1
    ตัวอย่าง response: {"user_id": "1", "name": "Alice", "email": "alice@example.com"}
    """
    # เรียก gRPC client เพื่อดึงข้อมูล user จาก Service A
    user_info = get_user_info(user_id)

    # ตรวจสอบว่ามี error หรือไม่
    if "error" in user_info:
        # ถ้ามี error ให้ throw HTTP 404 error
        raise HTTPException(status_code=404, detail=user_info["error"])
    
    # ถ้าไม่มี error ให้ return ข้อมูล user เป็น JSON
    return user_info

# ==================== Main Execution ====================

if __name__ == "__main__":
    import uvicorn
    
    print("✅ Service B เริ่มทำงาน:")
    print("   - FastAPI: http://0.0.0.0:8001")
    print("   - เชื่อมต่อกับ Service A ที่ localhost:50051")
    
    # รัน FastAPI server บน port 8001
    uvicorn.run(app, host="0.0.0.0", port=8001)
