# ========================================
# SERVICE A - gRPC Server Implementation
# ========================================
# ไฟล์นี้คือ gRPC Server ที่ให้บริการข้อมูล User
# รับ request จาก Service B ผ่าน gRPC protocol

import grpc
from concurrent import futures
import time

# นำเข้า classes ที่ถูก generate จากไฟล์ .proto
import user_pb2_grpc  # Service definition
import user_pb2       # Message types (UserRequest, UserResponse)

# ==================== Mock Database ====================
# ฐานข้อมูลจำลองเก็บข้อมูล User
# ใช้ dictionary โดยมี user_id เป็น key (integer)
USER_DB = {
    1: {"user_name": "Alice", "email": "alice@example.com", "is_active": True},
    2: {"user_name": "Bob", "email": "bob@example.com", "is_active": False},
    3: {"user_name": "Charlie", "email": "charlie@example.com", "is_active": True},
}

# ==================== gRPC Service Implementation ====================

class UserServiceServicer(user_pb2_grpc.UserServiceServicer):
    """
    Class นี้ implement gRPC service methods
    สืบทอดมาจาก UserServiceServicer ที่ถูก generate จาก .proto
    """

    def GetUser(self, request, context):
        """
        RPC Method: GetUser
        
        รับ: UserRequest (มี user_id เป็น string)
        ส่งคืน: UserResponse (มี user_id, name, email)
        
        หน้าที่: ค้นหาข้อมูล user จาก database และส่งกลับไป
        """
        # แปลง user_id จาก string (ที่ได้จาก protobuf) เป็น int เพื่อค้นหาใน database
        user_id = int(request.user_id)
        
        # ค้นหา user ใน database
        user = USER_DB.get(user_id)

        if user:
            # ถ้าเจอ user ให้ส่งข้อมูลกลับไป
            return user_pb2.UserResponse(
                user_id=str(user_id),        # แปลงกลับเป็น string ตาม protobuf definition
                name=user["user_name"],       # ชื่อ user
                email=user["email"]           # email user
            )
        else:
            # ถ้าไม่เจอ user ให้ตั้ง error code และ error message
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details(f"User with ID {user_id} not found.")
            return user_pb2.UserResponse()   # ส่ง empty response กลับไป

# ==================== Server Startup ====================

def serve():
    """
    ฟังก์ชันสำหรับเริ่มต้น gRPC server
    """
    # สร้าง gRPC server พร้อม thread pool (รองรับ 10 requests พร้อมกัน)
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    # ลงทะเบียน UserServiceServicer กับ server
    user_pb2_grpc.add_UserServiceServicer_to_server(UserServiceServicer(), server)

    # เปิด port 50051 สำหรับรับ gRPC requests
    server.add_insecure_port('[::]:50051')
    
    print("🚀 gRPC Server เริ่มทำงานที่ port 50051...")
    
    # เริ่ม server และรอรับ requests
    server.start()
    server.wait_for_termination()  # Block จนกว่า server จะถูก terminate