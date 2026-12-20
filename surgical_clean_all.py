import cv2
import numpy as np

def surgical_clean_frame_6():
    img = cv2.imread("assets/aarav_bholu/storyboard_crops/frame_6.png")
    h, w = img.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    
    # 1. Top banner: y in 0..48
    mask[0:48, :] = 255
    # 2. Bottom banner: y in 242..h
    mask[242:h, :] = 255
    
    # 3. POP burst is red/yellow in x: 175..310, y: 25..125
    # Detect non-blue colors in this region (red > blue + 30)
    sub = img[20:130, 170:310]
    b, g, r = cv2.split(sub)
    pop_mask = ((r > 120) & (b < 100)) | ((r > 180) & (g > 150))
    mask[20:130, 170:310][pop_mask] = 255
    # Dilate pop mask slightly
    kernel = np.ones((7, 7), np.uint8)
    mask[15:135, 165:315] = cv2.dilate(mask[15:135, 165:315], kernel)
    
    # 4. Speech bubble on top right: x: 385..512, y: 0..115
    mask[0:115, 385:w] = 255
    
    cleaned = cv2.inpaint(img, mask, inpaintRadius=7, flags=cv2.INPAINT_TELEA)
    # Crop borders
    art = cleaned[8:244, 2:w-2]
    cv2.imwrite("assets/aarav_bholu/clean_plates/frame_6_perfect.png", art)
    print("Saved frame_6_perfect.png:", art.shape)

surgical_clean_frame_6()
