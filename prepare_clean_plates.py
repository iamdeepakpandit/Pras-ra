import cv2
import numpy as np
from PIL import Image
import os

os.makedirs("assets/aarav_bholu/clean_plates", exist_ok=True)

# For each frame, we load the crop, remove header & footer banners, clean any comic text bubbles, and upscale
def clean_frame_1():
    # Bed sleeping frame
    img = cv2.imread("assets/aarav_bholu/storyboard_crops/frame_1.png")
    h, w = img.shape[:2]
    # Header badge is top-left (y: 0..48, x: 0..200)
    # Bottom text is y: 245..288
    # Clean region: y: 46..246, x: 0..512
    # Inpaint the top left badge area if we keep y from 0
    mask = np.zeros((h, w), dtype=np.uint8)
    mask[0:48, 0:210] = 255
    mask[242:h, :] = 255
    
    # Inpaint mask using Telea
    cleaned = cv2.inpaint(img, mask, inpaintRadius=5, flags=cv2.INPAINT_TELEA)
    # Crop clean content (slightly tighter to eliminate border artifacts)
    art = cleaned[8:245, 2:w-2]
    cv2.imwrite("assets/aarav_bholu/clean_plates/plate_1_clean.png", art)
    print("Cleaned Frame 1:", art.shape)

def clean_frame_2():
    # Sudden knock & blanket pull
    img = cv2.imread("assets/aarav_bholu/storyboard_crops/frame_2.png")
    h, w = img.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    mask[0:48, 0:220] = 255  # top badge
    mask[242:h, :] = 255     # bottom banner
    mask[70:150, 430:512] = 255 # 'Khat-khat-khat!' text
    
    cleaned = cv2.inpaint(img, mask, inpaintRadius=5, flags=cv2.INPAINT_TELEA)
    art = cleaned[8:245, 2:w-2]
    cv2.imwrite("assets/aarav_bholu/clean_plates/plate_2_clean.png", art)
    print("Cleaned Frame 2:", art.shape)

def clean_frame_3():
    # Hallway tiptoeing
    img = cv2.imread("assets/aarav_bholu/storyboard_crops/frame_3.png")
    h, w = img.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    mask[0:48, 0:220] = 255   # top badge
    mask[242:h, :] = 255      # bottom banner
    mask[120:190, 300:415] = 255 # speech bubble 'K-kaun hai wahan?'
    
    cleaned = cv2.inpaint(img, mask, inpaintRadius=5, flags=cv2.INPAINT_TELEA)
    art = cleaned[8:245, 2:w-2]
    cv2.imwrite("assets/aarav_bholu/clean_plates/plate_3_clean.png", art)
    print("Cleaned Frame 3:", art.shape)

def clean_frame_4():
    # Looming shadow
    img = cv2.imread("assets/aarav_bholu/storyboard_crops/frame_4.png")
    h, w = img.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    mask[0:48, 0:220] = 255   # top badge
    mask[242:h, :] = 255      # bottom banner
    
    cleaned = cv2.inpaint(img, mask, inpaintRadius=5, flags=cv2.INPAINT_TELEA)
    art = cleaned[8:245, 2:w-2]
    cv2.imwrite("assets/aarav_bholu/clean_plates/plate_4_clean.png", art)
    print("Cleaned Frame 4:", art.shape)

def clean_frame_5():
    # Kitchen glowing eyes (width is 1024)
    img = cv2.imread("assets/aarav_bholu/storyboard_crops/frame_5.png")
    h, w = img.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    mask[0:48, 0:220] = 255   # top badge
    mask[242:h, :] = 255      # bottom banner
    mask[15:70, 830:990] = 255 # 'Creeeeak...' text
    
    cleaned = cv2.inpaint(img, mask, inpaintRadius=5, flags=cv2.INPAINT_TELEA)
    art = cleaned[8:245, 2:w-2]
    cv2.imwrite("assets/aarav_bholu/clean_plates/plate_5_clean.png", art)
    print("Cleaned Frame 5:", art.shape)

def clean_frame_6():
    # Bholu struggling with laddoo box
    img = cv2.imread("assets/aarav_bholu/storyboard_crops/frame_6.png")
    h, w = img.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    mask[0:48, 0:220] = 255   # top badge
    mask[242:h, :] = 255      # bottom banner
    mask[120:190, 180:275] = 255 # 'POP!' star burst
    mask[130:220, 380:505] = 255 # speech bubble
    
    cleaned = cv2.inpaint(img, mask, inpaintRadius=5, flags=cv2.INPAINT_TELEA)
    art = cleaned[8:245, 2:w-2]
    cv2.imwrite("assets/aarav_bholu/clean_plates/plate_6_clean.png", art)
    print("Cleaned Frame 6:", art.shape)

def clean_frame_7():
    # Dosti ki shuruaat (eating laddoos)
    img = cv2.imread("assets/aarav_bholu/storyboard_crops/frame_7.png")
    h, w = img.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    mask[0:48, 0:220] = 255   # top badge
    mask[242:h, :] = 255      # bottom banner
    mask[130:210, 705-512:840-512] = 255 # speech bubble
    
    cleaned = cv2.inpaint(img, mask, inpaintRadius=5, flags=cv2.INPAINT_TELEA)
    art = cleaned[8:245, 2:w-2]
    cv2.imwrite("assets/aarav_bholu/clean_plates/plate_7_clean.png", art)
    print("Cleaned Frame 7:", art.shape)

if __name__ == "__main__":
    clean_frame_1()
    clean_frame_2()
    clean_frame_3()
    clean_frame_4()
    clean_frame_5()
    clean_frame_6()
    clean_frame_7()
