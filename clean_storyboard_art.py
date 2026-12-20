import cv2
import numpy as np
import os

os.makedirs("assets/aarav_bholu/clean_plates", exist_ok=True)

# Exact text coordinates on the raw crops:
def clean_all():
    for idx in range(1, 8):
        img = cv2.imread(f"assets/aarav_bholu/storyboard_crops/frame_{idx}.png")
        h, w = img.shape[:2]
        mask = np.zeros((h, w), dtype=np.uint8)
        
        # 1. Top banner: y in 0..48
        mask[0:48, :] = 255
        # 2. Bottom banner: y in 242..h
        mask[242:h, :] = 255
        
        if idx == 1:
            # Frame 1 badge
            mask[0:50, 0:220] = 255
        elif idx == 2:
            # 'Khat-khat-khat!' and sound lines
            mask[0:180, 360:w] = 255
        elif idx == 3:
            # 'K-kaun hai wahan?' speech bubble
            mask[0:95, 230:435] = 255
            mask[95:135, 260:330] = 255 # pointer tail
        elif idx == 4:
            # No bubbles in frame 4
            pass
        elif idx == 5:
            # 'Creeeeak...' in frame 5
            mask[0:80, 780:w] = 255
            # sound lines near eyes
            mask[70:160, 670:740] = 255
        elif idx == 6:
            # Frame 6: 'POP!' burst on top-middle
            mask[0:180, 110:320] = 255
            # Giant speech bubble on top-right: x: 370..w, y: 0..120
            mask[0:120, 370:w] = 255
        elif idx == 7:
            # Frame 7: Speech bubble 'Lo Bholu...'
            mask[0:105, 195:355] = 255
            mask[105:135, 210:255] = 255 # pointer tail
            
        # Inpaint Telea
        cleaned = cv2.inpaint(img, mask, inpaintRadius=9, flags=cv2.INPAINT_TELEA)
        # Second pass with NS
        cleaned = cv2.inpaint(cleaned, mask, inpaintRadius=5, flags=cv2.INPAINT_NS)
        
        # Crop inner area to remove borders
        art = cleaned[8:244, 2:w-2]
        out_p = f"assets/aarav_bholu/clean_plates/frame_{idx}_art.png"
        cv2.imwrite(out_p, art)
        print(f"Cleaned frame {idx} -> {out_p}: {art.shape}")

if __name__ == "__main__":
    clean_all()
