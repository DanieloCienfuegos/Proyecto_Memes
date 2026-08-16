# main.py
import cv2
import mediapipe as mp
import os
from detector import obtener_nombre_gesto
from dibujo import dibujar_esqueleto

# Configuraciones de MediaPipe
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

RUTAS_MEMES = {
    "meme1": "meme1.jpg", 
    "meme2": "meme2.jpg",
    "meme3": "meme3.jfif", 
    "meme4": "meme4.png",
    "meme5": "meme5.jfif"
}

def cargar_memes() -> dict:
    """Carga de forma segura las imágenes de los memes."""
    memes_cargados = {}
    for nombre, ruta in RUTAS_MEMES.items():
        if os.path.exists(ruta):
            memes_cargados[nombre] = cv2.imread(ruta)
        else:
            print(f"Advertencia: No se encontró la imagen '{ruta}'")
    return memes_cargados

def main():
    opciones = HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path='hand_landmarker.task'),
        running_mode=VisionRunningMode.IMAGE,
        num_hands=2
    )

    memes = cargar_memes()
    cap = cv2.VideoCapture(0)

    with HandLandmarker.create_from_options(opciones) as landmarker:
        while cap.isOpened():
            exito, frame = cap.read()
            if not exito: 
                break
            
            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape
            
            # Formatear imagen para MediaPipe
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            resultados = landmarker.detect(mp_image)
            
            # 1. Lógica
            gesto = obtener_nombre_gesto(resultados)
            
            # 2. Dibujo
            dibujar_esqueleto(frame, resultados)
            
            # 3. Superposición del meme
            if gesto in memes and memes[gesto] is not None:
                tamano_meme = 200
                margen = 20
                
                # Redimensionar
                img_meme = cv2.resize(memes[gesto], (tamano_meme, tamano_meme))
                
                # Coordenadas de superposición (Esquina superior derecha)
                y1, y2 = margen, margen + tamano_meme
                x1, x2 = w - margen - tamano_meme, w - margen
                
                frame[y1:y2, x1:x2] = img_meme
                
            cv2.imshow("Proyecto Detector de Gestos", frame)
            
            # Presionar 'q' para salir
            if cv2.waitKey(1) & 0xFF == ord('q'): 
                break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()