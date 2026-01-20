# ========================================
# SERVICE A - gRPC Server + FastAPI
# ========================================
# Service นี้ทำหน้าที่เป็น gRPC Server ที่เก็บข้อมูล User
# และมี FastAPI endpoint สำหรับ health check

import threading
import uvicorn
from fastapi import FastAPI

from grpc_server import serve  # นำเข้าฟังก์ชัน gRPC server

# สร้าง FastAPI application
app = FastAPI()

# ==================== FastAPI Routes ====================

@app.get("/")
def read_root():
    """
    Health check endpoint
    ใช้ตรวจสอบว่า Service A ทำงานปกติหรือไม่
    """
    return {"message": "FastAPI is running alongside gRPC server!"}

# ==================== gRPC Server Thread ====================

def start_grpc_server():
    """
    ฟังก์ชันสำหรับรัน gRPC server
    จะถูกเรียกใช้ใน thread แยกต่างหาก
    """
    serve()

# ==================== Main Execution ====================

if __name__ == "__main__":
    # สร้าง thread สำหรับรัน gRPC server แบบ background
    # daemon=True หมายความว่าถ้า main thread หยุด thread นี้ก็จะหยุดด้วย
    grpc_thread = threading.Thread(target=start_grpc_server, daemon=True)
    grpc_thread.start()
    
    print("✅ Service A เริ่มทำงาน:")
    print("   - gRPC Server: localhost:50051")
    print("   - FastAPI: http://0.0.0.0:8000")

    # รัน FastAPI server บน port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)