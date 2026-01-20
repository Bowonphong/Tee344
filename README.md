# gRPC Microservices Architecture

## ภาพรวมระบบ

โปรเจกต์นี้เป็นตัวอย่างการสร้าง **Microservices** โดยใช้ **gRPC** และ **FastAPI** 

### สถาปัตยกรรม (Architecture)

```
┌─────────────┐         HTTP          ┌─────────────┐         gRPC         ┌─────────────┐
│             │  GET /user/{id}       │             │   GetUser(id)        │             │
│   Client    │ ───────────────────►  │  Service B  │ ──────────────────►  │  Service A  │
│  (Browser)  │                       │  (FastAPI)  │                      │   (gRPC)    │
│             │ ◄─────────────────────│             │◄────────────────────  │  + Database │
└─────────────┘    JSON Response      └─────────────┘   Protobuf Response  └─────────────┘
                                           :8001                                :50051
```

### บทบาทของแต่ละ Service

| Service | Port | Protocol | หน้าที่ |
|---------|------|----------|---------|
| **Service A** | 50051 | gRPC | เก็บข้อมูล User และให้บริการผ่าน gRPC |
| **Service B** | 8001 | HTTP/REST | API Gateway ที่รับ HTTP requests และส่งต่อไปยัง Service A |

---

## โครงสร้างไฟล์

```
Tee344/
├── service_a/                  # gRPC Server
│   ├── main.py                 # Entry point + FastAPI health check
│   ├── grpc_server.py          # gRPC server implementation
│   ├── proto/
│   │   └── user.proto          # Protocol Buffer definition
│   ├── user_pb2.py             # Generated protobuf code
│   └── user_pb2_grpc.py        # Generated gRPC code
│
└── service_b/                  # API Gateway + gRPC Client
    ├── main.py                 # FastAPI endpoints
    ├── grpc_client.py          # gRPC client implementation
    ├── proto/
    │   └── user.proto          # Protocol Buffer definition (copy)
    ├── user_pb2.py             # Generated protobuf code
    └── user_pb2_grpc.py        # Generated gRPC code
```

---

## Request/Response Flow

### การไหลของข้อมูล (Data Flow)

```
1. Client ส่ง HTTP GET request → http://localhost:8001/user/1
                                  ↓
2. Service B (FastAPI) รับ request
   - Endpoint: read_user(user_id=1)
   - Type: HTTP REST API
                                  ↓
3. Service B เรียกฟังก์ชัน get_user_info(1)
   - แปลง user_id: 1 (int) → "1" (string)
   - สร้าง gRPC request: UserRequest(user_id="1")
                                  ↓
4. gRPC Client ส่ง request ไปที่ Service A
   - Protocol: gRPC (HTTP/2 + Protobuf)
   - Destination: localhost:50051
                                  ↓
5. Service A (gRPC Server) รับ request
   - Method: GetUser(UserRequest)
   - แปลง user_id: "1" (string) → 1 (int)
   - ค้นหาใน USER_DB[1]
                                  ↓
6. Service A ส่ง response กลับ
   - Type: UserResponse
   - Data: UserResponse(user_id="1", name="Alice", email="alice@example.com")
   - Protocol: Protobuf
                                  ↓
7. Service B แปลง Protobuf → JSON
   - {"user_id": "1", "name": "Alice", "email": "alice@example.com"}
                                  ↓
8. Service B ส่ง JSON กลับไปที่ Client
   - Type: HTTP Response (200 OK)
   - Content-Type: application/json
```

### รายละเอียด Messages

#### Request (Service B → Service A)
```protobuf
// UserRequest
{
  user_id: "1"  // string type
}
```

#### Response (Service A → Service B)
```protobuf
// UserResponse
{
  user_id: "1",
  name: "Alice",
  email: "alice@example.com"
}
```

#### Final Response (Service B → Client)
```json
{
  "user_id": "1",
  "name": "Alice",
  "email": "alice@example.com"
}
```

---

## ข้อมูลจำลอง (Mock Database)

ใน `service_a/grpc_server.py` มีข้อมูล User จำลอง:

```python
USER_DB = {
    1: {"user_name": "Alice", "email": "alice@example.com", "is_active": True},
    2: {"user_name": "Bob", "email": "bob@example.com", "is_active": False},
    3: {"user_name": "Charlie", "email": "charlie@example.com", "is_active": True},
}
```

---

## วิธีการรัน

### ขั้นตอนที่ 1: รัน Service A (gRPC Server)

เปิด Terminal หรือ Command Prompt ตัวแรก:

```bash
cd c:\Users\teena\OneDrive\เอกสาร\อ.สมนึก\Tee344\service_a
python main.py
```

**ผลลัพธ์ที่ได้:**
```
Service A เริ่มทำงาน:
   - gRPC Server: localhost:50051
   - FastAPI: http://0.0.0.0:8000
gRPC Server เริ่มทำงานที่ port 50051...
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### ขั้นตอนที่ 2: รัน Service B (API Gateway)

เปิด Terminal หรือ Command Prompt ตัวที่สอง:

```bash
cd c:\Users\teena\OneDrive\เอกสาร\อ.สมนึก\Tee344\service_b
python main.py
```

**ผลลัพธ์ที่ได้:**
```
Service B เริ่มทำงาน:
   - FastAPI: http://0.0.0.0:8001
   - เชื่อมต่อกับ Service A ที่ localhost:50051
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8001 (Press CTRL+C to quit)
```

### ขั้นตอนที่ 3: ทดสอบระบบ

เปิด Terminal หรือ Command Prompt ตัวที่สาม:

```bash
# ทดสอบ User ID 1
curl http://localhost:8001/user/1

# ทดสอบ User ID 2
curl http://localhost:8001/user/2

# ทดสอบ User ID 3
curl http://localhost:8001/user/3

# ทดสอบ User ที่ไม่มีในระบบ
curl http://localhost:8001/user/999
```

---

## ผลลัพธ์ที่คาดหวัง

### กรณีสำเร็จ (User ID 1)

**Request:**
```bash
curl http://localhost:8001/user/1
```

**Response:**
```json
{
  "user_id": "1",
  "name": "Alice",
  "email": "alice@example.com"
}
```

**HTTP Status:** `200 OK`

---

### กรณีสำเร็จ (User ID 2)

**Request:**
```bash
curl http://localhost:8001/user/2
```

**Response:**
```json
{
  "user_id": "2",
  "name": "Bob",
  "email": "bob@example.com"
}
```

**HTTP Status:** `200 OK`

---

### กรณีสำเร็จ (User ID 3)

**Request:**
```bash
curl http://localhost:8001/user/3
```

**Response:**
```json
{
  "user_id": "3",
  "name": "Charlie",
  "email": "charlie@example.com"
}
```

**HTTP Status:** `200 OK`

---

### กรณีไม่พบ User

**Request:**
```bash
curl http://localhost:8001/user/999
```

**Response:**
```json
{
  "detail": "User with ID 999 not found."
}
```

**HTTP Status:** `404 Not Found`

---

## เทคโนโลยีที่ใช้

| Technology | Version | หน้าที่ |
|------------|---------|---------|
| **Python** | 3.x | ภาษาโปรแกรม |
| **FastAPI** | Latest | Web framework สำหรับสร้าง REST API |
| **gRPC** | Latest | Remote Procedure Call framework |
| **Protocol Buffers** | proto3 | Data serialization format |
| **Uvicorn** | Latest | ASGI server สำหรับรัน FastAPI |

---

## คำอธิบายเพิ่มเติม

### ทำไมต้องแปลง Type?

1. **FastAPI ใช้ Python types:**
   - URL parameter `{user_id}` ถูกแปลงเป็น `int` อัตโนมัติ

2. **Protobuf ใช้ schema ที่กำหนดไว้:**
   - ใน `user.proto` กำหนด `user_id` เป็น `string`
   - ต้องแปลง `int` → `string` ก่อนส่ง gRPC request

3. **Database ใช้ int เป็น key:**
   - `USER_DB` ใช้ `int` เป็น dictionary key
   - ต้องแปลง `string` → `int` ก่อนค้นหา

### ทำไมต้องใช้ wait_for_ready?

- ป้องกัน connection error เมื่อ server ยังไม่พร้อม
- รอให้ gRPC channel พร้อมก่อนส่ง request
- ทำให้ระบบมีความเสถียรมากขึ้น

---

## สรุป

✅ **Service A** = gRPC Server ที่เก็บข้อมูล User  
✅ **Service B** = API Gateway ที่รับ HTTP และส่งต่อไปยัง Service A  
✅ **gRPC** = Protocol สำหรับสื่อสารระหว่าง Service A และ Service B  
✅ **Protobuf** = Format สำหรับ serialize ข้อมูล (เร็วกว่า JSON)  
✅ **FastAPI** = Web framework สำหรับสร้าง REST API  

---

## Health Check Endpoints

| Service | URL | Response |
|---------|-----|----------|
| Service A | http://localhost:8000/ | `{"message": "FastAPI is running alongside gRPC server!"}` |
| Service B | http://localhost:8001/user/{id} | User data or error |

---

**Happy Coding!**
