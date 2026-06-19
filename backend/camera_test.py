import PySpin
import cv2

system = PySpin.System.GetInstance()
cam_list = system.GetCameras()

cam = cam_list[0]

cam.Init()
cam.BeginAcquisition()

image = cam.GetNextImage()

if image.IsIncomplete():
    print("image incomplete")
else:
    img = image.GetNDArray()

    print("shape =", img.shape)

    cv2.imwrite("capture.png", img)

    print("saved capture.png")

image.Release()

cam.EndAcquisition()
cam.DeInit()

cam_list.Clear()
system.ReleaseInstance()