# ========================================
# SERVICE B - gRPC Client Implementation
# ========================================
# ไฟล์นี้คือ gRPC Client ที่ติดต่อกับ Service A
# เพื่อขอข้อมูล User ผ่าน gRPC protocol

import grpc

# นำเข้า classes ที่ถูก generate จากไฟล์ .proto
import user_pb2        # Message types (UserRequest, UserResponse)
import user_pb2_grpc   # Service stub

# ==================== gRPC Client Function ====================

def get_user_info(user_id: int):
    """
    ฟังก์ชันสำหรับดึงข้อมูล User จาก Service A ผ่าน gRPC
    
    Parameters:
        user_id (int): รหัส user ที่ต้องการค้นหา
    
    Returns:
        dict: ข้อมูล user หรือ error message
            - สำเร็จ: {"user_id": "1", "name": "Alice", "email": "alice@example.com"}
            - ล้มเหลว: {"error": "User with ID 1 not found."}
    
    ขั้นตอนการทำงาน:
    1. สร้าง connection (channel) ไปยัง gRPC server ที่ localhost:50051
    2. รอให้ channel พร้อมใช้งาน (timeout 5 วินาที)
    3. สร้าง gRPC request และส่งไปที่ Service A
    4. รอรับ response กลับมา (timeout 5 วินาที)
    5. แปลง response เป็น Python dictionary และ return
    """
    
    # สร้าง insecure channel (ไม่มีการเข้ารหัส) ไปยัง gRPC server
    # ใช้ 'with' statement เพื่อให้ channel ปิดอัตโนมัติเมื่อเสร็จ
    with grpc.insecure_channel('localhost:50051') as channel:
        
        # รอให้ channel พร้อมใช้งานก่อนส่ง request
        # ป้องกัน connection error ถ้า server ยังไม่พร้อม
        grpc.channel_ready_future(channel).result(timeout=5)
        
        # สร้าง stub (client object) สำหรับเรียก RPC methods
        stub = user_pb2_grpc.UserServiceStub(channel)
        
        # สร้าง UserRequest message
        # แปลง user_id จาก int เป็น string ตามที่ protobuf กำหนด
        request = user_pb2.UserRequest(user_id=str(user_id))
        
        try:
            # เรียก GetUser RPC method พร้อมส่ง request ไป
            # wait_for_ready=True: รอถ้า server ยังไม่พร้อม
            # timeout=5: ยกเลิกถ้าไม่ได้รับ response ภายใน 5 วินาที
            response = stub.GetUser(request, wait_for_ready=True, timeout=5)
            
            # ถ้าได้ response กลับมา ให้แปลงเป็น Python dictionary
            return {
                "user_id": response.user_id,
                "name": response.name,
                "email": response.email
            }
            
        except grpc.RpcError as e:
            # ถ้าเกิด error (เช่น user ไม่เจอ, connection ล้มเหลว)
            # ให้ return error message
            return {"error": e.details()}