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
        
    def open_camera(self, preferred_backend: int = None) -> bool:
        """
        Open camera and check if successful
        :return: True if camera opened successfully
        """
        # Try opening the camera with a preferred backend first (if provided),
        # then fall back to other backends to improve compatibility on Windows.
        backends = []
        if preferred_backend is not None:
            backends.append(preferred_backend)
        backends.append(None)
        if hasattr(cv2, 'CAP_DSHOW') and (preferred_backend != cv2.CAP_DSHOW):
            backends.append(cv2.CAP_DSHOW)
        if hasattr(cv2, 'CAP_MSMF') and (preferred_backend != cv2.CAP_MSMF):
            backends.append(cv2.CAP_MSMF)

        last_exception = None
        for backend in backends:
            try:
                if backend is None:
                    cap = cv2.VideoCapture(self.camera_id)
                    backend_name = 'default'
                else:
                    cap = cv2.VideoCapture(self.camera_id, backend)
                    backend_name = getattr(cv2, [k for k, v in globals().items() if v == backend][0], str(backend)) if False else str(backend)

                if not cap or not cap.isOpened():
                    # failed to open with this backend
                    try:
                        cap.release()
                    except Exception:
                        pass
                    continue

                # Set desired resolution
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.target_width)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.target_height)

                # Try read a frame to validate
                ret, _ = cap.read()
                if not ret:
                    # cannot read frame
                    cap.release()
                    continue

                self.capture = cap
                print(f"Câmera {self.camera_id} aberta com sucesso (backend={backend_name})!")
                width = int(self.capture.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(self.capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
                fps = int(self.capture.get(cv2.CAP_PROP_FPS))
                print(f"Resolução: {width}x{height} @ {fps}FPS")
                return True

            except Exception as e:
                last_exception = e
                try:
                    cap.release()
                except Exception:
                    pass

        print(f"Erro: Não foi possível abrir a câmera {self.camera_id}. Último erro: {last_exception}")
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


def scan_cameras(max_index: int = 6, timeout: float = 0.5):
    """Probe camera device indices and return a list of available indices.

    This function tries to open each index from 0..max_index-1 and
    attempts to read a frame. It returns indices that successfully open.
    """
    found = []
    print(f"Procurando webcams nos índices 0..{max_index - 1}...")
    # Try a few backends for better detection on Windows
    backends = [None]
    if hasattr(cv2, 'CAP_DSHOW'):
        backends.append(cv2.CAP_DSHOW)
    if hasattr(cv2, 'CAP_MSMF'):
        backends.append(cv2.CAP_MSMF)

    for i in range(max_index):
        opened = False
        for backend in backends:
            cap = None
            try:
                if backend is None:
                    cap = cv2.VideoCapture(i)
                    backend_name = 'default'
                else:
                    cap = cv2.VideoCapture(i, backend)
                    backend_name = str(backend)

                if not cap or not cap.isOpened():
                    try:
                        cap.release()
                    except Exception:
                        pass
                    continue

                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
                ret, _ = cap.read()
                cap.release()
                if ret:
                    found.append(i)
                    print(f"Índice {i} detectado (backend={backend_name})")
                    opened = True
                    break
            except Exception:
                try:
                    if cap:
                        cap.release()
                except Exception:
                    pass
        if not opened:
            # no backend worked for this index
            pass
    if found:
        print("Câmeras detectadas:", found)
    else:
        print("Nenhuma câmera detectada automaticamente")
    return found


def mainTwoCameras():
    """Main entry point for two independent cameras"""
    print("=" * 50)
    print("APLICAÇÃO DE CAPTURA - DUAS CÂMERAS")
    print("=" * 50)

    # Fixed resolution: Full HD
    width, height = 1920, 1080
    print(f"Resolução: Full HD (1920x1080)\n")

    # Always use camera IDs 1 (left) and 2 (right) without prompts or DSHOW
    left_id = 1
    right_id = 2

    # Save all photos into a single folder './photos' using the same filename pattern
    common_folder = './photos'
    cam_left = CameraCapture(camera_id=left_id, output_folder=common_folder, width=width, height=height)
    cam_right = CameraCapture(camera_id=right_id, output_folder=common_folder, width=width, height=height)

    ok_left = cam_left.open_camera()
    ok_right = cam_right.open_camera()
    if not ok_left or not ok_right:
        print("Erro ao abrir uma ou mais câmeras (tentando IDs 1 e 2). Verifique conexões e drivers.")
        if ok_left:
            cam_left.close()
        if ok_right:
            cam_right.close()
        return

    print("\n=== Câmeras abertas ===")
    print("Pressione A para capturar câmera esquerda")
    print("Pressione D para capturar câmera direita")
    print("Pressione G para deletar a foto mais antiga (pasta ./photos)")
    print("Pressione ESC para sair\n")

    # Prepare windows
    left_win = "Camera Esquerda"
    right_win = "Camera Direita"
    cv2.namedWindow(left_win, cv2.WINDOW_NORMAL)
    cv2.namedWindow(right_win, cv2.WINDOW_NORMAL)
    display_width = min(int(width * 0.45), 960)
    display_height = min(int(height * 0.45), 540)
    cv2.resizeWindow(left_win, display_width, display_height)
    cv2.resizeWindow(right_win, display_width, display_height)

    last_capture_left = 0
    last_capture_right = 0
    capture_cooldown = 0.5
    last_photo_capture_left = 0
    last_photo_capture_right = 0
    feedback_duration = 1.5
    photo_count_left = 0
    photo_count_right = 0

    try:
        while True:
            ret_l, frame_l = cam_left.capture.read()
            ret_r, frame_r = cam_right.capture.read()

            if not ret_l:
                print("Erro ao capturar frame da câmera esquerda")
            if not ret_r:
                print("Erro ao capturar frame da câmera direita")
            if not ret_l and not ret_r:
                break

            if ret_l:
                frame_l = cv2.flip(frame_l, 1)
                display_l = frame_l.copy()
                current_time = time.time()
                show_feedback_l = (current_time - last_photo_capture_left) < feedback_duration
                if show_feedback_l and (current_time - last_photo_capture_left) < 0.15:
                    display_l = cv2.addWeighted(display_l, 0.3, np.ones_like(display_l) * 255, 0.7, 0)
                cam_left.draw_ui(display_l, show_feedback=show_feedback_l)
                cv2.imshow(left_win, display_l)

            if ret_r:
                frame_r = cv2.flip(frame_r, 1)
                display_r = frame_r.copy()
                current_time = time.time()
                show_feedback_r = (current_time - last_photo_capture_right) < feedback_duration
                if show_feedback_r and (current_time - last_photo_capture_right) < 0.15:
                    display_r = cv2.addWeighted(display_r, 0.3, np.ones_like(display_r) * 255, 0.7, 0)
                cam_right.draw_ui(display_r, show_feedback=show_feedback_r)
                cv2.imshow(right_win, display_r)

            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                print("\nSaindo...")
                break
            elif key == ord('a') or key == ord('A'):
                now = time.time()
                if now - last_capture_left > capture_cooldown and ret_l:
                    filename = cam_left.capture_photo(frame_l)
                    if filename:
                        photo_count_left += 1
                        last_photo_capture_left = now
                    last_capture_left = now
            elif key == ord('d') or key == ord('D'):
                now = time.time()
                if now - last_capture_right > capture_cooldown and ret_r:
                    filename = cam_right.capture_photo(frame_r)
                    if filename:
                        photo_count_right += 1
                        last_photo_capture_right = now
                    last_capture_right = now
            elif key == ord('g') or key == ord('G'):
                # delete the oldest photo from the shared photos folder
                cam_left.delete_oldest_photo()

    except KeyboardInterrupt:
        print("\nInterrompido pelo usuário")
    finally:
        cam_left.close()
        cam_right.close()
        print(f"\nTotal fotos esquerda: {photo_count_left}")
        print(f"Total fotos direita: {photo_count_right}")


if __name__ == '__main__':
    # Always run two-camera mode using IDs 1 and 2
    mainTwoCameras()
