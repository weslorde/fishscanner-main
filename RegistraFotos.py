"""
Camera Photo Capture Application
Captures photos from camera with live preview and saves to photos folder
Controls:
  - SPACE: Capture photo
  - N: Delete oldest photo
  - ESC: Exit
"""

import cv2
import os
import numpy as np
from datetime import datetime
import time
import ctypes
from ctypes import windll, wintypes


class CameraCapture:
    def __init__(self, camera_id: int = 0, output_folder: str = './photos', width: int = 1920, height: int = 1080):
        """
        Initialize camera capture
        :param camera_id: Camera device ID (0 for default camera)
        :param output_folder: Folder to save captured photos
        :param width: Camera resolution width (default: 1920)
        :param height: Camera resolution height (default: 1080)
        """
        self.camera_id = camera_id
        self.output_folder = output_folder
        self.target_width = width
        self.target_height = height
        self.capture = None
        self.running = False
        
        # Create output folder if it doesn't exist
        os.makedirs(self.output_folder, exist_ok=True)
        
    def open_camera(self) -> bool:
        """
        Open camera and check if successful
        :return: True if camera opened successfully
        """
        try:
            self.capture = cv2.VideoCapture(self.camera_id)
            if not self.capture.isOpened():
                print(f"Erro: Não foi possível abrir a câmera {self.camera_id}")
                return False
            
            # Set desired resolution
            self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.target_width)
            self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.target_height)
            
            print(f"Câmera {self.camera_id} aberta com sucesso!")
            
            # Get actual camera resolution for info
            width = int(self.capture.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = int(self.capture.get(cv2.CAP_PROP_FPS))
            print(f"Resolução: {width}x{height} @ {fps}FPS")
            
            return True
        except Exception as e:
            print(f"Erro ao abrir câmera: {e}")
            return False
    
    def capture_photo(self, frame) -> str:
        """
        Save current frame as photo with vertical rotation
        :param frame: Frame to save
        :return: Path to saved file
        """
        try:
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
            filename = os.path.join(self.output_folder, f"photo_{timestamp}.jpg")
            
            # Rotate frame 90 degrees counter-clockwise and flip horizontally
            rotated_frame = cv2.rotate(frame, cv2.ROTATE_90_COUNTERCLOCKWISE)
            flipped_frame = cv2.flip(rotated_frame, 1)  # Flip on Y axis (horizontal)
            
            # Save transformed frame
            cv2.imwrite(filename, flipped_frame)
            print(f"✓ Foto salva: {filename}")
            return filename
        except Exception as e:
            print(f"Erro ao salvar foto: {e}")
            return None
    
    def get_oldest_photo(self) -> str:
        """
        Get the oldest photo file based on filename
        :return: Path to oldest photo or None if no photos exist
        """
        try:
            photos = [f for f in os.listdir(self.output_folder) if f.endswith('.jpg')]
            if not photos:
                print("Nenhuma foto encontrada")
                return None
            # Sort by filename (ascending order by timestamp)
            photos.sort()
            oldest = os.path.join(self.output_folder, photos[0])
            return oldest
        except Exception as e:
            print(f"Erro ao listar fotos: {e}")
            return None
    
    def delete_photo(self, filepath: str) -> bool:
        """
        Delete a photo file
        :param filepath: Path to the photo to delete
        :return: True if deleted successfully
        """
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                print(f"✗ Foto deletada: {filepath}")
                return True
            else:
                print(f"Arquivo não encontrado: {filepath}")
                return False
        except Exception as e:
            print(f"Erro ao deletar foto: {e}")
            return False
    
    def delete_oldest_photo(self) -> bool:
        """
        Delete the oldest photo from the photos folder
        :return: True if deleted successfully
        """
        oldest_photo = self.get_oldest_photo()
        if oldest_photo:
            return self.delete_photo(oldest_photo)
        return False
    
    def draw_ui(self, frame, show_feedback: bool = False) -> None:
        """
        Draw UI elements on frame with QR code alignment squares
        :param frame: Frame to draw on
        :param show_feedback: If True, show feedback for captured photo
        """
        height, width = frame.shape[:2]
        
        # Draw alignment squares in corners for QR code positioning
        # Responsive sizing based on frame size
        square_size = int(height * 0.15)
        offset_x = int(width * 0.15)
        offset_y = int(height * 0.05)
        color = (0, 0, 255)
        thickness = 2
        
        # Top-left corner
        cv2.rectangle(frame, (offset_x, offset_y), (offset_x + square_size, offset_y + square_size), color, thickness)
        
        # Top-right corner
        cv2.rectangle(frame, (width - offset_x - square_size, offset_y), (width - offset_x, offset_y + square_size), color, thickness)
        
        # Bottom-left corner
        cv2.rectangle(frame, (offset_x, height - offset_y - square_size), (offset_x + square_size, height - offset_y), color, thickness)
        
        # Bottom-right corner
        cv2.rectangle(frame, (width - offset_x - square_size, height - offset_y - square_size), 
                     (width - offset_x, height - offset_y), color, thickness)
        
        # Draw orientation arrow at the bottom center pointing down
        arrow_x = width // 2
        arrow_y_top = int(height * 0.82)
        arrow_y_bottom = int(height * 0.95)
        arrow_color = (0, 0, 255)
        arrow_thickness = 5
        cv2.arrowedLine(frame, (arrow_x, arrow_y_top), (arrow_x, arrow_y_bottom), 
                        arrow_color, arrow_thickness, tipLength=0.4)
        
        # Draw feedback text if photo was just captured
        if show_feedback:
            center_x, center_y = width // 2, height // 2
            # Draw green text only - larger and centered
            cv2.putText(frame, "FOTO REGISTRADA", (center_x - 160, center_y + 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 255, 0), 3)
    
    def hide_titlebar(self, window_name: str) -> None:
        """
        Remove titlebar from OpenCV window on Windows
        :param window_name: Name of the OpenCV window
        """
        try:
            # Constants for Windows API
            GWL_STYLE = -16
            WS_CAPTION = 0x00C00000
            WS_SYSMENU = 0x00080000
            
            # Find the window
            hwnd = windll.user32.FindWindowW(None, window_name)
            
            if hwnd:
                # Get current window style
                style = windll.user32.GetWindowLongW(hwnd, GWL_STYLE)
                # Remove caption and system menu
                new_style = style & ~WS_CAPTION & ~WS_SYSMENU
                # Set new style
                windll.user32.SetWindowLongW(hwnd, GWL_STYLE, new_style)
                # Refresh window
                windll.user32.SetWindowPos(hwnd, None, 0, 0, 0, 0, 0x0027)
        except Exception as e:
            print(f"Aviso: Não foi possível remover barra de título: {e}")
    
    def run(self) -> None:
        """
        Main loop for camera capture
        """
        if not self.open_camera():
            return
        
        self.running = True
        photo_count = 0
        last_capture_time = 0
        capture_cooldown = 0.5  # Prevent multiple captures in quick succession
        last_photo_capture_time = 0  # Track time of last photo for feedback display
        feedback_duration = 1.5  # Show feedback for 1.5 seconds
        
        print("\n=== Câmera aberta ===")
        print("Pressione ESPAÇO para tirar foto")
        print("Pressione N para deletar foto mais antiga")
        print("Pressione ESC para sair\n")
        
        # Create resizable window with resolution-aware sizing
        cv2.namedWindow("Captura de Fotos", cv2.WINDOW_NORMAL)
        # Scale window based on resolution (max 90% of screen for display)
        display_width = min(int(self.target_width * 0.9), 1920)
        display_height = min(int(self.target_height * 0.9), 1080)
        cv2.resizeWindow("Captura de Fotos", display_width, display_height)
        
        try:
            while self.running:
                ret, frame = self.capture.read()
                
                if not ret:
                    print("Erro ao capturar frame")
                    break
                
                # Flip frame horizontally for mirror effect
                frame = cv2.flip(frame, 1)
                
                # Create a copy for display (with UI elements)
                display_frame = frame.copy()
                
                # Check if we should show feedback
                current_time = time.time()
                time_since_capture = current_time - last_photo_capture_time
                show_feedback = time_since_capture < feedback_duration
                
                # Show flash effect during feedback
                if show_feedback and time_since_capture < 0.15:  # 150ms flash
                    # Fill entire frame with white for flash effect
                    display_frame = cv2.addWeighted(display_frame, 0.3, 
                                                   np.ones_like(display_frame) * 255, 0.7, 0)
                
                # Draw UI with optional feedback
                self.draw_ui(display_frame, show_feedback=show_feedback)
                
                # Display frame with UI
                cv2.imshow("Captura de Fotos", display_frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                
                if key == 27:  # ESC
                    print("\nSaindo...")
                    self.running = False
                
                elif key == 32:  # SPACE
                    current_time = time.time()
                    if current_time - last_capture_time > capture_cooldown:
                        # Save the original frame WITHOUT UI elements
                        filename = self.capture_photo(frame)
                        if filename:
                            photo_count += 1
                            last_photo_capture_time = current_time
                        last_capture_time = current_time
                
                elif key == ord('n') or key == ord('N'):  # N key
                    self.delete_oldest_photo()
        
        except KeyboardInterrupt:
            print("\nInterrompido pelo usuário")
        
        finally:
            self.close()
            print(f"\nTotal de fotos capturadas: {photo_count}")
    
    def close(self) -> None:
        """Close camera and cleanup"""
        if self.capture:
            self.capture.release()
        cv2.destroyAllWindows()
        print("Câmera fechada")


def mainCamera():
    """Main entry point"""
    print("=" * 50)
    print("APLICAÇÃO DE CAPTURA DE FOTOS")
    print("=" * 50)
    
    # Fixed resolution: Full HD
    width, height = 1920, 1080
    print(f"Resolução: Full HD (1920x1080)\n")
    
    # Create camera capture instance with Full HD
    camera = CameraCapture(camera_id=0, output_folder='./photos', width=width, height=height)
    
    # Run camera loop
    camera.run()


if __name__ == '__main__':
    mainCamera()
