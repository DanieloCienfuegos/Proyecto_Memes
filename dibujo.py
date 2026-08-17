# dibujo.py
import cv2
from typing import Any

CONEXIONES_MANO = [
    (0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), 
    (5, 9), (9, 10), (10, 11), (11, 12), (9, 13), (13, 14), (14, 15), 
    (15, 16), (13, 17), (0, 17), (17, 18), (18, 19), (19, 20)
]

COLOR_PUNTO = (0, 0, 255)  # Rojo
COLOR_LINEA = (0, 255, 0)  # Verde

def dibujar_esqueleto(frame: Any, resultados: Any) -> None:
    """
    Dibuja los puntos clave de la mano y sus conexiones en el frame.
    """
    if not resultados.hand_landmarks:
        return

    alto, ancho, _ = frame.shape
    
    for mano in resultados.hand_landmarks:
        puntos_px = [(int(pt.x * ancho), int(pt.y * alto)) for pt in mano]
        
        # 1. Dibujar líneas primero
        for inicio, fin in CONEXIONES_MANO:
            cv2.line(frame, puntos_px[inicio], puntos_px[fin], COLOR_LINEA, 2)
            
        # 2. Dibujar puntos encima
        for cx, cy in puntos_px:
            cv2.circle(frame, (cx, cy), 5, COLOR_PUNTO, -1)