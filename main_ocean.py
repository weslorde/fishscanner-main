from functools import partial
from glob import glob
from queue import Queue
from threading import Thread
from typing import List, Optional, Callable

import OpenGL.GL as gl
import OpenGL.GLUT as glut
import cv2
import numpy as np
import time
import os

from engine.drawing import Drawing
from engine.renderer import Renderer
from engine.simplescanner import SimpleScanner
from ocean.drawingfish import DrawingFish, FISH_SHADER_CODE
from ocean.drawingseaweed import DrawingSeaweed, SEAWEED_SHADER_CODE
from ocean.drawingstatic import DrawingStatic

import subprocess
'''
def abrir_novo_terminal(caminho_script):
    subprocess.Popen(["start", "cmd", "/k", "python", caminho_script], shell=True)


if __name__ == "__main__":
    abrir_novo_terminal("RegistraFotos.py")
    print("Novo terminal aberto, continuando o main original...")

'''
'''
import subprocess
import os
import sys

def abrir_novo_terminal(caminho_exe):
    subprocess.Popen(["start", "cmd", "/k", caminho_exe], shell=True)

if __name__ == "__main__":
    if getattr(sys, 'frozen', False):
        # Rodando como .exe (depois de compilado)
        pasta_atual = os.path.dirname(sys.executable)
    else:
        # Rodando como script .py (durante desenvolvimento)
        pasta_atual = os.path.dirname(os.path.abspath(__file__))

    caminho_exe = os.path.join(pasta_atual, "RegistraFotos.exe")

    abrir_novo_terminal(caminho_exe)
    print("Novo terminal aberto, continuando o main original...")
'''



    

def create_back_layer(
        filename: str,
        z: float,
        shader: int = 0,
) -> DrawingStatic:
    """
    Create sprite for the scene background
    :param filename: Path to the background image
    :param z: Depth position of the sprite
    :param shader: Shader ID for the background
    :return: Sprite object for the background
    """
    drawing_back = DrawingStatic(Renderer.create_texture_from_file(filename), shader=shader)
    drawing_back.position = np.array([0, 0., z])
    drawing_back.scale = np.array([3.6, 2.0, 1.0])
    return drawing_back


def draw_sails(
        drawings_list: List[Drawing],
        shader: int,
) -> None:
    """
    Support function to draw sails
    :param drawings_list: List of sprites to draw
    :param shader: Shader to animate the sails
    :return:
    """
    drawing = DrawingSeaweed(Renderer.create_texture_from_file('ocean/images/sail_1.png'), shader=shader)
    drawing.position = np.array([1.2, -0.43, -0.77])
    drawing.scale = np.array([0.6, 0.4, 1.0])
    drawings_list.append(drawing)

    drawing = DrawingSeaweed(Renderer.create_texture_from_file('ocean/images/sail_2.png'), shader=shader)
    drawing.position = np.array([1.6, -0.34, -0.77])
    drawing.scale = np.array([0.3, 0.5, 1.0])
    drawings_list.append(drawing)

    drawing = DrawingSeaweed(Renderer.create_texture_from_file('ocean/images/sail_3.png'), shader=shader)
    drawing.position = np.array([1.7, -0.71, -0.77])
    drawing.scale = np.array([0.2, 0.3, 1.0])
    drawings_list.append(drawing)


def draw_ocean(drawings_list: List[Drawing]) -> None:
    """
    Draw all the sprites in the ocean scene
    :param drawings_list: Lists of sprites to draw
    :return:
    """
    seaweed_shader_program = Renderer.create_shader(gl.GL_VERTEX_SHADER, SEAWEED_SHADER_CODE)

    drawings_list.append(create_back_layer('ocean/images/back_down.png', -0.8))
    drawings_list.append(create_back_layer('ocean/images/back_middle.png', -0.78))
    drawings_list.append(create_back_layer('ocean/images/back_reef.png', 0.8))

    draw_sails(drawings_list, seaweed_shader_program)

    seaweed_texture = Renderer.create_texture_from_file('ocean/images/seaweed_2.png')
    # Draw seaweed under the ship
    drawing = DrawingSeaweed(seaweed_texture, shader=seaweed_shader_program)
    drawing.position = np.array([1.2, 0.4, -0.75])
    drawing.scale = np.array([0.8, 0.4, 1.0])
    drawings_list.append(drawing)

    seaweed_texture = Renderer.create_texture_from_file('ocean/images/seaweed_1.png')
    # Draw seaweed in the right corner
    drawing = DrawingSeaweed(seaweed_texture, shader=seaweed_shader_program)
    drawing.position = np.array([1.2, 1.0, 0.9])
    drawing.scale = np.array([0.8, 1.4, 1.0])
    # drawing.color = np.array([0.5, 0.5, 1.0])
    drawings_list.append(drawing)

    # Draw seaweed in the front of the rock
    drawing = DrawingSeaweed(seaweed_texture, shader=seaweed_shader_program)
    drawing.position = np.array([0.2, 0.15, -0.7])
    drawing.scale = np.array([0.4, 0.4, 1.0])
    # drawing.color = np.array([0.6, 0.6, 1.0])
    drawings_list.append(drawing)

    seaweed_texture = Renderer.create_texture_from_file('ocean/images/seaweed_3.png')
    # Draw seaweed in the left corner
    drawing = DrawingSeaweed(seaweed_texture, shader=seaweed_shader_program)
    drawing.position = np.array([-1.2, 0.6, 0.9])
    drawing.scale = np.array([0.3, 1.0, 1.0])
    # drawing.color = np.array([0.5, 0.5, 1.0])
    drawings_list.append(drawing)

    # Draw seaweed on the background
    drawing = DrawingSeaweed(seaweed_texture, shader=seaweed_shader_program)
    drawing.position = np.array([-0.8, -0.5, -0.795])
    drawing.scale = np.array([0.3, 1.0, 1.0])
    drawing.color = np.array([0.3, 0.3, 0.8])
    drawings_list.append(drawing)

    drawing = DrawingSeaweed(seaweed_texture, shader=seaweed_shader_program)
    drawing.position = np.array([0.0, -0.2, -0.795])
    drawing.scale = np.array([-0.3, 1.0, 1.0])
    drawing.color = np.array([0.3, 0.3, 0.8])
    drawings_list.append(drawing)

    drawing = DrawingSeaweed(seaweed_texture, shader=seaweed_shader_program)
    drawing.position = np.array([-0.4, -0.2, -0.795])
    drawing.scale = np.array([0.1, 0.3, 1.0])
    drawing.color = np.array([0.1, 0.1, 0.4])
    drawings_list.append(drawing)


def scan_from_frame(
        frame: np.ndarray,
        scanner: SimpleScanner,
) -> Optional[np.ndarray]:
    """
    Scan a fish from a frame
    :param frame: BGR photo of the fish drawing
    :param scanner: Object of scanner to process photo
    :return: Processed frame with a fish selected from the background
    """
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    try:
        processed_frame = scanner.scan(frame)
    except ValueError as e:
        print(e)
        return None
    processed_frame = scanner.remove_background(processed_frame)
    return processed_frame


def scan_fish(
        scanner: SimpleScanner,
        scanned_fish: Queue,
        camera_id: int = 1,
) -> None:
    """
    Capture frame from input device with index 0 and scan fish from it
    :param scanner: Object of scanner to process photo
    :param scanned_fish: Queue with scanned fish
    :param camera_id: Id of the camera to capture a frame
    :return:
    """
    camera = cv2.VideoCapture(camera_id)
    if not camera.isOpened():
        raise EnvironmentError('Can not connect to the camera')
    ret, frame = camera.read()
    if ret is False:
        raise IOError('Error reading frame from the camera')

    processed_frame = scan_from_frame(frame, scanner)
    camera.release()
    if processed_frame is not None:
        scanned_fish.put(processed_frame)


def load_fish_from_files(
        scanner: SimpleScanner,
        drawings_list: List[Drawing],
        fish_queue: Queue,
        fish_shader_program: int = 0,
        bubble_texture: int = 0,
) -> dict:
    """
    Load all the predrawing fish from the folder
    :param scanner: Object of scanner to process photos
    :param drawings_list: Lists of sprites to add fish in it
    :param fish_queue: Queue to maintain order of fish
    :param fish_shader_program: ID of fish shader
    :param bubble_texture: ID of bubble texture
    :return: Dictionary mapping filenames to their fish objects
    """
    # Load all image formats (consistent with watch_photos_folder)
    files = []
    for ext in ('*.jpg', '*.jpeg', '*.png'):
        files.extend(glob(os.path.join('./photos', ext)))
    files = sorted(set(files))  # Remove duplicates and sort
    file_to_fish = {}
    for filename in files:
        frame = cv2.imread(filename)
        if frame is None:
            raise ValueError(f'Error reading image with filename: {filename}')
        scanned_fish = scan_from_frame(frame, scanner)
        if scanned_fish is not None:
            drawing = DrawingFish(Renderer.create_texture(scanned_fish),
                                  shader=fish_shader_program,
                                  bubble_texture_id=bubble_texture,
                                  source_file=filename)
            drawings_list.append(drawing)
            fish_queue.put(drawing)
            file_to_fish[filename] = drawing
    return file_to_fish


def watch_photos_folder(
        scanner: SimpleScanner,
        scanned_fish_queue: Queue,
        deleted_files_queue: Queue,
        initial_file_to_fish: dict = None,
        folder: str = './photos',
        poll_interval: float = 1.0,
) -> None:
    """
    Watch `folder` for new/deleted image files.
    - New files: scan and add to queue
    - Deleted files: add to deleted_files_queue
    :param scanner: Object of scanner to process photos
    :param scanned_fish_queue: Queue to add scanned frames
    :param deleted_files_queue: Queue to add deleted filenames
    :param initial_file_to_fish: Dictionary of filename->fish from initial load
    :param folder: Folder to watch
    :param poll_interval: Sleep interval between checks
    """
    file_to_fish = initial_file_to_fish.copy() if initial_file_to_fish else {}
    
    while True:
        # collect current files in folder
        current_files = []
        for ext in ('*.jpg', '*.jpeg', '*.png'):
            current_files.extend(glob(os.path.join(folder, ext)))
        current_files = set(sorted(current_files))
        tracked_files = set(file_to_fish.keys())
        
        # Check for new files
        for f in current_files:
            if f not in tracked_files:
                frame = cv2.imread(f)
                if frame is None:
                    file_to_fish[f] = None  # Mark as attempted even if failed
                    continue
                processed = scan_from_frame(frame, scanner)
                if processed is not None:
                    scanned_fish_queue.put((processed, f))  # Pass filename with fish data
                file_to_fish[f] = None  # Mark file as processed
        
        # Check for deleted files
        deleted_files = tracked_files - current_files
        for deleted_file in deleted_files:
            file_to_fish.pop(deleted_file, None)
            deleted_files_queue.put(deleted_file)
        
        time.sleep(poll_interval)


def create_key_processor(
        scanner: SimpleScanner,
        scanned_fish_queue: Queue,
) -> Callable:
    """
    Wrapper for keys processor function
    :param scanner: Object of scanner to process photos
    :param scanned_fish_queue: Queue with scanning results
    :return: Function in the format for the GLUT
    """
    def keys_processor(key, x, y):
        if key == b'\x1b':  # esc
            # Exit safely from GLUT callback — prefer glutLeaveMainLoop when available
            try:
                glut.glutLeaveMainLoop()
            except Exception:
                import os
                os._exit(0)
        if key == b'\r':  # enter
            thread = Thread(target=scan_fish, args=(scanner, scanned_fish_queue))
            thread.start()
    return keys_processor


def create_animation_function(
        renderer: Renderer,
        drawings_list: List[Drawing],
        scanned_fish_queue: Queue,
        deleted_files_queue: Queue,
        fish_queue: Queue,
        fish_limit: int,
        timer_msec: int,
        fish_shader_program: int = 0,
        bubble_texture: int = 0,
) -> Callable:
    """
    Wrapper for animation function
    :param renderer: Object of the Engine to draw all the objects
    :param drawings_list: Lists of sprites to draw
    :param scanned_fish_queue: Queue with scanning results
    :param deleted_files_queue: Queue with deleted file paths
    :param fish_queue: Queue to maintain order of fish
    :param fish_limit: Maximum amount of fish to draw
    :param timer_msec: Timer interval value for animation
    :param fish_shader_program: ID of fish shader
    :param bubble_texture: ID of bubble texture
    :return: Function in the format for the GLUT
    """
    def animate(value):
        renderer.animate(drawings_list)
        glut.glutTimerFunc(timer_msec, animate, 0)

        # Check for deleted files and remove corresponding fish
        while deleted_files_queue.qsize() > 0:
            deleted_file = deleted_files_queue.get()
            for drawing in list(drawings_list):
                if isinstance(drawing, DrawingFish) and drawing.source_file == deleted_file:
                    drawings_list.remove(drawing)

        # Get fish scan from scanner thread
        if scanned_fish_queue.qsize() > 0:
            data = scanned_fish_queue.get()
            if isinstance(data, tuple):
                scanned_fish, source_file = data
            else:
                scanned_fish = data
                source_file = None
            drawing = DrawingFish(Renderer.create_texture(scanned_fish),
                                  shader=fish_shader_program,
                                  bubble_texture_id=bubble_texture,
                                  source_file=source_file)
            drawings_list.append(drawing)
            fish_queue.put(drawing)

        if fish_queue.qsize() > fish_limit:
            fish = fish_queue.get()
            fish.go_away()

        # Remove dead fish from drawing list
        for drawing in list(drawings_list):
            if isinstance(drawing, DrawingFish) and not drawing.is_alive:
                drawings_list.remove(drawing)
    return animate


def main():
    scanner = SimpleScanner()

    # Create renderer (initializes GLUT and OpenGL context) before any GL calls
    # secondary_monitor=True will try to open on second monitor if available
    renderer = Renderer(secondary_monitor=True)
    gl.glClearColor(0.1, 0.1, 0.2, 1.0)
    timer_msec = int(1000 / 60) # 60 times per second
    drawings_list = []
    fish_queue = Queue() # Queue to maintain order of the fish and kill the oldest ones
    fish_limit = 10 # Maximum amount of fish to draw
    scanned_fish_queue = Queue()
    deleted_files_queue = Queue()
    draw_ocean(drawings_list)

    fish_shader_program = Renderer.create_shader(gl.GL_VERTEX_SHADER, FISH_SHADER_CODE)
    bubble_texture = Renderer.create_texture_from_file('ocean/images/bubble.png')
    file_to_fish = load_fish_from_files(scanner, drawings_list, fish_queue, fish_shader_program, bubble_texture)

    glut.glutDisplayFunc(partial(renderer.render, drawings_list))
    glut.glutIgnoreKeyRepeat(True)
    glut.glutKeyboardFunc(create_key_processor(scanner, scanned_fish_queue))
    glut.glutTimerFunc(timer_msec, create_animation_function(renderer, drawings_list, scanned_fish_queue,
                                                             deleted_files_queue, fish_queue, fish_limit, timer_msec,
                                                             fish_shader_program, bubble_texture), 0)

    # Start watcher thread to auto-add/remove images from `photos` folder
    watcher_thread = Thread(target=watch_photos_folder, args=(scanner, scanned_fish_queue, deleted_files_queue, file_to_fish), daemon=True)
    watcher_thread.start()

    glut.glutMainLoop()


if __name__ == '__main__':
    main()
