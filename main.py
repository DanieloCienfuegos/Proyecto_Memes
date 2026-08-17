import cv2
import mediapipe as mp
import pydirectinput
import time
from detector import obtener_gestos
from dibujo import dibujar_esqueleto

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

TECLAS_PODERES = {
    "mano_abierta": "1",
    "victoria": "2",
    "puno_cerrado": "3",
    "tres_dedos": "4",
    "gesto_ok": "5"
}

def main():
    opciones = HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path='hand_landmarker.task'),
        running_mode=VisionRunningMode.IMAGE,
        num_hands=2
    )

    cap = cv2.VideoCapture(0)
    
    tiempo_ultimo_cast = 0
    cooldown_poder = 0.8
    
    movimiento_actual = "quieto"
    camara_estado_actual = "centro"
    click_derecho_activo = False

    with HandLandmarker.create_from_options(opciones) as landmarker:
        while cap.isOpened():
            exito, frame = cap.read()
            if not exito: 
                break
            
            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape
            
            # Líneas guía visuales
            cv2.line(frame, (int(w * 0.5), 0), (int(w * 0.5), h), (255, 255, 0), 2)
            cv2.putText(frame, "VOLANTE (IZQ)", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
            cv2.putText(frame, "PODERES 1-5 (DER)", (int(w * 0.55), 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)

            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            resultados = landmarker.detect(mp_image)
            
            poder_gesto, movimiento_gesto, camara_vertical = obtener_gestos(resultados)
            
            # ==========================================
            # 1. PODERES (Mano Derecha)
            # ==========================================
            if poder_gesto in TECLAS_PODERES:
                tiempo_actual = time.time()
                if tiempo_actual - tiempo_ultimo_cast > cooldown_poder:
                    tecla = TECLAS_PODERES[poder_gesto]
                    print(f"[PODER] Tecla '{tecla}'")
                    pydirectinput.press(tecla)
                    tiempo_ultimo_cast = tiempo_actual

            # ==========================================
            # 2. MOVIMIENTO CON GIRO EN SECO (Mano Izquierda)
            # ==========================================
            if movimiento_gesto != movimiento_actual:
                # Limpiamos todas las teclas de movimiento antes de aplicar el nuevo estado
                pydirectinput.keyUp('w')
                pydirectinput.keyUp('a')
                pydirectinput.keyUp('d')

                if movimiento_gesto == "volante_recto":
                    print("[MOV] Avanzando recto (W)")
                    pydirectinput.keyDown('w')
                elif movimiento_gesto == "girar_seco_izq":
                    print("[MOV] Girando en seco a la Izquierda (A)")
                    pydirectinput.keyDown('a') # Ya no se mezcla con W
                elif movimiento_gesto == "girar_seco_der":
                    print("[MOV] Girando en seco a la Derecha (D)")
                    pydirectinput.keyDown('d') # Ya no se mezcla con W
                elif movimiento_gesto == "quieto":
                    print("[MOV] Detenido")

                movimiento_actual = movimiento_gesto

            # ==========================================
            # 3. CONTROL DE CÁMARA VERTICAL (Mano Izquierda)
            # ==========================================
            if camara_vertical != "centro":
                if not click_derecho_activo:
                    pydirectinput.mouseDown(button='right')
                    click_derecho_activo = True
                
                if camara_vertical == "mirar_abajo":
                    pydirectinput.moveRel(0, 15, duration=0.0)
                elif camara_vertical == "mirar_arriba":
                    pydirectinput.moveRel(0, -15, duration=0.0)
            else:
                if click_derecho_activo:
                    pydirectinput.mouseUp(button='right')
                    click_derecho_activo = False

            # Textos en pantalla
            cv2.putText(frame, f"MANEJO: {movimiento_gesto}", (30, h - 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.putText(frame, f"CAMARA: {camara_vertical}", (30, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 255), 2)
            
            dibujar_esqueleto(frame, resultados)
            cv2.imshow("Simulador Inmersivo - WoW", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'): 
                break

    # Seguridad al salir
    if click_derecho_activo:
        pydirectinput.mouseUp(button='right')
    pydirectinput.keyUp('w')
    pydirectinput.keyUp('a')
    pydirectinput.keyUp('d')
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()