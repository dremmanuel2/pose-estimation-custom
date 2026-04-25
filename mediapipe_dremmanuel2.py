import cv2
import time
import mediapipe as mp
import win32gui
import win32ui
import win32con
import win32api
import numpy as np
from threading import Thread
import pyautogui
import pyperclip
pyautogui.FAILSAFE = True  #自启动故障处理
class move(object):
    global dmo
    dmo=45
    global tmo
    tmo=0.10008
    def start(self):
        pyautogui.rightClick()
    # def jump(self):
    #     pyautogui.click(100, 200, clicks=1)
    def up(self):
        pyautogui.dragRel(0,-dmo,tmo)
        pyautogui.moveRel(0,dmo)
        print('up')
    def down(self):
        pyautogui.dragRel(0, dmo,tmo)
        pyautogui.moveRel(0, -dmo)
        print('down')
    def left(self):
        pyautogui.dragRel(-dmo, 0,tmo)
        pyautogui.moveRel(dmo, 0)
        print('left')
    def right(self):
        pyautogui.dragRel(dmo, 0,tmo)
        pyautogui.moveRel(-dmo, 0)
        print('right')
    def fun(self):
        pyautogui.doubleClick()

def grab_screen(region=None):
    hwin = win32gui.GetDesktopWindow()
    if region:
        left, top, x2, y2 = region
        width = x2 - left + 1
        height = y2 - top + 1
    else:
        width = win32api.GetSystemMetrics(win32con.SM_CXVIRTUALSCREEN)
        height = win32api.GetSystemMetrics(win32con.SM_CYVIRTUALSCREEN)
        left = win32api.GetSystemMetrics(win32con.SM_XVIRTUALSCREEN)
        top = win32api.GetSystemMetrics(win32con.SM_YVIRTUALSCREEN)
    hwindc = win32gui.GetWindowDC(hwin)
    srcdc = win32ui.CreateDCFromHandle(hwindc)
    memdc = srcdc.CreateCompatibleDC()
    bmp = win32ui.CreateBitmap()
    bmp.CreateCompatibleBitmap(srcdc, width, height)
    memdc.SelectObject(bmp)
    memdc.BitBlt((0, 0), (width, height), srcdc, (left, top), win32con.SRCCOPY)
    signedIntsArray = bmp.GetBitmapBits(True)
    img = np.frombuffer(signedIntsArray, dtype='uint8')
    img.shape = (height, width, 4)
    srcdc.DeleteDC()
    memdc.DeleteDC()
    win32gui.ReleaseDC(hwin, hwindc)
    win32gui.DeleteObject(bmp.GetHandle())
    return cv2.cvtColor(img, cv2.COLOR_BGRA2RGB)


mp_drawing = mp.solutions.drawing_utils
mpPose = mp.solutions.pose
pose = mpPose.Pose()
# mp_holistic = mp.solutions.holistic
# holistic = mp_holistic.Holistic(
# min_detection_confidence=0.5, min_tracking_confidence=0.5)
cap = cv2.VideoCapture(0)
time.sleep(2)
unim=1
mo=move()
ctm=0
while cap.isOpened() and unim==1:
    success, image = cap.read()
    # deskimage = grab_screen([900,0,1920,1080])
    deskimage = pyautogui.screenshot(region=[900,0,1020,1080])  # 分别代表：左上角坐标，宽高
    # 对获取的图片转换成二维矩阵形式，后再将RGB转成BGR
    # 因为imshow,默认通道顺序是BGR，而pyautogui默认是RGB所以要转换一下，不然会有点问题
    deskimage = cv2.cvtColor(np.asarray(deskimage), cv2.COLOR_RGB2BGR)
    image = cv2.cvtColor(cv2.flip(image, 1), cv2.COLOR_BGR2RGB)
    image = cv2.flip(image, 1)
    image.flags.writeable = False
    image = cv2.resize(image, (200, 100))
    results = pose.process(image)
    image.flags.writeable = True
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    imgHeight = deskimage.shape[0]
    imgWidth = deskimage.shape[1]
    win = win32gui.FindWindow(None,'e22Soft iVCam')
    if results.pose_landmarks:
        mp_drawing.draw_landmarks(
            deskimage, results.pose_landmarks, mpPose.POSE_CONNECTIONS,mp_drawing.DrawingSpec(color =(0,0,255),thickness=10))
        mp_drawing.draw_landmarks(
            image, results.pose_landmarks, mpPose.POSE_CONNECTIONS)
        Py10 = results.pose_landmarks.landmark[10].y  #嘴
        Py11 = results.pose_landmarks.landmark[11].y  #left肩
        Py12 = results.pose_landmarks.landmark[12].y  #right肩
        Py15 = results.pose_landmarks.landmark[15].y  #right 手腕y
        Py16 = results.pose_landmarks.landmark[16].y  #left 手腕y
        Px15 = results.pose_landmarks.landmark[15].x  # right 手腕x
        Px16 = results.pose_landmarks.landmark[16].x  # left 手腕x
        Py24 = results.pose_landmarks.landmark[24].y  #left 腰
        Py23 = results.pose_landmarks.landmark[23].y  #right 腰
        Py26 = results.pose_landmarks.landmark[26].y  # left 膝盖
        Py25 = results.pose_landmarks.landmark[25].y  # right 膝盖


        if ctm==0:
            if abs(Px15-Px16)<=0.09:
                t1 = Thread(target=mo.up())
                t1.start()
                ctm=1
            elif Py16>=(Py24+Py26)/2 or Py15>=(Py25+Py23)/2:
                t2 = Thread(target=mo.down())
                t2.start()
                ctm=2
                # print(abs(Px15-Px16))
            elif Py15 <= Py12:
                t3 = Thread(target=mo.right())
                t3.start()
                ctm=3
            elif Py16 <= Py11:
                t4 = Thread(target= mo.left())
                t4.start()
                ctm=4
        elif ctm==1:
            if abs(Px15-Px16)>0.09:
                ctm=0
                continue
        elif ctm==2:
            if Py16<(Py24+Py26)/2 and Py15<(Py25+Py23)/2:
                ctm=0
                continue
        elif ctm==3:
            if Py15 > Py12:
                ctm=0
                continue
        elif ctm==4:
            if Py16 > Py11:
                ctm=0
                continue
        # for id, lm in enumerate(results.pose_landmarks.landmark):
        #     xPos = int(lm.x * imgWidth)
        #     yPos = int(lm.y * imgHeight)
        #     # cv2.putText(deskimage, str(id), (xPos - 25, yPos + 5), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 1)
        #     h, w, c = image.shape
        #     # print(id, lm)
        #     cx, cy = int(lm.x * w), int(lm.y * h)
        #     cv2.circle(deskimage, (cx, cy), 5, (255, 0, 0), cv2.FILLED)
    # screen_resolution = (1920, 1080)  # 假设屏幕的分辨率为1920x1080
    # deskimg_size = (deskimg.shape[1], deskimg.shape[0])  # 获取图像的宽度和高度
    # position = (0, 0)  # 将图像显示在屏幕的左上角
    cv2.namedWindow('Image', cv2.WINDOW_NORMAL)
    cv2.namedWindow('cap', cv2.WINDOW_NORMAL)

    # 在屏幕上显示图像
    deskimage=cv2.resize(deskimage,(700,768))

    # cv2.resizeWindow('Image', 700, 768)
    # cv2.resizeWindow('cap', 200, 100)
    cv2.setWindowProperty("Image", cv2.WND_PROP_TOPMOST, 2)
    cv2.setWindowProperty("cap", cv2.WND_PROP_TOPMOST, 1)
    cv2.imshow('Image', deskimage)
    cv2.imshow('cap', image)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        cv2.destroyAllWindows()
        unim=0

        break
    if cv2.getWindowProperty('Image', cv2.WND_PROP_VISIBLE) < 1:
        cv2.destroyAllWindows()
        unim=0

        break

pose.close()
cap.release()
cv2.destroyAllWindows()

# from tkinter import *
# def on_resize(evt):
#     tk.configure(width=evt.width,height=evt.height)
#     canvas.create_rectangle(0, 0, canvas.winfo_width(), canvas.winfo_height(), fill=TRANSCOLOUR, outline=TRANSCOLOUR)
#     print(canvas.winfo_width())
#
# if __name__ == '__main__':
#     TRANSCOLOUR = 'gray'
#     tk = Tk()
#     tk.geometry('500x400+500+400')
#     tk.title('有趣的透明窗体-开篇了！！！')
#     tk.wm_attributes('-transparentcolor', TRANSCOLOUR)
#
#     canvas = Canvas(tk)
#     canvas.pack(fill=BOTH, expand=Y)
#
#     canvas.create_rectangle(0, 0, canvas.winfo_width(), canvas.winfo_height(), fill=TRANSCOLOUR, outline=TRANSCOLOUR)
#     tk.bind('<Configure>', on_resize)
#     tk.overrideredirect(True)
#     tk.mainloop()
