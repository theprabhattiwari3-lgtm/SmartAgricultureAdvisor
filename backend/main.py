from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.database import engine, Base, SessionLocal
from backend import models
from backend.auth import hash_password, verify_password


# =========================================================
# DATABASE
# =========================================================

Base.metadata.create_all(bind=engine)


# =========================================================
# FASTAPI APP
# =========================================================

app = FastAPI(
    title="Smart Agriculture Advisor",
    description="AI Powered Smart Agriculture Advisor",
    version="2.0"
)


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# REQUEST MODELS
# =========================================================

class RegisterUser(BaseModel):

    name: str
    email: str
    password: str


class LoginUser(BaseModel):

    email: str
    password: str
    role: str


# =========================================================
# HOME
# =========================================================

@app.get("/")
def home():

    return {
        "success": True,
        "message": "🌱 Smart Agriculture Advisor API is Running Successfully!",
        "version": "2.0"
    }


# =========================================================
# REGISTER FARMER
# =========================================================

@app.post("/register")
def register(user: RegisterUser):

    db: Session = SessionLocal()

    try:

        # Check existing email

        existing_user = db.query(
            models.User
        ).filter(
            models.User.email == user.email
        ).first()


        if existing_user:

            return {
                "success": False,
                "message": "Email already registered"
            }


        # Create farmer account

        new_user = models.User(

            name=user.name,

            email=user.email,

            password=hash_password(
                user.password
            ),

            role="farmer"

        )


        db.add(new_user)

        db.commit()

        db.refresh(new_user)


        return {

            "success": True,

            "message": "Farmer Registration Successful",

            "user": {

                "id": new_user.id,

                "name": new_user.name,

                "email": new_user.email,

                "role": new_user.role

            }

        }


    finally:

        db.close()


# =========================================================
# LOGIN
# =========================================================

@app.post("/login")
def login(user: LoginUser):

    db: Session = SessionLocal()

    try:

        # Find user

        existing_user = db.query(
            models.User
        ).filter(
            models.User.email == user.email
        ).first()


        # =================================================
        # DEMO ADMIN LOGIN
        # =================================================

        if (
            user.email == "admin@krishimitra.ai"
            and user.password == "admin123"
            and user.role == "admin"
        ):

            return {

                "success": True,

                "message": "Admin Login Successful",

                "user": {

                    "id": 0,

                    "name": "Administrator",

                    "email": "admin@krishimitra.ai",

                    "role": "admin"

                }

            }


        # =================================================
        # USER NOT FOUND
        # =================================================

        if existing_user is None:

            return {

                "success": False,

                "message": "User not found"

            }


        # =================================================
        # ROLE CHECK
        # =================================================

        if existing_user.role != user.role:

            return {

                "success": False,

                "message":
                    "Incorrect account type selected"

            }


        # =================================================
        # PASSWORD CHECK
        # =================================================

        if not verify_password(
            user.password,
            existing_user.password
        ):

            return {

                "success": False,

                "message": "Incorrect password"

            }


        # =================================================
        # SUCCESS
        # =================================================

        return {

            "success": True,

            "message": "Login Successful",

            "user": {

                "id":
                    existing_user.id,

                "name":
                    existing_user.name,

                "email":
                    existing_user.email,

                "role":
                    existing_user.role

            }

        }


    finally:

        db.close()


# =========================================================
# HEALTH CHECK
# =========================================================

@app.get("/health")
def health_check():

    return {

        "success": True,

        "status": "healthy",

        "service":
            "Smart Agriculture Advisor"

    }