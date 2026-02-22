from fastapi import FastAPI,Depends,HTTPException
from sqlalchemy import create_engine,Column,String,Integer
from sqlalchemy.orm import Session,sessionmaker,declarative_base
from pydantic import BaseModel
from typing import List



app=FastAPI()
engine=create_engine("sqlite:///users.db",connect_args={"check_same_thread":False})
Session_local=sessionmaker(autoflush=False,autocommit=False,bind=engine)

Base=declarative_base()

class Users(Base):
    __tablename__="user"
    id= Column(Integer,primary_key=True,index=True)
    name= Column(String,nullable=False)
    email =Column(String, nullable=False,unique=True)
    role=Column(String,nullable=False)


Users.metadata.create_all(bind=engine)

def get_db():
    db=Session_local()
    try:
        yield db
    finally:
        db.close()

class User_create(BaseModel):
    name : str
    email : str
    role: str


class User_response(BaseModel):
    id: int
    name:str
    email:str
    role:str

    class cofig:
        from_attributes:True

@app.get("/")
def welcome():
    return {"Hello : welcome to the page"}

@app.post("/user/",response_model=User_response)
def user_creation(u:User_create,db:Session=Depends(get_db)):
    x= db.query(Users).filter(Users.email==u.email).first()
    if x:
        raise HTTPException(status_code=402,discription="Email already present ")
    item=Users(**u.dict())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.get("/user/{user_id}",response_model=User_response)
def get_specific_user(user_id:int,db:Session=Depends(get_db)):
    x=db.query(Users).filter(Users.id==user_id).first()
    if not x:
        raise HTTPException(status_code=402,detail="given id not found")
    return x

@app.put("/user/{user_id}",response_model=User_response)
def update_specific_user(user_id:int,updated:User_create,db:Session=Depends(get_db)):
    db_user=db.query(Users).filter(Users.id==user_id).first()
    if not db_user:
        raise HTTPException(status_code=402,detail="user not found")
    for field,value in updated:
        setattr(db_user,field,value)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.get("/user/",response_model=List[User_response])
def bring_all_users(db:Session=Depends(get_db)):
    x=db.query(Users).all()
    if not x:
        raise HTTPException(status_code=402,detail="there are no users in the database")

    return x
    

@app.delete("/user/{user_id}")
def delete_specific_user(user_id:int,db:Session=Depends(get_db)):
    x=db.query(Users).filter(Users.id==user_id).first()
    if not x:
        raise HTTPException(status_code=402,detail="user not in the database")
    db.delete(x)
    db.commit()
    return {"User":"deleted successfully"}