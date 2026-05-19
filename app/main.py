from fastapi import FastAPI, HTTPException, Depends, requests
from nba_api.stats.endpoints import playercareerstats
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base #base class that we can build our model around
from sqlalchemy.orm import sessionmaker, Session

from pydantic import BaseModel
from typing import Optional, List


app = FastAPI(title="integration with SQL")


#Database setus
engine = create_engine("sqlite:///users.db", connect_args={"check_same_thread":False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Database model
class User(Base):
    __tablename__="users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    role = Column(String(100), nullable=False)

Base.metadata.create_all(engine)

# Pydantic Models - api models of what we send and recieve (like a data class)
class UserCreate(BaseModel):
    name:str
    email:str
    role:str

class UserResponse(BaseModel):
    id:int
    name:str
    email:str
    role:str

    class config:
        from_attributes = True


# establishes the database
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

get_db()








# Endpoints
@app.get("/")
def root():
    return {'messsage': 'Hello'}

# Get User

@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id:int, db:Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found!")
    return user

# Create User

 # serves as the route and takes the response model as the argument in order to know what to send back   
@app.post("/users/", response_model=UserResponse)
def create_user(user: UserCreate, db:Session = Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=404, detail="User already exists!")
    
    # create new user
    new_user = User(**user.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

# Update User

@app.put("/users/{user_id}", response_model=UserResponse)
def update_user(user_id:int, user:UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User does not exist!")
    for field, value in user.dict().items():
        setattr(db_user, field, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user
    
# Delete User
@app.delete("/users/{user_id}")
def delete_user(user_id:int, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user: 
        raise HTTPException(status_code=404, detail="User does not exist!")
    db.delete(db_user)
    db.commit()
    return {"message": "User Deleted!"}

# Get All Users
@app.get("/users/", response_model=List[UserResponse])
def get_all_users(db:Session = Depends(get_db)):
    return db.query(User).all()
