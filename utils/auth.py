from fastapi import Request
from models.user_model import get_user_by_id 

async def get_current_user(request: Request):
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return await get_user_by_id(user_id) 
