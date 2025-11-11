import cv2
import numpy as np

def detect_human_color(show_window=False):
    """
    Detects red color from webcam feed to simulate human detection.
    Returns True if red color is detected, otherwise False.
    """

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("⚠️ Camera not found or cannot be accessed.")
        return False

    ret, frame = cap.read()
    cap.release()

    if not ret:
        print("⚠️ Failed to read frame from camera.")
        return False

    # Convert frame to HSV (better for color detection)
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    cv2.imshow("HSV View", hsv)
    cv2.waitKey(1)

    # Define red color range (two ranges because red wraps around hue=0)
    lower_red1 = np.array([0, 40, 40])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([170, 40, 40])
    upper_red2 = np.array([180, 255, 255])


    # Mask for red regions
    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    mask = mask1 | mask2

    cv2.imshow("Red Mask", mask)
    cv2.waitKey(1)


    # Calculate number of red pixels
    red_pixels = np.count_nonzero(mask)

    height, width = mask.shape
    total_pixels = height * width

    # Percentage of red pixels in the frame
    red_ratio = red_pixels / total_pixels
    print(red_ratio, red_pixels, total_pixels)
    if show_window:
        cv2.imshow("Camera Feed", frame)
        cv2.imshow("Red Mask", mask)
        cv2.waitKey(1)  # don’t block loop

    # Trigger threshold — adjust based on lighting
    if red_ratio > 0.01:  # 1% of frame is red
        print("👀 Red object detected!")
        return True
    return False
