import sys
from queue import Queue
from typing import List

import OpenGL.GL as gl
import OpenGL.GLUT as glut
import cv2
import numpy as np

from engine.drawing import Drawing


class Renderer:
    """
    Core of the Engine
    """

    @staticmethod
    def _remove_window_decorations():
        """Remove window title bar and borders on Windows"""
        try:
            import ctypes
            import platform
            
            if platform.system() != "Windows":
                return
            
            # Get window handle
            hwnd = ctypes.windll.user32.GetActiveWindow()
            if not hwnd:
                return
            
            # Remove title bar and borders (WS_POPUP style)
            GWL_STYLE = -16
            WS_POPUP = 0x80000000
            WS_VISIBLE = 0x10000000
            
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_STYLE, WS_POPUP | WS_VISIBLE)
            ctypes.windll.user32.SetWindowPos(hwnd, None, 0, 0, 0, 0, 0x0027)
        except Exception as e:
            print(f"Não foi possível remover decorações: {e}")

    def __init__(self, secondary_monitor: bool = True):
        """
        Initialize and create GLUT window
        :param secondary_monitor: If True, try to open on secondary monitor
        """
        glut.glutInit(sys.argv)
        glut.glutInitDisplayMode(glut.GLUT_DOUBLE | glut.GLUT_RGBA | glut.GLUT_DEPTH)
        
        # Detectar monitores ANTES de criar a janela
        window_width = 1920
        window_height = 1080
        window_x = 0
        window_y = 0
        
        if secondary_monitor:
            try:
                import screeninfo
                monitors = screeninfo.get_monitors()
                if len(monitors) > 1:
                    secondary = monitors[1]
                    window_x = secondary.x
                    window_y = secondary.y
                    window_width = secondary.width
                    window_height = secondary.height
            except Exception:
                pass
        
        # glutCreateWindow expects a bytes object on some platforms
        glut.glutCreateWindow(b"Aquario Virtual")
        
        # Posicionar e redimensionar para o monitor
        glut.glutReshapeWindow(window_width, window_height)
        glut.glutPositionWindow(window_x, window_y)
        
        # Remover decorações da janela (titulo e bordas)
        self._remove_window_decorations()

        gl.glEnable(gl.GL_TEXTURE_2D)
        gl.glDisable(gl.GL_LIGHTING)
        gl.glEnable(gl.GL_BLEND)
        gl.glBlendFunc(gl.GL_SRC_ALPHA, gl.GL_ONE_MINUS_SRC_ALPHA)
        gl.glDisable(gl.GL_DEPTH_TEST)
        gl.glEnableClientState(gl.GL_VERTEX_ARRAY)

        # Modify matrices for screen size
        gl.glViewport(0, 0, window_width, window_height)
        gl.glMatrixMode(gl.GL_PROJECTION)
        aspect = window_width / window_height
        gl.glOrtho(-aspect, aspect, 1, -1, -1, 1)

        gl.glMatrixMode(gl.GL_MODELVIEW)
        gl.glLoadIdentity()

    @staticmethod
    def render(drawings_list: List[Drawing]) -> None:
        """
        Draw all sprites
        :param drawings_list: List of sprites to draw
        :return:
        """
        gl.glClear(gl.GL_COLOR_BUFFER_BIT | gl.GL_DEPTH_BUFFER_BIT)

        extended_drawings_list = []
        drawings_queue = Queue()
        for drawing in drawings_list:
            extended_drawings_list.append(drawing)
            for child in drawing.get_child_sprites():
                drawings_queue.put(child)

        while drawings_queue.qsize() > 0:
            drawing = drawings_queue.get()
            extended_drawings_list.append(drawing)
            for child in drawing.get_child_sprites():
                drawings_queue.put(child)


        sorted_drawings_list = sorted(extended_drawings_list, key=lambda x: x.position[2])
        for drawing in sorted_drawings_list:
            drawing.render()

        gl.glFlush()
        glut.glutSwapBuffers()

    def animate(
            self,
            drawings_list: List[Drawing],
    ) -> None:
        """
        Perform one step of animation
        :param drawings_list: List of sprites to animate
        :return:
        """
        drawings_queue = Queue()
        for drawing in drawings_list:
            drawing.animation()
            for child in drawing.get_child_sprites():
                drawings_queue.put(child)

        while drawings_queue.qsize() > 0:
            drawing = drawings_queue.get()
            drawing.animation()
            for child in drawing.get_child_sprites():
                drawings_queue.put(child)

        glut.glutPostRedisplay()

    @staticmethod
    def create_texture(image: np.ndarray) -> int:
        """
        Create a texture from image represented by ndarray
        :param image: Image to build texture
        :return: Texture ID
        """
        texid = gl.glGenTextures(1)
        gl.glBindTexture(gl.GL_TEXTURE_2D, texid)
        gl.glTexImage2D(gl.GL_TEXTURE_2D,
                        0,
                        gl.GL_RGBA,
                        image.shape[1], image.shape[0],
                        0,
                        gl.GL_RGBA,
                        gl.GL_UNSIGNED_BYTE,
                        image)

        gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_WRAP_S, gl.GL_CLAMP_TO_EDGE)
        gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_WRAP_T, gl.GL_CLAMP_TO_EDGE)
        gl.glTexParameterf(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MAG_FILTER, gl.GL_NEAREST)
        gl.glTexParameterf(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MIN_FILTER, gl.GL_LINEAR)

        gl.glBindTexture(gl.GL_TEXTURE_2D, 0)
        return texid

    @staticmethod
    def create_texture_from_file(filename: str) -> int:
        """
        Create a texture from image loaded by the filename
        :param filename: Path to image with the texture
        :return: Texture ID
        """
        image = cv2.imread(filename, cv2.IMREAD_UNCHANGED)
        image = cv2.cvtColor(image, cv2.COLOR_RGBA2BGRA)
        return Renderer.create_texture(image)

    @staticmethod
    def create_shader(
            shader_type: gl.Constant,
            source: str,
    ) -> int:
        """
        Compile shader from string
        :param shader_type:  Type of shader
        :param source: Code of the shader represented by the string
        :return: Shader ID
        """
        shader = gl.glCreateShader(shader_type)
        gl.glShaderSource(shader, source)
        gl.glCompileShader(shader)
        result = gl.glGetShaderiv(shader, gl.GL_COMPILE_STATUS)
        if not result:
            raise RuntimeError(gl.glGetShaderInfoLog(shader))

        shader_program = gl.glCreateProgram()
        gl.glAttachShader(shader_program, shader)
        gl.glLinkProgram(shader_program)
        return shader_program
