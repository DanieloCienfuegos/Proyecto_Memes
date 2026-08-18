from typing import Any
import math

def calcular_distancia(p1, p2):
    return math.sqrt((p2.x - p1.x)**2 + (p2.y - p1.y)**2)

def obtener_gestos(resultados: Any) -> tuple:
    """
    Mano derecha (poderes 1-5) y Mano izquierda (Volante W + Pivotar en seco + Cámara).
    """
    poder_gesto = "neutro"
    movimiento_gesto = "quieto"
    camara_vertical = "centro"

    if not resultados.hand_landmarks or not resultados.handedness:
        return poder_gesto, movimiento_gesto, camara_vertical

    for i, hand_landmarks in enumerate(resultados.hand_landmarks):
        muñeca_x = hand_landmarks[0].x

        # ==========================================
        # MANO DERECHA (Poderes del 1 al 5)
        # ==========================================
        if muñeca_x > 0.5:
            dedos_estirados = [
                hand_landmarks[8].y < hand_landmarks[6].y,   # Índice
                hand_landmarks[12].y < hand_landmarks[10].y, # Medio
                hand_landmarks[16].y < hand_landmarks[14].y, # Anular
                hand_landmarks[20].y < hand_landmarks[18].y  # Meñique
            ]
            indice, medio, anular, menique = dedos_estirados

            if all(dedos_estirados):
                poder_gesto = "mano_abierta"
            elif indice and medio and not anular and not menique:
                poder_gesto = "victoria"
            elif not any(dedos_estirados):
                poder_gesto = "puno_cerrado"
            # Actualizado a la seña de "Teléfono" para la tecla 4 (Pulgar y Meñique)
            elif not indice and not medio and not anular and menique:
                poder_gesto = "telefono"
            else:
                dist_ok = calcular_distancia(hand_landmarks[4], hand_landmarks[8])
                if dist_ok < 0.04 and medio and anular:
                    poder_gesto = "gesto_ok"

        # ==========================================
        # MANO IZQUIERDA (Modo Conducción y Modo Pivote)
        # ==========================================
        else:
            dedos_estirados_izq = [
                hand_landmarks[8].y < hand_landmarks[6].y,
                hand_landmarks[12].y < hand_landmarks[10].y,
                hand_landmarks[16].y < hand_landmarks[14].y,
                hand_landmarks[20].y < hand_landmarks[18].y
            ]
            
            puño_volante = not any(dedos_estirados_izq)
            mano_abierta = all(dedos_estirados_izq)
            
            pos_x = hand_landmarks[9].x
            pos_y = hand_landmarks[9].y
            
            # --- MODO 1: PUÑO CERRADO (Avanzar W + Dirección + Cámara) ---
            if puño_volante:
                if pos_x < 0.18:
                    movimiento_gesto = "volante_izquierda" # Avanza y gira izq
                elif pos_x > 0.32:
                    movimiento_gesto = "volante_derecha"   # Avanza y gira der
                else:
                    movimiento_gesto = "volante_recto"     # Solo avanza recto

                # La cámara solo se mueve si tienes el puño cerrado
                if pos_y < 0.35:
                    camara_vertical = "mirar_abajo"
                elif pos_y > 0.65:
                    camara_vertical = "mirar_arriba"
                else:
                    camara_vertical = "centro"
                    
            # --- MODO 2: MANO ABIERTA (Solo Girar en seco A o D sin W) ---
            elif mano_abierta:
                if pos_x < 0.18:
                    movimiento_gesto = "girar_seco_izq"    # Solo A
                elif pos_x > 0.32:
                    movimiento_gesto = "girar_seco_der"    # Solo D
                else:
                    movimiento_gesto = "quieto"            # Mano abierta al centro = Detenido

                camara_vertical = "centro" # Evitamos mover la cámara mientras giramos en seco
            
            # --- MODO 3: CUALQUIER OTRO GESTO (Seguridad) ---
            else:
                movimiento_gesto = "quieto"
                camara_vertical = "centro"

    return poder_gesto, movimiento_gesto, camara_vertical