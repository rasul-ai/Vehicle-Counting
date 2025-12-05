import logging
import os
import re
import sys
import threading
import time
from collections import Counter
from tkinter import Frame, IntVar, StringVar, Tk, filedialog, messagebox, ttk

import cv2
import pandas as pd
from sahi import AutoDetectionModel
from sahi.predict import get_sliced_prediction
from sahi.utils.cv import read_image
from ultralytics import YOLO

# Set up logging with more verbose output
logging.basicConfig(
    level=logging.DEBUG,  # Changed to DEBUG for more info
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("truck_counter_debug.log"),
    ],
)
logger = logging.getLogger(__name__)

# -------------------------
# CONFIG
# -------------------------
TRUCK_CLASS_NAME = "truck"  # Update if different in best.pt
CONF_THRESHOLD = 0.5  # Lowered for better detection


# Handle model path for PyInstaller
def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    if hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS
        logger.info(f"Running from PyInstaller, _MEIPASS: {base_path}")
    else:
        base_path = os.path.abspath(".")
        logger.info(f"Running from source, base path: {base_path}")

    full_path = os.path.join(base_path, relative_path)
    logger.info(f"Resource path for '{relative_path}': {full_path}")
    return full_path


# -------------------------
# Load SAHI Detection Model
# -------------------------
def load_model():
    """Load the YOLO model with comprehensive error handling"""
    try:
        # -------- Model Loading --------
        MODEL_PATH = resource_path("best.pt")  # Your YOLO model file
        logger.info(f"Attempting to load model from: {MODEL_PATH}")

        if not os.path.exists(MODEL_PATH):
            logger.error(f"Model file not found: {MODEL_PATH}")
            # List available files in the directory
            if hasattr(sys, "_MEIPASS"):
                logger.info(f"Files in _MEIPASS: {os.listdir(sys._MEIPASS)}")
            else:
                logger.info(f"Files in current directory: {os.listdir('.')}")
            raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")

        logger.info(f"Model file exists, size: {os.path.getsize(MODEL_PATH)} bytes")

        # Check model classes
        logger.info("Loading YOLO model...")
        yolo_model = YOLO(MODEL_PATH)
        logger.info(f"YOLO model loaded successfully")
        logger.info(f"Model classes: {yolo_model.names}")

        # Check if truck class exists
        truck_class_id = None
        for class_id, class_name in yolo_model.names.items():
            logger.info(f"Class {class_id}: {class_name}")
            if class_name.lower() == TRUCK_CLASS_NAME.lower():
                truck_class_id = class_id
                break

        if truck_class_id is None:
            logger.warning(
                f"Truck class '{TRUCK_CLASS_NAME}' not found in model classes!"
            )
            logger.warning("Available classes: " + ", ".join(yolo_model.names.values()))
        else:
            logger.info(f"Found truck class at ID: {truck_class_id}")

        # Load SAHI model
        logger.info("Loading SAHI AutoDetectionModel...")
        detection_model_seg = AutoDetectionModel.from_pretrained(
            model_type="ultralytics",
            model_path=MODEL_PATH,
            confidence_threshold=CONF_THRESHOLD,
            device="cpu",  # change to 'cuda:0' for GPU
        )

        logger.info("SAHI model loaded successfully")
        return detection_model_seg, yolo_model

    except Exception as e:
        logger.error(f"Failed to load model: {str(e)}", exc_info=True)
        raise


# Load models at startup
try:
    detection_model_seg, yolo_model = load_model()
    logger.info("Models loaded successfully at startup")
except Exception as e:
    logger.error(f"Failed to load models at startup: {e}")
    detection_model_seg = None
    yolo_model = None


def extract_timestamp(file_name):
    """Extract timestamp (HH:MM) from file name."""
    # Look for timestamp pattern in various formats
    patterns = [
        r"_(\d{2})\.(\d{2})\.(\d{2})\.",  # _HH.MM.SS.
        r"_(\d{2}):(\d{2}):(\d{2})\.",  # _HH:MM:SS.
        r"_(\d{2})-(\d{2})-(\d{2})\.",  # _HH-MM-SS.
        r"(\d{2})\.(\d{2})\.(\d{2})",  # HH.MM.SS anywhere
        r"(\d{2}):(\d{2}):(\d{2})",  # HH:MM:SS anywhere
        r"(\d{2})-(\d{2})-(\d{2})",  # HH-MM-SS anywhere
    ]

    for pattern in patterns:
        match = re.search(pattern, file_name)
        if match:
            hour, minute = match.group(1), match.group(2)
            timestamp = f"{hour}:{minute}"
            logger.info(
                f"Extracted timestamp '{timestamp}' from '{file_name}' using pattern {pattern}"
            )
            return timestamp

    # If no timestamp found, use default
    logger.warning(
        f"Could not extract timestamp from '{file_name}', using default '00:00'"
    )
    return "00:00"


def count_trucks(
    input_folder, output_folder, progress_var, status_var, progress_bar, stats_var
):
    """Count trucks with enhanced debugging"""
    if detection_model_seg is None:
        logger.error("Detection model not loaded!")
        messagebox.showerror(
            "Error", "Detection model not loaded! Check the logs.", parent=app
        )
        return

    results_data = []

    # Collect all image paths - expecting date folders directly in input folder
    all_images = []

    logger.info(f"Scanning input folder: {input_folder}")
    logger.info(f"Contents of input folder: {os.listdir(input_folder)}")

    # Collect all image paths
    all_images = []
    for standort in os.listdir(input_folder):
        standort_path = os.path.join(input_folder, standort)
        if os.path.isdir(standort_path):
            for datum in os.listdir(standort_path):
                datum_path = os.path.join(standort_path, datum)
                if os.path.isdir(datum_path):
                    for file in os.listdir(datum_path):
                        if file.lower().endswith((".jpg", ".jpeg", ".png")):
                            all_images.append(
                                (standort, datum, os.path.join(datum_path, file))
                            )

    logger.info(f"Total images found: {len(all_images)}")

    total_files = len(all_images)
    if total_files == 0:
        logger.warning("No image files found!")
        messagebox.showwarning(
            "No Images",
            f"No image files found in selected folder structure.\n"
            f"Expected structure: input_folder/date/images\n"
            f"Please check your folder structure.",
            parent=app,
        )
        return

    processed_files = 0
    start_time = time.time()
    total_detections = 0

    status_var.set(f"Processing: {processed_files}/{total_files} images")
    # Count trucks per file
    for standort, datum, img_path in all_images:
        try:
            logger.info(f"Processing image: {img_path}")
            im = read_image(img_path)
            logger.info(f"Image shape: {im.shape}")

            if im.shape[0] > 3000 or im.shape[1] > 3000:
                logger.info("Resizing large image...")
                im = cv2.resize(im, (3000, 3000), interpolation=cv2.INTER_AREA)
                logger.info(f"Resized image shape: {im.shape}")

            logger.info("Running SAHI prediction...")
            result = get_sliced_prediction(
                im,
                detection_model_seg,
                slice_height=640,
                slice_width=640,
                overlap_height_ratio=0.2,
                overlap_width_ratio=0.2,
                verbose=0,
            )

            logger.info(
                f"SAHI prediction completed, found {len(result.object_prediction_list)} objects"
            )

            # Log all detections
            for i, pred in enumerate(result.object_prediction_list):
                logger.debug(
                    f"Detection {i}: class={pred.category.name}, confidence={pred.score.value:.3f}"
                )

            class_counts = Counter(
                pred.category.name for pred in result.object_prediction_list
            )
            truck_count = class_counts.get(TRUCK_CLASS_NAME, 0)
            total_detections += len(result.object_prediction_list)

            logger.info(f"Class counts: {dict(class_counts)}")
            logger.info(f"Truck count: {truck_count}")

            # Extract timestamp from filename, location is fixed as "dhaka"
            file_name = os.path.basename(img_path)
            aufnahmezeitpunkt = extract_timestamp(file_name)
            # standort = "dhaka"  # Fixed location

            logger.info(
                f"location: {standort}, Timestamp from filename: {aufnahmezeitpunkt}"
            )

            # Store results
            results_data.append(
                {
                    "Datum": datum,
                    "Aufnahmezeitpunkt": aufnahmezeitpunkt,
                    "Standort": standort,
                    "Anzahl LKW": truck_count,
                }
            )

        except Exception as e:
            logger.error(f"Error processing {img_path}: {e}", exc_info=True)

        # Update progress
        processed_files += 1
        progress_var.set(int((processed_files / total_files) * 100))
        status_var.set(f"Processing: {processed_files}/{total_files} images")
        stats_var.set(
            f"Files: {processed_files} | Current File truck: {truck_count} | Total Trucks: {sum(d['Anzahl LKW'] for d in results_data)}"
        )
        progress_bar.update_idletasks()

    # Save results
    try:
        df = pd.DataFrame(results_data)
        output_csv = os.path.join(output_folder, "truck_counts.csv")
        df.to_csv(output_csv, index=False)
        elapsed = time.time() - start_time
        total_trucks = sum(d["Anzahl LKW"] for d in results_data)

        logger.info(
            f"Processing completed: {total_files} files, {total_trucks} trucks, {total_detections} total detections"
        )
        messagebox.showinfo(
            "Completed",
            f"Truck counts saved to:\n{output_csv}\n"
            f"Time taken: {elapsed:.2f}s\n"
            f"Truck counts: {total_trucks}",
            parent=app,
        )
        status_var.set("✅ Processing Complete! CSV generated.")
        stats_var.set(f"Total Files: {total_files} | Total Trucks: {total_trucks}")
        progress_var.set(100)
    except Exception as e:
        logger.error(f"Error saving CSV: {e}", exc_info=True)
        messagebox.showerror("Error", f"Failed to save CSV: {str(e)}", parent=app)


def select_input_folder(input_var):
    folder_selected = filedialog.askdirectory()
    if folder_selected:
        input_var.set(folder_selected)


def select_output_folder(output_var):
    folder_selected = filedialog.askdirectory()
    if folder_selected:
        output_var.set(folder_selected)


def start_processing(
    input_var, output_var, progress_var, status_var, progress_bar, stats_var
):
    input_folder = input_var.get()
    output_folder = output_var.get()

    if not input_folder:
        messagebox.showerror(
            "Error", "Please select an input image folder.", parent=app
        )
        return
    if not output_folder:
        messagebox.showerror("Error", "Please select an output folder.", parent=app)
        return

    status_var.set("Running truck counting...")
    stats_var.set("Starting processing...")
    progress_var.set(0)
    threading.Thread(
        target=lambda: count_trucks(
            input_folder,
            output_folder,
            progress_var,
            status_var,
            progress_bar,
            stats_var,
        )
    ).start()


# -------------------------
# GUI Setup
# -------------------------
app = Tk()
app.title("🚛 Truck Counting Pro")
app.geometry("1024x800")
app.resizable(False, False)
app.configure(bg="#f0f2f5")

# Apply modern theme
style = ttk.Style(app)
style.theme_use("clam")
style.configure("TButton", font=("Arial", 12), padding=8, background="#1890ff")
style.configure("TLabel", font=("Arial", 12), background="#f0f2f5")
style.configure(
    "TProgressbar", thickness=20, troughcolor="#d9e1e8", background="#1890ff"
)

# Variables
input_folder_var = StringVar()
output_folder_var = StringVar()
status_var = StringVar(value="Ready to start")
stats_var = StringVar(value="Waiting for input")
progress_var = IntVar()

# Header Frame
header_frame = Frame(app, bg="#1890ff", pady=20)
header_frame.pack(fill="x")
ttk.Label(
    header_frame,
    text="🚛 Truck Counting Pro",
    font=("Arial", 24, "bold"),
    foreground="white",
    background="#1890ff",
).pack()

# Main Content Frame
content_frame = Frame(app, bg="#f0f2f5")
content_frame.pack(expand=True)

# Model status frame
model_frame = Frame(content_frame, bg="#f0f2f5")
model_frame.pack(pady=10, padx=100)
model_status = (
    "✅ Model Loaded" if detection_model_seg is not None else "❌ Model Not Loaded"
)
ttk.Label(
    model_frame, text=f"Model Status: {model_status}", font=("Arial", 12, "bold")
).pack()

# Input Folder Frame
input_frame = Frame(content_frame, bg="#f0f2f5")
input_frame.pack(pady=10, padx=100)
ttk.Label(input_frame, text="📥 Input Image Folder:", font=("Arial", 12, "bold")).pack()
input_entry = ttk.Entry(
    input_frame, textvariable=input_folder_var, width=50, font=("Arial", 11)
)
input_entry.pack(pady=5)
ttk.Button(
    input_frame, text="Browse", command=lambda: select_input_folder(input_folder_var)
).pack()

# Output Folder Frame
output_frame = Frame(content_frame, bg="#f0f2f5")
output_frame.pack(pady=10, padx=100)
ttk.Label(output_frame, text="📤 Output CSV Folder:", font=("Arial", 12, "bold")).pack()
output_entry = ttk.Entry(
    output_frame, textvariable=output_folder_var, width=50, font=("Arial", 11)
)
output_entry.pack(pady=5)
ttk.Button(
    output_frame, text="Browse", command=lambda: select_output_folder(output_folder_var)
).pack()

# Status Frame
status_frame = Frame(content_frame, bg="#f0f2f5")
status_frame.pack(pady=10, padx=100)
ttk.Label(status_frame, text="Status:", font=("Arial", 12, "bold")).pack()
ttk.Label(status_frame, textvariable=status_var, font=("Arial", 12)).pack()

# Stats Frame
stats_frame = Frame(content_frame, bg="#f0f2f5")
stats_frame.pack(pady=10, padx=100)
ttk.Label(stats_frame, text="Statistics:", font=("Arial", 12, "bold")).pack()
ttk.Label(stats_frame, textvariable=stats_var, font=("Arial", 12)).pack()

# Progress Bar
progress_bar = ttk.Progressbar(
    content_frame,
    orient="horizontal",
    length=600,
    mode="determinate",
    variable=progress_var,
)
progress_bar.pack(pady=20)

# Action Buttons Frame
button_frame = Frame(content_frame, bg="#f0f2f5")
button_frame.pack(pady=10, padx=100)
start_btn = ttk.Button(
    button_frame,
    text="🚀 Start Processing",
    command=lambda: start_processing(
        input_var=input_folder_var,
        output_var=output_folder_var,
        progress_var=progress_var,
        status_var=status_var,
        progress_bar=progress_bar,
        stats_var=stats_var,
    ),
)
start_btn.pack(ipadx=20, ipady=10)

# Footer Frame
footer_frame = Frame(app, bg="#f0f2f5")
footer_frame.pack(side="bottom", fill="x", pady=10)
ttk.Label(
    footer_frame,
    text="2025 Truck Counting Pro",
    font=("Arial", 10, "italic"),
    foreground="#555555",
).pack()

# Display model info on startup
if yolo_model is not None:
    logger.info("Available model classes at startup:")
    for class_id, class_name in yolo_model.names.items():
        logger.info(f"  {class_id}: {class_name}")

app.mainloop()
