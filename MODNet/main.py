import cv2
import numpy as np
import time
from background_choosing.ui import UIManager, overlay_image
from background_subtraction.modnet import ModNetWebCam
from image_harmonization.harmonization import HarmonizerModule


# ----------------------------- Init -----------------------------
ui = UIManager(screen_width=1280, screen_height=720)
cam_index = 0

# Load MODNet for background subtraction
ckpt = r"F:\Omar 3amora\Photo Booth\MODNet\pretrained\modnet_webcam_portrait_matting.ckpt"
modnet = ModNetWebCam(ckpt_path=ckpt, cam_index=cam_index)

# Load Harmonizer model
harmonizer_ckpt = r"F:\Omar 3amora\Photo Booth\Harmonizer\pretrained\harmonizer.pth"
harmonizer = HarmonizerModule(pretrained_path=harmonizer_ckpt)

cv2.namedWindow("Photo Booth")
cv2.setMouseCallback("Photo Booth", ui.mouse_callback)


# ----------------------------- Main loop -----------------------------
while True:
    ret, frame = modnet.cap.read()
    if not ret:
        break

    # Mirror for natural preview
    frame = cv2.flip(frame, 1)

    # Get alpha matte (foreground mask)
    matte = modnet.get_foreground(frame)  # matte in [0,1], same size as frame

    # --- Create composited background ---
    if ui.bg_fit is not None:
        fg_only = matte * frame
        blended = fg_only + (1 - matte) * ui.bg_fit
        blended = np.uint8(blended)

        # Apply Harmonization
        try:
            harmonized = harmonizer.harmonize(blended, matte)
        except Exception as e:
            print(f"[WARN] Harmonizer failed: {e}")
            harmonized = blended
    else:
        harmonized = frame.copy()

    # --- Prepare frame for display ---
    display_frame = harmonized.copy()
    ui.draw_buttons(display_frame)

    # --- Handle countdown animation ---
    countdown_finished = ui.handle_countdown(display_frame)

    # --- Save photo when countdown ends ---
    if countdown_finished:
        filename = time.strftime("photo_%Y-%m-%d_%H-%M-%S.tiff")
        cv2.imwrite(filename, harmonized, [cv2.IMWRITE_TIFF_COMPRESSION, 1])  # 1 = no compression
        print(f"✅ Saved harmonized photo as {filename}")

    # --- Display live preview ---
    cv2.imshow("Photo Booth", display_frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break

# ----------------------------- Cleanup -----------------------------
modnet.cap.release()
cv2.destroyAllWindows()
print("👋 Exiting Photo Booth.")
