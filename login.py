# from fastapi import Depends, HTTPException
# from fastapi.security import OAuth2PasswordBearer
# from jose import jwt, JWTError

# from db import SessionDep

# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

# async def get_current_user(
#     token: str = Depends(oauth2_scheme),
#     session: SessionDep = None
# ):
#     try:
#         payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
#         user_id = payload.get("sub")

#         if user_id is None:
#             raise HTTPException(status_code=401, detail="Invalid token")

#     except JWTError:
#         raise HTTPException(status_code=401, detail="Invalid token")

#     user = await session.get(User, int(user_id))

#     if user is None:
#         raise HTTPException(status_code=401, detail="User not found")

#     return user