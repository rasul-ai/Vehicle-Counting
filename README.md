# 🚛 Truck Counting Pro - Professional Desktop Application

A professional desktop application for counting trucks in images using YOLO object detection with SAHI (Slicing Aided Hyper Inference). Features include real-time progress tracking, timestamp extraction, detailed logging, and Excel export.

## 📋 Overview

This application provides an advanced GUI interface to:
- Process images from multiple locations and dates
- Extract timestamps from image filenames automatically
- Track real-time processing progress with live statistics
- Generate detailed Excel reports with location, date, and time information
- Comprehensive logging for debugging and monitoring
- Model status verification on startup

---

## 🔧 Requirements

### System Requirements
- **Operating System:** Windows, Linux, or macOS
- **Python Version:** Python 3.9 or higher
- **RAM:** At least 8GB (recommended)
- **Processor:** CPU (GPU optional but recommended for faster processing)
- **Disk Space:** ~500MB for dependencies + model file size

### Python Dependencies

All required packages are listed in `requirements.txt`:

```txt
ultralytics
opencv-python-headless
pyinstaller
sahi
tensorboard
openpyxl
```

---

## 📦 Installation & Setup

### Step 1: Install Python

Ensure Python 3.9 or higher is installed on your system.

**Check Python version:**
```bash
python --version
```

If Python is not installed, download it from [python.org](https://www.python.org/downloads/)

### Step 2: Clone or Download the Project

Download all project files to a folder on your computer:

```
/your/project/folder/
├── app.py
├── app.spec
├── best.pt
├── requirements.txt
└── terminal.txt
```

### Step 3: Install Required Packages

Open a terminal/command prompt in the project folder and run:

```bash
pip install -r requirements.txt
```

**Note:** If you encounter any issues, install packages individually:

```bash
pip install ultralytics
pip install opencv-python-headless
pip install sahi
pip install pandas
pip install openpyxl
pip install pyinstaller
```

### Step 4: Verify Model File

Ensure the `best.pt` model file is in the same directory as `app.py`:

```
✅ /your/project/folder/app.py
✅ /your/project/folder/best.pt
```

---

## 🚀 How to Run the Application

### Running from Python Script

1. **Open Terminal/Command Prompt** in the project folder

2. **Run the application:**
   ```bash
   python app.py
   ```

3. **The GUI window will open** showing:
   - Model status (✅ Model Loaded or ❌ Model Not Loaded)
   - Input folder selection
   - Output folder selection
   - Progress bar and statistics

4. **Use the application:**
   - Click **"Browse"** under "Input Image Folder" → Select your main folder
   - Click **"Browse"** under "Output CSV Folder" → Select where to save results
   - Click **"🚀 Start Processing"** → Wait for completion
   - Check the output folder for `truck_counts.xlsx`

---

## 📁 Expected Folder Structure

The application expects a **3-level folder structure**:

```
truck_images/
├── dhaka/
│   ├── 2025-01-15/
│   │   ├── camera1_10.30.45.jpg
│   │   ├── camera1_11.15.20.jpg
│   │   └── camera1_14.45.30.jpg
│   └── 2025-01-16/
│       ├── camera1_09.20.15.jpg
│       └── camera1_15.30.45.jpg
├── chittagong/
│   ├── 2025-01-15/
│   │   ├── cam_08.15.30.jpg
│   │   └── cam_12.45.20.jpg
│   └── 2025-01-16/
│       ├── cam_10.30.15.jpg
│       └── cam_16.20.45.jpg
└── sylhet/
    └── 2025-01-15/
        ├── truck_07.30.00.jpg
        ├── truck_11.15.45.jpg
        └── truck_18.45.30.jpg
```

### Folder Structure Levels:

1. **Level 1 (Location/Standort):** Main input folder contains location subfolders
   - Examples: `dhaka`, `chittagong`, `sylhet`, `warehouse_1`, etc.

2. **Level 2 (Date/Datum):** Each location folder contains date subfolders
   - Examples: `2025-01-15`, `2025-01-16`, `Jan-15-2025`, etc.

3. **Level 3 (Images):** Each date folder contains image files with timestamps in filenames
   - Supported formats: `.jpg`, `.jpeg`, `.png`

---

## 🕐 Timestamp Format in Filenames

The application automatically extracts timestamps from image filenames. **Supported formats:**

| Format Pattern | Example Filename | Extracted Time |
|----------------|------------------|----------------|
| `_HH.MM.SS.`   | `camera_10.30.45.jpg` | `10:30` |
| `_HH:MM:SS.`   | `camera_10:30:45.jpg` | `10:30` |
| `_HH-MM-SS.`   | `camera_10-30-45.jpg` | `10:30` |
| `HH.MM.SS`     | `10.30.45_camera.jpg` | `10:30` |
| `HH:MM:SS`     | `10:30:45_camera.jpg` | `10:30` |
| `HH-MM-SS`     | `10-30-45_camera.jpg` | `10:30` |

**Note:** If no timestamp is found in the filename, the application uses `00:00` as default.

---

## 📊 Output Format

The application generates an **Excel file** (`truck_counts.xlsx`) with the following columns:

| Datum | Aufnahmezeitpunkt | Standort | Anzahl LKW |
|-------|-------------------|----------|------------|
| 2025-01-15 | 10:30 | dhaka | 12 |
| 2025-01-15 | 11:15 | dhaka | 8 |
| 2025-01-15 | 14:45 | dhaka | 15 |
| 2025-01-16 | 09:20 | dhaka | 10 |
| 2025-01-15 | 08:15 | chittagong | 7 |

### Column Descriptions:
- **Datum** - Date (extracted from folder name)
- **Aufnahmezeitpunkt** - Recording time (extracted from filename)
- **Standort** - Location (extracted from folder name)
- **Anzahl LKW** - Number of trucks detected in the image

---

## 📝 Logging

The application creates a detailed log file: **`truck_counter_debug.log`**

### Log Contents:
- Model loading status and available classes
- Image processing details (path, shape, resize info)
- Detection results for each image (class, confidence)
- Timestamp extraction information
- Error messages with full stack traces

### View Logs:

**Linux/Mac:**
```bash
# View entire log
cat truck_counter_debug.log

# View last 50 lines
tail -n 50 truck_counter_debug.log

# Follow log in real-time while processing
tail -f truck_counter_debug.log
```

**Windows:**
```cmd
# View entire log
type truck_counter_debug.log

# View last 50 lines (PowerShell)
Get-Content truck_counter_debug.log -Tail 50
```

---

## 🔨 Creating an Executable (.exe) File

You can package the application as a standalone executable using **PyInstaller**.

### Method 1: Using the Provided .spec File (Recommended)

The `app.spec` file is already configured for building the executable.

**Step 1: Update app.spec**

First, ensure `app.spec` points to the correct Python file. Open `app.spec` and verify line 32:

```python
a = Analysis(
    ['app.py'],  # Make sure this is 'app.py' not 'app-ui.py'
    ...
)
```

**Step 2: Build the Executable**

```bash
pyinstaller app.spec
```

**Step 3: Find Your Executable**

The executable will be created in the `dist/` folder:
- **Linux:** `dist/truck-counter` (no extension)
- **Windows:** `dist/truck-counter.exe`

**Step 4: Run the Executable**

**Linux:**
```bash
./dist/truck-counter
```

**Windows:**
```cmd
dist\truck-counter.exe
```

### Method 2: Using Command Line (Simple)

**For a windowed application (no console):**

```bash
pyinstaller --noconfirm --windowed --add-data="best.pt:." app.py
```

**For a single executable file:**

```bash
pyinstaller --noconfirm --onefile --windowed --add-data="best.pt:." app.py
```

**Note for Windows:** Use semicolon instead of colon:
```cmd
pyinstaller --noconfirm --onefile --windowed --add-data="best.pt;." app.py
```

### Understanding PyInstaller Options:

| Option | Description |
|--------|-------------|
| `--noconfirm` | Overwrite output directory without asking |
| `--onefile` | Create a single executable file (slower startup) |
| `--windowed` | No console window (GUI only) |
| `--add-data` | Include additional files (model file) |
| `--name` | Custom name for the executable |
| `--icon` | Add custom icon (`.ico` file) |

### Troubleshooting Executable Build:

**Issue: Model file not found in executable**

Solution: Ensure `best.pt` is in the same folder when building, and check `app.spec` includes:
```python
datas.append(('best.pt', '.'))
```

**Issue: Executable is too large**

Solution: Use `--onedir` instead of `--onefile` to create a folder with dependencies

**Issue: Antivirus blocks the executable**

Solution: Add the executable to your antivirus whitelist or use code signing

---

## ⚙️ Configuration & Customization

You can modify various parameters in `app.py` to customize behavior:

### 1. Detection Settings

```python
# Line 31-32: Class name and confidence threshold
TRUCK_CLASS_NAME = "truck"          # Change if your model uses different class name
CONF_THRESHOLD = 0.5                # Adjust detection confidence (0.0-1.0)
```

### 2. Model Configuration

```python
# Line 91-96: Model loading
detection_model_seg = AutoDetectionModel.from_pretrained(
    model_type="ultralytics",
    model_path=MODEL_PATH,
    confidence_threshold=CONF_THRESHOLD,
    device="cpu"                    # Change to 'cuda:0' for GPU acceleration
)
```

### 3. SAHI Slicing Parameters

```python
# Line 196-203: Sliced prediction settings
result = get_sliced_prediction(
    im,
    detection_model_seg,
    slice_height=640,               # Smaller = better for small objects
    slice_width=640,                # Smaller = better for small objects
    overlap_height_ratio=0.2,       # Higher = better boundary detection
    overlap_width_ratio=0.2,        # Higher = better boundary detection
    verbose=0
)
```

### 4. Image Resizing

```python
# Line 190-193: Resize large images
if im.shape[0] > 3000 or im.shape[1] > 3000:
    im = cv2.resize(im, (3000, 3000), interpolation=cv2.INTER_AREA)
```

### 5. Logging Level

```python
# Line 18-25: Logging configuration
logging.basicConfig(
    level=logging.DEBUG,            # Change to INFO, WARNING, or ERROR
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("truck_counter_debug.log")
    ]
)
```

---

## 🐛 Troubleshooting

### ❌ Model Not Loaded

**Symptom:** Application shows "❌ Model Not Loaded" at startup

**Solutions:**
1. Verify `best.pt` exists in the same directory as `app.py`
2. Check the model file is not corrupted (should be ~119 MB)
3. Review `truck_counter_debug.log` for detailed error messages
4. Ensure you have enough disk space and RAM

### ⚠️ No Images Found

**Symptom:** Warning message "No image files found in selected folder structure"

**Solutions:**
1. Verify folder structure: `input_folder/location/date/images`
2. Ensure image files have extensions: `.jpg`, `.jpeg`, or `.png`
3. Check that you selected the **top-level folder** (not a subfolder)
4. Review the log file to see what folders were scanned

### 🔍 Truck Class Not Found

**Symptom:** Warning in logs: "Truck class 'truck' not found in model classes!"

**Solutions:**
1. Check the log file to see available classes in your model
2. Update `TRUCK_CLASS_NAME` in `app.py` (line 31) to match your model's class name
3. Retrain your model if the truck class is missing

### ⏱️ Timestamp Not Extracted

**Symptom:** All timestamps show as `00:00` in the output Excel file

**Solutions:**
1. Rename image files to include timestamps in supported formats (e.g., `image_10.30.45.jpg`)
2. Check `truck_counter_debug.log` for timestamp extraction warnings
3. Modify the `extract_timestamp()` function (lines 114-136) to support your custom filename format

### 🐌 Slow Processing

**Solutions:**

**1. Use GPU acceleration:**
```python
# Change line 95 in app.py
device="cuda:0"  # Instead of "cpu"
```

**2. Reduce image size:**
```python
# Change line 192 in app.py
if im.shape[0] > 2000 or im.shape[1] > 2000:  # Instead of 3000
    im = cv2.resize(im, (2000, 2000), interpolation=cv2.INTER_AREA)
```

**3. Increase slice size:**
```python
# Change lines 199-200 in app.py
slice_height=800,  # Instead of 640
slice_width=800,   # Instead of 640
```

**4. Reduce overlap:**
```python
# Change lines 201-202 in app.py
overlap_height_ratio=0.1,  # Instead of 0.2
overlap_width_ratio=0.1,   # Instead of 0.2
```

### 💾 Excel Export Error

**Symptom:** Error message "Failed to save CSV" or Excel file not created

**Solutions:**
1. Install openpyxl: `pip install openpyxl`
2. Ensure the output folder has write permissions
3. Close any existing `truck_counts.xlsx` file before processing
4. Check disk space availability

### 🖥️ GUI Not Appearing

**Symptom:** Application runs but no window appears

**Solutions:**
1. Check if tkinter is installed: `python -m tkinter`
2. On Linux, install tkinter: `sudo apt-get install python3-tk`
3. Try running without `--windowed` flag when building executable

---

## 🎯 Performance Optimization Tips

### For Better Accuracy:
- ✅ Use higher confidence threshold (0.6-0.7) to reduce false positives
- ✅ Use smaller slice sizes (512x512 or 640x640) for detecting small trucks
- ✅ Increase overlap ratios (0.3-0.4) for better detection at slice boundaries
- ✅ Ensure good image quality and lighting

### For Faster Processing:
- ⚡ Use GPU if available (`device="cuda:0"`)
- ⚡ Use larger slice sizes (800x800 or 1024x1024)
- ⚡ Reduce overlap ratios (0.1-0.15)
- ⚡ Reduce image resize threshold
- ⚡ Change logging level to `INFO` or `WARNING`

### For Large Datasets:
- 📊 Monitor memory usage with `htop` (Linux) or Task Manager (Windows)
- 📊 Process in smaller batches if running out of memory
- 📊 Consider using a more powerful machine or cloud GPU
- 📊 Close other applications to free up RAM

---

## 📄 File Descriptions

| File | Description |
|------|-------------|
| `app.py` | Main application script with GUI and processing logic |
| `app.spec` | PyInstaller configuration for building executable |
| `best.pt` | YOLO model file (trained weights) |
| `requirements.txt` | Python package dependencies |
| `truck_counter_debug.log` | Detailed log file (created at runtime) |
| `truck_counts.xlsx` | Output Excel file with results (created in output folder) |

---

## 🎓 Example Workflow

### 1. Prepare Your Data

Create a folder structure like this:

```
truck_data/
├── dhaka/
│   └── 2025-01-15/
│       ├── cam_10.30.00.jpg
│       └── cam_14.45.00.jpg
└── chittagong/
    └── 2025-01-15/
        └── cam_09.15.00.jpg
```

### 2. Run the Application

```bash
python app.py
```

### 3. Select Folders in GUI

- **Input Folder:** Browse and select `truck_data/`
- **Output Folder:** Browse and select `results/`

### 4. Start Processing

Click **"🚀 Start Processing"** and wait for completion

### 5. Check Results

- Open `results/truck_counts.xlsx` in Excel
- Review `truck_counter_debug.log` for processing details

---

## 🔒 License

This application uses:
- **Ultralytics YOLO** - AGPL-3.0 License
- **SAHI** - MIT License
- **OpenCV** - Apache 2.0 License

---

## 🤝 Support & Troubleshooting Checklist

Before asking for help, please verify:

- ✅ Python 3.8+ is installed
- ✅ All packages from `requirements.txt` are installed
- ✅ `best.pt` model file exists in the same folder as `app.py`
- ✅ Folder structure matches the expected 3-level format
- ✅ Image files have supported extensions (`.jpg`, `.jpeg`, `.png`)
- ✅ You have reviewed `truck_counter_debug.log` for error messages
- ✅ You have enough disk space and RAM
- ✅ Model status shows "✅ Model Loaded" in the GUI

---

## 📞 Quick Reference Commands

### Installation
```bash
pip install -r requirements.txt
```

### Run Application
```bash
python app.py
```

### Build Executable (Linux/Mac)
```bash
pyinstaller --noconfirm --windowed --add-data="best.pt:." app.py
```

### Build Executable (Windows)
```cmd
pyinstaller --noconfirm --windowed --add-data="best.pt;." app.py
```

### Run Executable (Linux)
```bash
./dist/app/app
```

### Run Executable (Windows)
```cmd
dist\app\app.exe
```

### View Logs (Linux/Mac)
```bash
tail -f truck_counter_debug.log
```

---

## 🎉 Features Summary

- ✅ **Professional GUI** with modern design
- ✅ **Real-time Progress Tracking** with statistics
- ✅ **Automatic Timestamp Extraction** from filenames
- ✅ **Multi-location Support** with 3-level folder structure
- ✅ **Excel Export** with detailed information
- ✅ **Comprehensive Logging** for debugging
- ✅ **Model Status Verification** on startup
- ✅ **SAHI Integration** for improved small object detection
- ✅ **Threaded Processing** to keep GUI responsive
- ✅ **Cross-platform Support** (Windows, Linux, macOS)
- ✅ **Executable Build Support** with PyInstaller
