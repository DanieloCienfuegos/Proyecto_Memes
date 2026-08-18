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

# Mapeo completo actualizado según tu nueva configuración de habilidades
TECLAS_PODERES = {
    "mano_abierta": "1",
    "victoria": "2",
    "puno_cerrado": "3",
    "gesto_ok": "4",       # <-- ¡Cambiado a Poder 4!
    "dedo_medio": "5",     # <-- ¡Nuevo Poder 5!
    "rock": "tab",         # Burst de daño
    "apuntar": "0"         # Targetear enemigo cercano
}

def main():
    opciones = HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path='hand_landmarker.task'),
        running_mode=VisionRunningMode.IMAGE,
        num_hands=2
    )

    cap = cv2.VideoCapture(0)

    # Configuración de rendimiento de la cámara a 60 FPS
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 60)
    
    # Temporizadores
    tiempo_ultimo_cast = 0
    cooldown_poder = 0.8
    
    tiempo_ultimo_giro = 0
    cooldown_giro = 0.25 # Más alto = gira más lento (menos ticks)
    
    # Estados actuales
    movimiento_actual = "quieto"
    click_derecho_activo = False

    # Configuración para que la ventana de la cámara siempre esté por encima del juego
    nombre_ventana = "Simulador Inmersivo - WoW"
    cv2.namedWindow(nombre_ventana, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(nombre_ventana, cv2.WND_PROP_TOPMOST, 1)

    with HandLandmarker.create_from_options(opciones) as landmarker:
        while cap.isOpened():
            exito, frame = cap.read()
            if not exito: 
                break
            
            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape
            
            # Líneas guía visuales en pantalla
            cv2.line(frame, (int(w * 0.5), 0), (int(w * 0.5), h), (255, 255, 0), 2)
            cv2.putText(frame, "VOLANTE (IZQ)", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
            cv2.putText(frame, "COMBATE (DER)", (int(w * 0.55), 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)

            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            resultados = landmarker.detect(mp_image)
            
            poder_gesto, movimiento_gesto, camara_vertical = obtener_gestos(resultados)
            
            # ==========================================
            # 1. COMBATE Y ACCIONES (Mano Derecha)
            # ==========================================
            if poder_gesto in TECLAS_PODERES:
                tiempo_actual = time.time()
                if tiempo_actual - tiempo_ultimo_cast > cooldown_poder:
                    tecla = TECLAS_PODERES[poder_gesto]
                    print(f"[ACCIÓN] Presionando tecla '{tecla}' [{poder_gesto}]")
                    pydirectinput.press(tecla)
                    tiempo_ultimo_cast = tiempo_actual

            # ==========================================
            # 2. MOVIMIENTO (Mano Izquierda)
            # ==========================================
            if movimiento_gesto != movimiento_actual:
                # Limpiamos estados de giro al cambiar de postura por seguridad
                pydirectinput.keyUp('a')
                pydirectinput.keyUp('d')

                # Comprobamos si el nuevo gesto requiere avanzar de continuo con W
                debe_avanzar = movimiento_gesto in ["volante_recto", "volante_izquierda", "volante_derecha"]
                estaba_avanzando = movimiento_actual in ["volante_recto", "volante_izquierda", "volante_derecha"]

                if debe_avanzar and not estaba_avanzando:
                    print("[MOV] Avanzando continuo (W presionado)")
                    pydirectinput.keyDown('w')
                elif not debe_avanzar and estaba_avanzando:
                    print("[MOV] W Soltado")
                    pydirectinput.keyUp('w')

                movimiento_actual = movimiento_gesto

            # Ticks unificados para evitar que patine el volante o el pivote de mano abierta
            if movimiento_gesto in ["volante_izquierda", "volante_derecha", "girar_seco_izq", "girar_seco_der"]:
                tiempo_actual = time.time()
                if tiempo_actual - tiempo_ultimo_giro > cooldown_giro:
                    if movimiento_gesto in ["volante_izquierda", "girar_seco_izq"]:
                        print(f"[MOV] Tick Giro: Izquierda (A)")
                        pydirectinput.press('a')
                    elif movimiento_gesto in ["volante_derecha", "girar_seco_der"]:
                        print(f"[MOV] Tick Giro: Derecha (D)")
                        pydirectinput.press('d')
                    
                    tiempo_ultimo_giro = tiempo_actual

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
            cv2.imshow(nombre_ventana, frame)
            
            # --- CONDICIÓN DE SALIDA EXPLICITA CON 'Q' ---
            # Verifica si la ventana de OpenCV tiene el foco y presionas la letra Q
            if cv2.waitKey(1) & 0xFF == ord('q'): 
                print("\n[SISTEMA] Cerrando programa de forma segura...")
                break

    # ==========================================
    # Cierre Seguro de Recursos (Liberación total)
    # ==========================================
    if click_derecho_activo:
        pydirectinput.mouseUp(button='right')
    pydirectinput.keyUp('w')
    pydirectinput.keyUp('a')
    pydirectinput.keyUp('d')
    cap.release()
    cv2.destroyAllWindows()
    print("[SISTEMA] Recursos liberados con éxito. ¡Buen juego!")

if __name__ == "__main__":
    main()