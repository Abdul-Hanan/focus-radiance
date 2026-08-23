# focus-radiance

Applies a radial brightness effect to an image, simulating a spotlight.

This project loads a dynamically generated static image, then applies a radial brightness enhancement effect centered at a predefined "clicked" pixel. Pixels closer to the center become brighter, while those further away gradually retain their original brightness, mimicking a spotlight.

**Features:**
- Generates a simple synthetic image for standalone operation.
- Applies a customizable radial brightness effect using NumPy and OpenCV.
- Saves both the original and processed images to files.
- Designed for headless environments, avoiding any GUI or interactive elements.

## How to Run

1.  **Install dependencies:**
    Ensure you have `opencv-python` and `numpy` installed.
    ```bash
    pip install -r requirements.txt
    ```

2.  **Execute the script:**
    Run the `main.py` script directly.
    ```bash
    python main.py
    ```

## Output

Upon successful execution, the script will generate two image files in the same directory:
-   `focus-radiance_original.png`: The initial synthetic image before any effects.
-   `focus-radiance_processed.png`: The image with the radial brightness effect applied.

The "mouse click" position and the brightness effect's intensity and falloff can be adjusted by modifying the `CLICK_POINT_X`, `CLICK_POINT_Y`, `BRIGHTNESS_INTENSITY`, and `BRIGHTNESS_EXPONENT` variables within `main.py`.