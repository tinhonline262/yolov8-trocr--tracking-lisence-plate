import sys
import cv2
import numpy as np
# import pytesseract
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QTextEdit, 
                             QFileDialog, QTableWidget, QTableWidgetItem,
                             QTabWidget, QGroupBox, QLineEdit, QMessageBox,
                             QSplitter, QFrame, QProgressBar)
from PyQt5.QtCore import Qt, QTimer, QThread, pyqtSignal, QDateTime
from PyQt5.QtGui import QPixmap, QImage, QFont, QPalette, QColor
from ultralytics import YOLO
import sqlite3
from datetime import datetime
import os
import re
from PIL import Image
from transformers import TrOCRProcessor, VisionEncoderDecoderModel, VisionEncoderDecoderConfig
import torch
import time

class DatabaseManager:
    def __init__(self):
        self.db_name = "parking_management.db"
        self.init_database()
    
    def init_database(self):
        """Initialize database with enhanced structure"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Create table if it doesn't exist
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vehicles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                license_plate TEXT UNIQUE,
                entry_time TEXT,
                exit_time TEXT,
                status TEXT DEFAULT 'IN',
                image_path TEXT,
                confidence_score REAL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Check if confidence_score column exists and add it if not
        cursor.execute("PRAGMA table_info(vehicles)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'confidence_score' not in columns:
            print("Adding confidence_score column to existing database...")
            cursor.execute('ALTER TABLE vehicles ADD COLUMN confidence_score REAL')
        
        if 'created_at' not in columns:
            print("Adding created_at column to existing database...")
            cursor.execute('ALTER TABLE vehicles ADD COLUMN created_at TEXT DEFAULT CURRENT_TIMESTAMP')
        
        conn.commit()
        conn.close()
    
    def add_vehicle(self, license_plate, image_path=None, confidence=None):
        """Add vehicle to parking"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            entry_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            cursor.execute('''
                INSERT OR REPLACE INTO vehicles 
                (license_plate, entry_time, status, image_path, confidence_score)
                VALUES (?, ?, 'IN', ?, ?)
            ''', (license_plate, entry_time, image_path, confidence))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error adding vehicle: {e}")
            return False
    
    def exit_vehicle(self, license_plate):
        """Vehicle exit from parking"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            exit_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            cursor.execute('''
                UPDATE vehicles 
                SET exit_time = ?, status = 'OUT'
                WHERE license_plate = ? AND status = 'IN'
            ''', (exit_time, license_plate))
            
            conn.commit()
            affected = cursor.rowcount
            conn.close()
            return affected > 0
        except Exception as e:
            print(f"Error vehicle exit: {e}")
            return False
    
    def get_all_vehicles(self):
        """Get all vehicles history"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Check if confidence_score column exists
        cursor.execute("PRAGMA table_info(vehicles)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'confidence_score' in columns:
            cursor.execute('''
                SELECT license_plate, entry_time, exit_time, status, confidence_score 
                FROM vehicles 
                ORDER BY entry_time DESC
            ''')
        else:
            cursor.execute('''
                SELECT license_plate, entry_time, exit_time, status, NULL as confidence_score 
                FROM vehicles 
                ORDER BY entry_time DESC
            ''')
        
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_current_vehicles(self):
        """Get vehicles currently in parking"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Check if confidence_score column exists
        cursor.execute("PRAGMA table_info(vehicles)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'confidence_score' in columns:
            cursor.execute('''
                SELECT license_plate, entry_time, confidence_score 
                FROM vehicles 
                WHERE status = 'IN'
                ORDER BY entry_time DESC
            ''')
        else:
            cursor.execute('''
                SELECT license_plate, entry_time, NULL as confidence_score 
                FROM vehicles 
                WHERE status = 'IN'
                ORDER BY entry_time DESC
            ''')
        
        results = cursor.fetchall()
        conn.close()
        return results

class EnhancedLicensePlateDetector(QThread):
    result_ready = pyqtSignal(str, np.ndarray, float)  # Added confidence score
    progress_update = pyqtSignal(int)
    
    def __init__(self):
        super().__init__()
        self.model = None
        self.image_path = None
        self.processor = TrOCRProcessor.from_pretrained("microsoft/trocr-small-handwritten", use_fast=False)
        
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model_config = VisionEncoderDecoderConfig.from_pretrained("checkpoint-6060")
        self.model_ocr = VisionEncoderDecoderModel.from_pretrained("checkpoint-6060", config= self.model_config)
        self.model_ocr.to(self.device)
        self.load_model()
        
    
    def load_model(self):
        """Load YOLOv8 model with error handling"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            model_path = os.path.join(current_dir, "best3.pt")

            if os.path.exists(model_path):
                self.model = YOLO(model_path)
                print("✅ YOLOv8 model loaded successfully!")
            else:
                print("❌ Model file 'best.pt' not found")
                
            
            quantized_model = torch.quantization.quantize_dynamic(
                self.model_ocr, {torch.nn.Linear}, dtype=torch.qint8
            )
            if self.model_ocr is None:
                print("⚠️ Model chưa load thành công, không thể generate OCR")
            print("✅ TrOCR model loaded successfully!")
            
        except Exception as e:
            print(f"⚠️ Error loading model: {e}")
    
    def set_image(self, image_path):
        self.image_path = image_path
        
    # Chỉnh lại góc nghiêng của ảnh (nếu ảnh bị xoay lệch)
    def correct_skew(self, image):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        lines = cv2.HoughLines(edges, 1, np.pi / 180, 100)

        angles = []
        if lines is not None:
            for line in lines:
                for rho, theta in line:
                    angle = (theta * 180 / np.pi) - 90
                    if -45 < angle < 45:
                        angles.append(angle)
        if angles:
            average_angle = np.mean(angles)
            h, w = image.shape[:2]
            M = cv2.getRotationMatrix2D((w // 2, h // 2), average_angle, 1.0)
            image = cv2.warpAffine(image, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return image


    def apply_clahe(self, image):
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l_clahe = clahe.apply(l)
        lab_clahe = cv2.merge((l_clahe, a, b))
        result = cv2.cvtColor(lab_clahe, cv2.COLOR_LAB2BGR)
        return result


    def super_resolution_upscale(self, image, scale=3):
        return cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)


    def preprocess_license_plate(self, image):
        if image is None or image.size == 0:
            raise ValueError("Ảnh biển số trống hoặc None")
        image = self.super_resolution_upscale(image)
        image = self.correct_skew(image)
        image = self.apply_clahe(image)
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return image
    
    def run(self):
        if not self.model or not self.image_path:
            self.result_ready.emit("Model not loaded or no image", np.array([]), 0.0)
            return
        
        try:
            self.progress_update.emit(20)
            
            # Load and convert image
            image = cv2.imread(self.image_path)
            if image is None:
                self.result_ready.emit("Cannot load image", np.array([]), 0.0)
                return
            
            
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            self.progress_update.emit(40)
            
            # Detect license plates
            results = self.model.predict(self.image_path)  # Set confidence threshold
            self.progress_update.emit(70)
            
            best_plate = None
            best_confidence = 0.0
            best_text = None
            
            for result in results:
                if result.boxes is not None:
                    for box in result.boxes:
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        confidence = float(box.conf[0])
                        
                        if confidence > best_confidence:
                            # Crop license plate region
                            plate_img = image_rgb[y1:y2, x1:x2]
                            
                            if plate_img.size > 0:
                                # Enhanced OCR processing
                                start_time = time.time()
                                license_text = self.enhanced_ocr(plate_img)
                                end_time = time.time()

                                elapsed = (end_time - start_time) * 1000  # ms
                                print(f"OCR time: {elapsed:.2f} ms, result: {license_text}")
                                if license_text:
                                    best_plate = plate_img
                                    best_confidence = confidence
                                    best_text = license_text
                                    
                                    # Draw bounding box on original image
                                    cv2.rectangle(image_rgb, (x1, y1), (x2, y2), (0, 255, 0), 3)
                                    cv2.putText(image_rgb, f"{license_text} ({confidence:.2f})", 
                                              (x1, y1-15), cv2.FONT_HERSHEY_SIMPLEX, 
                                              0.8, (0, 255, 0), 2)
            
            self.progress_update.emit(100)
            
            # Emit result
            if best_text:
                self.result_ready.emit(best_text, image_rgb, best_confidence)
            else:
                self.result_ready.emit("No license plate detected", image_rgb, 0.0)
                
        except Exception as e:
            print(f"Detection error: {e}")
            self.result_ready.emit(f"Error: {str(e)}", np.array([]), 0.0)

    def enhanced_ocr(self, plate_img):
        """OCR cho biển số xe bằng TrOCR fine-tuned"""
        try:
            # Nếu ảnh là numpy (cv2), chuyển sang PIL để đưa vào processor
            if isinstance(plate_img, np.ndarray):
                # Convert BGR (cv2) -> RGB (PIL)
                plate_img = cv2.cvtColor(plate_img, cv2.COLOR_BGR2RGB)
                plate_img = Image.fromarray(plate_img)

            # Resize nhỏ để tăng tốc, giữ tỉ lệ
            plate_img = plate_img.resize((384, 384))

            # Tiền xử lý
            pixel_values = self.processor(plate_img, return_tensors="pt").pixel_values.to(self.device)

            # OCR với TrOCR
            with torch.inference_mode():
                generated_ids = self.model_ocr.generate(
                    pixel_values, 
                    num_beams=1,       # greedy search cho nhanh
                    max_length=20      # biển số VN thường ngắn
                )
            generated_text = self.processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
            
            return generated_text.strip()

        except Exception as e:
            print(f"OCR error: {e}")
            return None


class ParkingManagementApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.detector = EnhancedLicensePlateDetector()
        self.detector.result_ready.connect(self.on_detection_result)
        self.detector.progress_update.connect(self.update_progress)
        
        self.current_license_plate = None
        self.current_confidence = 0.0
        
        self.init_ui()
        self.refresh_vehicle_list()
    
    def init_ui(self):
        """Initialize enhanced UI"""
        self.setWindowTitle("Enhanced Parking Management System")
        self.setGeometry(100, 100, 1400, 900)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout()
        central_widget.setLayout(main_layout)
        
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        # Left panel - Detection
        left_panel = self.create_detection_panel()
        splitter.addWidget(left_panel)
        
        # Right panel - Management
        right_panel = self.create_management_panel()
        splitter.addWidget(right_panel)
        
        splitter.setSizes([700, 700])
        
        self.apply_modern_style()
    
    def apply_modern_style(self):
        """Apply modern styling"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #555555;
                border-radius: 8px;
                margin-top: 1ex;
                padding-top: 10px;
                background-color: #3c3c3c;
                color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #4CAF50;
            }
            QPushButton {
                background-color: #4CAF50;
                border: none;
                color: white;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton:disabled {
                background-color: #666666;
                color: #999999;
            }
            QTextEdit {
                background-color: #404040;
                border: 1px solid #555555;
                border-radius: 4px;
                color: #ffffff;
                padding: 8px;
            }
            QTableWidget {
                background-color: #404040;
                gridline-color: #555555;
                color: #ffffff;
                border: 1px solid #555555;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QTableWidget::item:selected {
                background-color: #4CAF50;
            }
            QLabel {
                color: #ffffff;
            }
            QTabWidget::pane {
                border: 1px solid #555555;
                background-color: #3c3c3c;
            }
            QTabBar::tab {
                background-color: #2b2b2b;
                color: #ffffff;
                padding: 8px 16px;
                margin: 2px;
            }
            QTabBar::tab:selected {
                background-color: #4CAF50;
            }
            QProgressBar {
                border: 1px solid #555555;
                border-radius: 4px;
                text-align: center;
                background-color: #404040;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 3px;
            }
        """)
    
    def create_detection_panel(self):
        """Create enhanced detection panel"""
        panel = QFrame()
        layout = QVBoxLayout()
        panel.setLayout(layout)
        
        # Image processing group
        image_group = QGroupBox("License Plate Detection")
        image_layout = QVBoxLayout()
        image_group.setLayout(image_layout)
        
        # Load image button
        self.load_btn = QPushButton("📁 Select Vehicle Image")
        self.load_btn.clicked.connect(self.load_image)
        image_layout.addWidget(self.load_btn)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        image_layout.addWidget(self.progress_bar)
        
        # Image display
        self.image_label = QLabel("No image loaded")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setMinimumSize(500, 400)
        self.image_label.setStyleSheet("""
            border: 2px dashed #555555; 
            background-color: #404040;
            border-radius: 8px;
        """)
        image_layout.addWidget(self.image_label)
        
        # Detection button
        self.detect_btn = QPushButton("🔍 Detect License Plate")
        self.detect_btn.clicked.connect(self.detect_license_plate)
        self.detect_btn.setEnabled(False)
        image_layout.addWidget(self.detect_btn)
        
        layout.addWidget(image_group)
        
        # Results group
        result_group = QGroupBox("Detection Results")
        result_layout = QVBoxLayout()
        result_group.setLayout(result_layout)
        
        self.result_text = QTextEdit()
        self.result_text.setMaximumHeight(120)
        self.result_text.setPlaceholderText("Detection results will appear here...")
        result_layout.addWidget(self.result_text)
        
        # Action buttons
        button_layout = QHBoxLayout()
        
        self.entry_btn = QPushButton("🚗 Vehicle Entry")
        self.entry_btn.clicked.connect(self.vehicle_entry)
        self.entry_btn.setEnabled(False)
        button_layout.addWidget(self.entry_btn)
        
        self.exit_btn = QPushButton("🚪 Vehicle Exit")
        self.exit_btn.clicked.connect(self.vehicle_exit)
        self.exit_btn.setEnabled(False)
        button_layout.addWidget(self.exit_btn)
        
        result_layout.addLayout(button_layout)
        layout.addWidget(result_group)
        
        return panel
    
    def create_management_panel(self):
        """Create enhanced management panel"""
        panel = QFrame()
        layout = QVBoxLayout()
        panel.setLayout(layout)
        
        # Statistics
        stats_group = QGroupBox("Parking Statistics")
        stats_layout = QHBoxLayout()
        stats_group.setLayout(stats_layout)
        
        self.stats_label = QLabel("Vehicles in parking: 0")
        self.stats_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #4CAF50;")
        stats_layout.addWidget(self.stats_label)
        
        layout.addWidget(stats_group)
        
        # Tab widget
        tab_widget = QTabWidget()
        layout.addWidget(tab_widget)
        
        # Current vehicles tab
        current_tab = QWidget()
        current_layout = QVBoxLayout()
        current_tab.setLayout(current_layout)
        
        self.current_table = QTableWidget()
        self.current_table.setColumnCount(3)
        self.current_table.setHorizontalHeaderLabels(["License Plate", "Entry Time", "Confidence"])
        current_layout.addWidget(self.current_table)
        
        tab_widget.addTab(current_tab, "🅿️ Current Vehicles")
        
        # History tab
        history_tab = QWidget()
        history_layout = QVBoxLayout()
        history_tab.setLayout(history_layout)
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(5)
        self.history_table.setHorizontalHeaderLabels(["License Plate", "Entry", "Exit", "Status", "Confidence"])
        history_layout.addWidget(self.history_table)
        
        tab_widget.addTab(history_tab, "📝 History")
        
        # Refresh button
        refresh_btn = QPushButton("🔄 Refresh Data")
        refresh_btn.clicked.connect(self.refresh_vehicle_list)
        layout.addWidget(refresh_btn)
        
        return panel
    
    def load_image(self):
        """Load image with enhanced preview"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select vehicle image", "", 
            "Image files (*.jpg *.jpeg *.png *.bmp *.tiff)"
        )
        
        if file_path:
            self.current_image_path = file_path
            
            # Display image
            pixmap = QPixmap(file_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(500, 400, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.image_label.setPixmap(scaled_pixmap)
                
                self.detect_btn.setEnabled(True)
                self.result_text.clear()
                self.result_text.append(f"Image loaded: {os.path.basename(file_path)}")
            else:
                QMessageBox.warning(self, "Error", "Cannot load the selected image!")
    
    def detect_license_plate(self):
        """Detect license plate with progress indication"""
        if hasattr(self, 'current_image_path'):
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
            self.result_text.clear()
            self.result_text.append("🔄 Processing image...")
            
            self.detect_btn.setEnabled(False)
            self.detector.set_image(self.current_image_path)
            self.detector.start()
    
    def update_progress(self, value):
        """Update progress bar"""
        self.progress_bar.setValue(value)
        if value >= 100:
            self.progress_bar.setVisible(False)
    
    def on_detection_result(self, license_text, processed_image, confidence):
        """Handle detection results"""
        self.detect_btn.setEnabled(True)
        
        if "No license plate detected" in license_text or "Error" in license_text:
            self.result_text.clear()
            self.result_text.append(f"❌ {license_text}")
            self.entry_btn.setEnabled(False)
            self.exit_btn.setEnabled(False)
            return
        
        self.current_license_plate = license_text
        self.current_confidence = confidence
        
        # Update result display
        self.result_text.clear()
        self.result_text.append(f"✅ License Plate Detected: {license_text}")
        self.result_text.append(f"🎯 Confidence Score: {confidence:.2f}")
        
        # Display processed image
        if processed_image.size > 0:
            height, width, channel = processed_image.shape
            bytes_per_line = 3 * width
            q_image = QImage(processed_image.data, width, height, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(q_image)
            scaled_pixmap = pixmap.scaled(500, 400, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.image_label.setPixmap(scaled_pixmap)
        
        # Enable action buttons
        self.entry_btn.setEnabled(True)
        self.exit_btn.setEnabled(True)
    
    def vehicle_entry(self):
        """Handle vehicle entry"""
        if hasattr(self, 'current_license_plate') and self.current_license_plate:
            success = self.db.add_vehicle(
                self.current_license_plate, 
                getattr(self, 'current_image_path', None),
                self.current_confidence
            )
            if success:
                QMessageBox.information(
                    self, "Success", 
                    f"Vehicle {self.current_license_plate} entered parking!\nConfidence: {self.current_confidence:.2f}"
                )
                self.refresh_vehicle_list()
            else:
                QMessageBox.warning(self, "Error", "Failed to add vehicle to parking!")
    
    def vehicle_exit(self):
        """Handle vehicle exit"""
        if hasattr(self, 'current_license_plate') and self.current_license_plate:
            success = self.db.exit_vehicle(self.current_license_plate)
            if success:
                QMessageBox.information(
                    self, "Success", 
                    f"Vehicle {self.current_license_plate} exited parking!"
                )
                self.refresh_vehicle_list()
            else:
                QMessageBox.warning(
                    self, "Error", 
                    "Vehicle not found in parking or already exited!"
                )
    
    def refresh_vehicle_list(self):
        """Refresh vehicle lists with enhanced display"""
        # Update current vehicles
        current_vehicles = self.db.get_current_vehicles()
        self.current_table.setRowCount(len(current_vehicles))
        
        for i, (license_plate, entry_time, confidence) in enumerate(current_vehicles):
            self.current_table.setItem(i, 0, QTableWidgetItem(license_plate))
            self.current_table.setItem(i, 1, QTableWidgetItem(entry_time))
            conf_text = f"{confidence:.2f}" if confidence else "N/A"
            self.current_table.setItem(i, 2, QTableWidgetItem(conf_text))
        
        # Update history
        all_vehicles = self.db.get_all_vehicles()
        self.history_table.setRowCount(len(all_vehicles))
        
        for i, (license_plate, entry_time, exit_time, status, confidence) in enumerate(all_vehicles):
            self.history_table.setItem(i, 0, QTableWidgetItem(license_plate))
            self.history_table.setItem(i, 1, QTableWidgetItem(entry_time or ""))
            self.history_table.setItem(i, 2, QTableWidgetItem(exit_time or ""))
            self.history_table.setItem(i, 3, QTableWidgetItem(status))
            conf_text = f"{confidence:.2f}" if confidence else "N/A"
            self.history_table.setItem(i, 4, QTableWidgetItem(conf_text))
        
        # Auto resize columns
        self.current_table.resizeColumnsToContents()
        self.history_table.resizeColumnsToContents()
        
        # Update statistics
        self.stats_label.setText(f"Vehicles in parking: {len(current_vehicles)}")

def main():
    app = QApplication(sys.argv)
    
    # Check required libraries
    missing_libs = []
    try:
        import cv2
    except ImportError:
        missing_libs.append("opencv-python")
    
    # try:
    #     import pytesseract
    # except ImportError:
    #     missing_libs.append("pytesseract")
    
    try:
        from ultralytics import YOLO
    except ImportError:
        missing_libs.append("ultralytics")
    
    if missing_libs:
        QMessageBox.critical(
            None, "Missing Dependencies", 
            f"Missing required libraries: {', '.join(missing_libs)}\n\n" +
            "Please install them using:\n" +
            f"pip install {' '.join(missing_libs)}"
        )
        sys.exit(1)
    
    # Check Tesseract installation
    # try:
    #     pytesseract.get_tesseract_version()
    # except:
    #     QMessageBox.warning(
    #         None, "Tesseract Warning",
    #         "Tesseract OCR not found or not properly configured.\n" +
    #         "Please install Tesseract and ensure it's in your PATH."
    #     )
    
    window = ParkingManagementApp()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()