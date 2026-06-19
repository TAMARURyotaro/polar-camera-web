from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from datetime import datetime
import random
import cv2
import numpy as np
import PySpin

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "message": "Hello Polar Camera Backend"
    }

@app.get("/time")
def get_time():
    return {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

@app.get("/status")
def get_status():
    return {
        "fps": random.randint(28, 32),
        "dolp": round(random.random(), 2),
        "aolp": random.randint(0, 180)
    }

@app.get("/test-image")
def test_image():

    img = np.zeros((480, 640, 3), dtype=np.uint8)

    now = datetime.now().strftime("%H:%M:%S")

    cv2.putText(
        img,
        now,
        (50, 240),
        cv2.FONT_HERSHEY_SIMPLEX,
        2,
        (255, 255, 255),
        3
    )

    _, buffer = cv2.imencode(".jpg", img)

    return Response(
        content=buffer.tobytes(),
        media_type="image/jpeg"
    )
