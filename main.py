import socket
import sounddevice as sd
from vosk import Model, KaldiRecognizer
import queue
import json
import sys
import time

# -------------------------
# CONFIG
# -------------------------
ESP_IP = "192.168.4.1"
ESP_PORT = 80
MODEL_PATH = "model"   # Place vosk model in /model folder

# Thresholds (clean + readable)
LEFT_THRESHOLD = 550
CENTER_MIN = 600
CENTER_MAX = 1000
RIGHT_THRESHOLD = 1000

AREA_FAST = 150000
AREA_STOP = 2000

# -------------------------
# SETUP
# -------------------------
audio_queue = queue.Queue()
last_command = None   # prevent spamming same command


# -------------------------
# AUDIO CALLBACK
# -------------------------
def callback(indata, frames, time_info, status):
    if status:
        print(status, file=sys.stderr)
    audio_queue.put(bytes(indata))


# -------------------------
# SEND COMMAND (optimized)
# -------------------------
def send_command(cmd):
    global last_command

    if cmd == last_command:
        return  # avoid sending duplicate commands

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.5)
        s.connect((ESP_IP, ESP_PORT))
        s.send(cmd.encode())
        s.close()

        last_command = cmd
        print(f"-> SENT: {cmd}")

    except Exception as e:
        print(f"Connection Error: {e}")


# -------------------------
# STOP WHEN NO HAND
# -------------------------
def handle_no_contour():
    send_command("S")
    print("VIDEO CONTROL: Stop (no contour detected)")


# -------------------------
# LOAD VOSK MODEL
# -------------------------
model = Model(MODEL_PATH)
rec = KaldiRecognizer(model, 16000)


# -------------------------
# VIDEO MODE
# -------------------------
def video():
    import numpy as np
    import cv2 as cv

    cap = cv.VideoCapture(0)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv.flip(frame, 1)
        hsv = cv.cvtColor(frame, cv.COLOR_BGR2HSV)

        mask = cv.inRange(hsv, (0, 48, 80), (20, 255, 255))
        contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)

        if contours:
            hand = max(contours, key=cv.contourArea)
            area = cv.contourArea(hand)

            if area > AREA_STOP:
                M = cv.moments(hand)

                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])

                    cv.circle(frame, (cx, 200), 40, (255, 0, 0), -1)

                    # Direction logic
                    if cx < LEFT_THRESHOLD:
                        send_command("L")
                        print(f"VIDEO: Left (cx={cx})")

                    elif CENTER_MIN < cx < CENTER_MAX:
                        send_command("F")
                        print(f"VIDEO: Forward (cx={cx}, area={area})")

                        if area > AREA_FAST:
                            send_command("FAST")
                            print("VIDEO: Fast")

                    elif cx > RIGHT_THRESHOLD:
                        send_command("R")
                        print(f"VIDEO: Right (cx={cx})")

        else:
            handle_no_contour()

        cv.imshow("Robot Vision", frame)

        if cv.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv.destroyAllWindows()


# -------------------------
# MAIN VOICE LOOP
# -------------------------
try:
    print("Modes Available: Voice | Video")
    print("Say 'video' to switch")

    with sd.RawInputStream(
        samplerate=16000,
        blocksize=8000,
        dtype='int16',
        channels=1,
        callback=callback
    ):

        print("Listening for commands...")

        while True:
            data = audio_queue.get()

            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                text = result.get("text", "").lower()

                if not text:
                    continue

                print(f"Heard: {text}")

                # -------------------------
                # SWITCH MODE
                # -------------------------
                if text in ["video", "switch"]:
                    print("Switching to VIDEO mode...")
                    video()
                    print("Back to VOICE mode...")
                    continue

                # -------------------------
                # VOICE COMMANDS
                # -------------------------
                if "forward" in text:
                    send_command("F")

                elif "back" in text:
                    send_command("B")

                elif "left" in text:
                    send_command("L")

                elif "right" in text:
                    send_command("R")

                elif "stop" in text:
                    send_command("S")

                elif "fast" in text:
                    send_command("FAST")

                elif "slow" in text:
                    send_command("SLOW")


except KeyboardInterrupt:
    print("\nStopping...")

except Exception as e:
    print(f"Error: {e}")
