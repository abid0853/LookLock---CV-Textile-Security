import cv2
import numpy as np
from ultralytics import YOLO
import time
import winsound
from threading import Thread # <--- THE SECRET WEAPON

# --- CONFIGURATION ---
# Replace with your IP Webcam URL (e.g., "http://192.168.x.x:8080/video")
CAMERA_URL = 0
STRICTNESS = 40

# --- CLASS: THREADED CAMERA (KILLS LATENCY) ---
class ThreadedCamera:
    def __init__(self, src=0):
        self.capture = cv2.VideoCapture(src)
        # Force a small buffer size (works on some backends)
        self.capture.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        # Read the first frame to start
        (self.status, self.frame) = self.capture.read()
        
        # Start the background thread
        self.thread = Thread(target=self.update, args=())
        self.thread.daemon = True # Kills thread when main program ends
        self.thread.start()

    def update(self):
        # This loop runs infinitely in the background
        # It constantly overwrites 'self.frame' with the NEWEST data
        while True:
            if self.capture.isOpened():
                (self.status, self.frame) = self.capture.read()
            
            # Tiny sleep to prevent CPU overheating
            time.sleep(0.005)

    def get_frame(self):
        # Main program calls this to get the absolute latest frame
        return self.status, self.frame

# --- GLOBAL STORAGE ---
current_vip_hue = None 
vip_face_locked = False

# --- LOAD ENGINES ---
print("[SYSTEM] Loading Body Detector (YOLO)...")
yolo = YOLO('yolov8n.pt') 

# Load Face Detector (Built-in OpenCV)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

print("[SYSTEM] Engines Ready.")

def beep(mode):
    try:
        if mode == "alarm": winsound.Beep(1000, 800)
        elif mode == "scan": winsound.Beep(600, 200)
    except: pass

def get_dress_color(img_crop):
    if img_crop.size == 0: return None
    hsv = cv2.cvtColor(img_crop, cv2.COLOR_BGR2HSV)
    h, w, _ = hsv.shape
    center = hsv[int(h*0.3):int(h*0.7), int(w*0.3):int(w*0.7)]
    if center.size == 0: return None
    avg_hue = np.mean(center[:,:,0]) 
    return avg_hue

# --- MAIN LOOP ---
# Use the new class instead of cv2.VideoCapture
print(f"[CONNECTING] Connecting to {CAMERA_URL}...")
cap = ThreadedCamera(CAMERA_URL)

# Wait a moment for connection
time.sleep(1.0)

cv2.namedWindow("LookLock ULTRA-FAST", cv2.WINDOW_NORMAL)

while True:
    # 1. GET LATEST FRAME (Non-Blocking)
    ret, frame = cap.get_frame()
    
    if not ret or frame is None:
        print("[WARNING] Frame drop or connection lost...")
        time.sleep(0.5)
        continue

    # Resize for speed (crucial for latency)
    frame = cv2.resize(frame, (1000, 600))
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    h, w, _ = frame.shape
    mid_x = w // 2

    # Draw Zones
    cv2.line(frame, (mid_x, 0), (mid_x, h), (255, 255, 0), 2)
    cv2.putText(frame, "ENTRY (Register)", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
    cv2.putText(frame, "EXIT (Verify)", (mid_x + 20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

    # 2. DETECT FACES 
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)

    # 3. DETECT BODIES 
    results = yolo(frame, classes=[0], verbose=False, conf=0.5)
    
    for result in results:
        for box in result.boxes:
            bx1, by1, bx2, by2 = map(int, box.xyxy[0])
            
            # Check Face Inside Body
            has_face = False
            for (fx, fy, fw, fh) in faces:
                fcx = fx + fw // 2
                fcy = fy + fh // 2
                if bx1 < fcx < bx2 and by1 < fcy < by2:
                    has_face = True
                    cv2.rectangle(frame, (fx, fy), (fx+fw, fy+fh), (255, 0, 255), 2)
            
            if has_face:
                body_crop = frame[by1:by2, bx1:bx2]
                current_hue = get_dress_color(body_crop)
                
                if current_hue is None: continue

                # Zone Logic
                box_center = (bx1 + bx2) // 2

                if box_center < mid_x:
                    current_vip_hue = current_hue
                    vip_face_locked = True
                    cv2.rectangle(frame, (bx1, by1), (bx2, by2), (0, 255, 255), 2)
                    cv2.putText(frame, "LOCKED", (bx1, by1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

                else:
                    if not vip_face_locked:
                        cv2.putText(frame, "UNKNOWN", (bx1, by1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)
                    else:
                        diff = abs(current_vip_hue - current_hue)
                        if diff > 90: diff = 180 - diff
                        
                        if diff < STRICTNESS:
                            cv2.rectangle(frame, (bx1, by1), (bx2, by2), (0, 255, 0), 3)
                            cv2.putText(frame, "MATCH", (bx1, by1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                        else:
                            cv2.rectangle(frame, (bx1, by1), (bx2, by2), (0, 0, 255), 3)
                            cv2.putText(frame, "ALARM", (bx1, by1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                            beep("alarm")

    cv2.imshow("LookLock ULTRA-FAST", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()