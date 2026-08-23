import cv2
import numpy as np
import os

# --- Configuration ---
REPO_NAME = "focus-radiance"
DESCRIPTION = "Applies a radial brightness effect to an image, simulating a spotlight."
OUTPUT_ORIGINAL_FILENAME = f"{REPO_NAME}_original.png"
OUTPUT_PROCESSED_FILENAME = f"{REPO_NAME}_processed.png"

# Simulated mouse click coordinates (relative to image top-left)
# Ensure these coordinates are within the generated image dimensions.
CLICK_POINT_X = 150
CLICK_POINT_Y = 150

# Parameters for the brightness effect
BRIGHTNESS_INTENSITY = 0.7  # How strong the brightness increase is (0.0 to 1.0, 1.0 means 100% increase at center)
BRIGHTNESS_EXPONENT = 2.0   # Controls the falloff curve (higher = sharper, more concentrated bright spot)

# Dimensions for the synthetic image
IMAGE_WIDTH = 300
IMAGE_HEIGHT = 300

def generate_synthetic_image(width, height):
    """
    Generates a simple synthetic image with gradients and text.
    """
    img = np.zeros((height, width, 3), dtype=np.uint8)

    # Blue gradient background (vertical)
    for y in range(height):
        img[y, :, 0] = int(255 * (y / height))  # Blue channel

    # Green gradient (horizontal)
    for x in range(width):
        img[:, x, 1] = int(255 * (x / width))  # Green channel

    # Red square in a corner
    img[20:70, 20:70, 2] = 200

    # Add some text to make the effect more visible on features
    text = "Focus Here!"
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.8
    font_thickness = 2
    
    # Get text size to center it
    text_size = cv2.getTextSize(text, font, font_scale, font_thickness)[0]
    text_x = (width - text_size[0]) // 2
    text_y = (height + text_size[1]) // 2
    
    cv2.putText(img, text, (text_x, text_y), font, font_scale, (255, 255, 255), font_thickness, cv2.LINE_AA)

    return img

def apply_radial_brightness(image, click_x, click_y, intensity, exponent):
    """
    Applies a radial brightness effect centered at (click_x, click_y).
    Pixels closer to the center become brighter, further ones remain original.
    """
    h, w, _ = image.shape
    
    # Create coordinate grids for all pixels
    y_coords, x_coords = np.indices((h, w))

    # Calculate squared Euclidean distance from the click point for each pixel
    distances_sq = (x_coords - click_x)**2 + (y_coords - click_y)**2
    distances = np.sqrt(distances_sq)

    # Determine the maximum possible distance from the click point within the image.
    # This is crucial for normalizing the effect correctly, especially if the click
    # is near a corner and the effect should span the entire image.
    max_possible_dist = 0.0
    # Check distances to all four corners of the image
    for r, c in [(0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)]:
        dist_to_corner = np.sqrt((c - click_x)**2 + (r - click_y)**2)
        if dist_to_corner > max_possible_dist:
            max_possible_dist = dist_to_corner

    # Handle cases where image is tiny or click is on its own (1x1 image)
    if max_possible_dist == 0:
        max_possible_dist = 1.0 # Avoid division by zero, practically means no effect scaling needed

    # Normalize distances to a 0-1 range (0 at click point, 1 at max possible distance)
    normalized_distances = distances / max_possible_dist

    # Calculate brightness factor: 1.0 at the click point, decreasing to 0.0 at max distance.
    # The exponent controls the falloff curve; higher values make the bright spot more concentrated.
    brightness_factor = (1.0 - normalized_distances) ** exponent
    brightness_factor = np.clip(brightness_factor, 0.0, 1.0) # Ensure factor is within [0, 1]

    # Scale the factor by the overall intensity
    # This factor will range from 'intensity' at the center to 0.0 at the farthest point.
    scaled_brightness_factor = brightness_factor * intensity

    # Convert image to float32 for accurate calculations (to avoid overflow with uint8)
    img_float = image.astype(np.float32)

    # Apply the brightness effect.
    # We add 1.0 to the scaled_brightness_factor so that:
    # - At the center: img * (1.0 + intensity) -> image is brightened by `intensity` percentage.
    # - At the farthest point: img * (1.0 + 0.0) -> image remains at original brightness.
    # np.newaxis is used to broadcast the 2D brightness_factor to all 3 color channels.
    enhanced_img = img_float * (1.0 + scaled_brightness_factor[:, :, np.newaxis])

    # Clamp values to [0, 255] and convert back to uint8
    enhanced_img = np.clip(enhanced_img, 0, 255).astype(np.uint8)

    return enhanced_img

if __name__ == "__main__":
    print(f"[{REPO_NAME}] Starting project...")
    print(f"[{REPO_NAME}] Description: {DESCRIPTION}")

    # 1. Generate a synthetic image
    print(f"[{REPO_NAME}] Generating a {IMAGE_WIDTH}x{IMAGE_HEIGHT} synthetic image...")
    original_image = generate_synthetic_image(IMAGE_WIDTH, IMAGE_HEIGHT)
    
    # Save the original image for comparison
    cv2.imwrite(OUTPUT_ORIGINAL_FILENAME, original_image)
    print(f"[{REPO_NAME}] Original image saved as {OUTPUT_ORIGINAL_FILENAME}")

    # 2. Simulate a mouse click and apply the radial brightness effect
    print(f"[{REPO_NAME}] Simulating click at ({CLICK_POINT_X}, {CLICK_POINT_Y}) and applying radial brightness...")
    print(f"[{REPO_NAME}] Brightness intensity: {BRIGHTNESS_INTENSITY}, Falloff exponent: {BRIGHTNESS_EXPONENT}")
    
    # Validate click coordinates
    if not (0 <= CLICK_POINT_X < IMAGE_WIDTH and 0 <= CLICK_POINT_Y < IMAGE_HEIGHT):
        print(f"[{REPO_NAME}] WARNING: Click coordinates ({CLICK_POINT_X}, {CLICK_POINT_Y}) are outside image dimensions ({IMAGE_WIDTH}, {IMAGE_HEIGHT}).")
        print(f"[{REPO_NAME}] Setting click to image center for default operation.")
        CLICK_POINT_X = IMAGE_WIDTH // 2
        CLICK_POINT_Y = IMAGE_HEIGHT // 2
        
    processed_image = apply_radial_brightness(
        original_image,
        CLICK_POINT_X,
        CLICK_POINT_Y,
        BRIGHTNESS_INTENSITY,
        BRIGHTNESS_EXPONENT
    )

    # 3. Save the processed image
    cv2.imwrite(OUTPUT_PROCESSED_FILENAME, processed_image)
    print(f"[{REPO_NAME}] Processed image with radial brightness saved as {OUTPUT_PROCESSED_FILENAME}")
    print(f"[{REPO_NAME}] Project finished successfully.")