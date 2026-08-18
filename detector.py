from typing import Any
import math

def calcular_distancia(p1, p2):
    return math.sqrt((p2.x - p1.x)**2 + (p2.y - p1.y)**2)

def obtener_gestos(resultados: Any) -> tuple:
    """
    Mano derecha (poderes 1-5 + Burst + Target) y Mano izquierda (Volante W + Pivotar + Cámara).
    """
    poder_gesto = "neutro"
    movimiento_gesto = "quieto"
    camara_vertical = "centro"

    if not resultados.hand_landmarks or not resultados.handedness:
        return poder_gesto, movimiento_gesto, camara_vertical

    for i, hand_landmarks in enumerate(resultados.hand_landmarks):
        muñeca_x = hand_landmarks[0].x

        # ==========================================
        # MANO DERECHA (Combate, Burst y Target)
        # ==========================================
        if muñeca_x > 0.5:
            dedos_estirados = [
                hand_landmarks[8].y < hand_landmarks[6].y,   # Índice
                hand_landmarks[12].y < hand_landmarks[10].y, # Medio
                hand_landmarks[16].y < hand_landmarks[14].y, # Anular
                hand_landmarks[20].y < hand_landmarks[18].y  # Meñique
            ]
            indice, medio, anular, menique = dedos_estirados

            # 1. GESTO TARGET: Apuntar (Solo el índice arriba, los demás abajo)
            if indice and not medio and not anular and not menique:
                poder_gesto = "apuntar"
                
            # 2. GESTO BURST: Símbolo de Rock (Índice y Meñique arriba; Medio y Anular abajo)
            elif indice and not medio and not anular and menique:
                poder_gesto = "rock"

            # 3. PODER 5: Dedo del medio levantado (Solo el medio arriba, los demás abajo)
            elif medio and not indice and not anular and not menique:
                poder_gesto = "dedo_medio"
                
            # 4. PODER 1: Mano bien abierta (Todos arriba)
            elif all(dedos_estirados):
                poder_gesto = "mano_abierta"
                
            # 5. PODER 2: Victoria / Paz (Índice y Medio arriba)
            elif indice and medio and not anular and not menique:
                poder_gesto = "victoria"
                
            # 6. PODER 3: Puño cerrado (Todos abajo)
            elif not any(dedos_estirados):
                poder_gesto = "puno_cerrado"
                
            # 7. PODER 4: Gesto OK (Pellizco índice y pulgar, los demás relajados/abiertos)
            else:
                dist_ok = calcular_distancia(hand_landmarks[4], hand_landmarks[8])
                # Si el índice y pulgar se tocan, y al menos el medio está libre
                if dist_ok < 0.04 and medio:
                    poder_gesto = "gesto_ok"

        # ==========================================
        # MANO IZQUIERDA (Volante y Pivote por Ticks)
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
            
            if puño_volante:
                if pos_x < 0.18:
                    movimiento_gesto = "volante_izquierda"
                elif pos_x > 0.32:
                    movimiento_gesto = "volante_derecha"
                else:
                    movimiento_gesto = "volante_recto"

                if pos_y < 0.35:
                    camara_vertical = "mirar_abajo"
                elif pos_y > 0.65:
                    camara_vertical = "mirar_arriba"
                else:
                    camara_vertical = "centro"
                    
            elif mano_abierta:
                if pos_x < 0.18:
                    movimiento_gesto = "girar_seco_izq"
                elif pos_x > 0.32:
                    movimiento_gesto = "girar_seco_der"
                else:
                    movimiento_gesto = "quieto"

                camara_vertical = "centro"
            
            else:
                movimiento_gesto = "quieto"
                camara_vertical = "centro"

    return poder_gesto, movimiento_gesto, camara_vertical