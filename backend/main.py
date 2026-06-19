from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from datetime import datetime
import random
import cv2
import numpy as np
import PySpin

system = PySpin.System.GetInstance()
cam_list = system.GetCameras()

if cam_list.GetSize() == 0:
    raise RuntimeError("Camera not found")

cam = cam_list[0]

cam.Init()

print(cam.PixelFormat)

print(
    "PixelFormat =",
    cam.PixelFormat.GetCurrentEntry().GetSymbolic()
)

cam.BeginAcquisition()

print("Exposure =", cam.ExposureTime.GetValue())
print("Gain =", cam.Gain.GetValue())

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

latest = None

def capture_once():
    global latest

    latest = get_polar_images()

    return {"status": "ok"}

def get_polar_images():

    for _ in range(30):
        try:
            old = cam.GetNextImage(1)
            old.Release()
        except:
            break

    image = cam.GetNextImage()

    print("FrameID =", image.GetFrameID())
    print("Timestamp =", image.GetTimeStamp())

    if image.IsIncomplete():
        image.Release()
        raise RuntimeError("Image incomplete")

    img = image.GetNDArray()

    img0   = img[1::2, 1::2]
    img45  = img[0::2, 1::2]
    img90  = img[0::2, 0::2]
    img135 = img[1::2, 0::2]

    S0 = img0.astype(np.float32) + img90.astype(np.float32)
    S1 = img0.astype(np.float32) - img90.astype(np.float32)
    S2 = img45.astype(np.float32) - img135.astype(np.float32)

    dolp = np.sqrt(S1 * S1 + S2 * S2) / (S0 + 1e-6)

    dolp_img = (
        np.clip(dolp, 0, 1) * 255
    ).astype(np.uint8)

    aolp = 0.5 * np.arctan2(S2, S1)

    aolp_img = (
        (aolp + np.pi / 2) / np.pi * 255
    ).astype(np.uint8)

    print(
        "0   =", np.mean(img0),
        "45  =", np.mean(img45),
        "90  =", np.mean(img90),
        "135 =", np.mean(img135)
    )

    print("DoLP mean =", np.mean(dolp))
    print("AoLP mean =", np.mean(aolp))

    image.Release()

    return (
        img,
        img0,
        img45,
        img90,
        img135,
        dolp_img,
        aolp_img
    )

@app.get("/capture")
def capture():
    return capture_once()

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


@app.get("/raw")
def raw():

    global latest

    if latest is None:
        latest = get_polar_images()

    img, _, _, _, _, _, _ = latest

    _, buffer = cv2.imencode(".jpg", img)

    return Response(
        content=buffer.tobytes(),
        media_type="image/jpeg"
    )

@app.get("/raw0")
def raw0():

    global latest

    if latest is None:
        latest = get_polar_images()

    _, img0, _, _, _, _, _ = latest

    _, buffer = cv2.imencode(".jpg", img0)

    return Response(
        content=buffer.tobytes(),
        media_type="image/jpeg"
    )

@app.get("/raw45")
def raw45():

    global latest

    if latest is None:
        latest = get_polar_images()

    _, _, img45, _, _, _, _ = latest
    _, buffer = cv2.imencode(".jpg", img45)

    return Response(
        content=buffer.tobytes(),
        media_type="image/jpeg"
    )


@app.get("/raw90")
def raw90():

    global latest

    if latest is None:
        latest = get_polar_images()

    _, _, _, img90, _, _, _ = latest
    _, buffer = cv2.imencode(".jpg", img90)

    return Response(
        content=buffer.tobytes(),
        media_type="image/jpeg"
    )

@app.get("/raw135")
def raw135():

    global latest

    if latest is None:
        latest = get_polar_images()

    _, _, _, _, img135, _, _ = latest
    _, buffer = cv2.imencode(".jpg", img135)

    return Response(
        content=buffer.tobytes(),
        media_type="image/jpeg"
    )



@app.get("/dolp")
def dolp():

    global latest

    if latest is None:
        latest = get_polar_images()

    _, _, _, _, _, dolp_img, _ = latest
    _, buffer = cv2.imencode(".jpg", dolp_img)

    return Response(
        content=buffer.tobytes(),
        media_type="image/jpeg"
    )


@app.get("/aolp")
def aolp():

    global latest

    if latest is None:
        latest = get_polar_images()

    _, _, _, _, _, _, aolp_img = latest
    _, buffer = cv2.imencode(".jpg", aolp_img)

    return Response(
        content=buffer.tobytes(),
        media_type="image/jpeg"
    )