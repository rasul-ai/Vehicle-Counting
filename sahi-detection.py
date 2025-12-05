import time
from collections import Counter

import cv2
from IPython.display import Image
from sahi import AutoDetectionModel
from sahi.predict import get_sliced_prediction
from sahi.utils.cv import read_image

# Load the detection model
detection_model_seg = AutoDetectionModel.from_pretrained(
    model_type="ultralytics",
    model_path="best.pt",
    confidence_threshold=0.50,
    device="cpu",
    # or 'cuda:0' if GPU is available
)

# Read the original image
image_path = "/Storage/Rashed/test_data/16.07.2025/Streitkopf_14.07.25_19.10.01.png"
im = read_image(image_path)

# Resize the image to 3000x3000
im_resized = cv2.resize(im, (3000, 3000), interpolation=cv2.INTER_AREA)

# Measure inference time
start_time = time.time()

# Perform sliced prediction on the resized image
result = get_sliced_prediction(
    im_resized,
    detection_model_seg,
    slice_height=640,
    slice_width=640,
    overlap_height_ratio=0.2,
    overlap_width_ratio=0.2,
)

# Calculate inference time
inference_time = time.time() - start_time

# Count objects class-wise
class_counts = Counter(
    prediction.category.name for prediction in result.object_prediction_list
)

# Print class-wise counts
print("Class-wise object counts:")
for class_name, count in class_counts.items():
    print(f"{class_name}: {count}")

# Print inference time
print(f"\nInference time: {inference_time:.2f} seconds")

# Export the prediction visuals
result.export_visuals(
    export_dir="output_data/", hide_labels=True, hide_conf=True, rect_th=2
)

# Display the prediction visual
Image("output_data/prediction_visual.png")
