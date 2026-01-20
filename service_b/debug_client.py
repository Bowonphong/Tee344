
import sys
import traceback
try:
    from grpc_client import get_user_info
    print("Attempting to get user 1...")
    result = get_user_info(1)
    print("Result:", result)
except Exception:
    traceback.print_exc()
