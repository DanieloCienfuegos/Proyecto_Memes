from typing import Any
import math

def calcular_distancia(p1, p2):
    return math.sqrt((p2.x - p1.x)**2 + (p2.y - p1.y)**2)

def obtener_gestos(resultados: Any) -> tuple:
    """
    Mano derecha (poderes 1-5 + Burst + Target) y Mano izquierda (Volante + Pivote + Teclas E y F).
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
                hand_landmarks[8].y < hand_landmarks[6].y,   
                hand_landmarks[12].y < hand_landmarks[10].y, 
                hand_landmarks[16].y < hand_landmarks[14].y, 
                hand_landmarks[20].y < hand_landmarks[18].y  
            ]
            indice, medio, anular, menique = dedos_estirados

            if indice and not medio and not anular and not menique:
                poder_gesto = "apuntar"
            elif indice and not medio and not anular and menique:
                poder_gesto = "rock"
            elif medio and not indice and not anular and not menique:
                poder_gesto = "dedo_medio"
            elif all(dedos_estirados):
                poder_gesto = "mano_abierta"
            elif indice and medio and not anular and not menique:
                poder_gesto = "victoria"
            elif not any(dedos_estirados):
                poder_gesto = "puno_cerrado"
            else:
                dist_ok = calcular_distancia(hand_landmarks[4], hand_landmarks[8])
                if dist_ok < 0.04 and medio:
                    poder_gesto = "gesto_ok"

        # ==========================================
        # MANO IZQUIERDA (Volante, Pivote, E y F)
        # ==========================================
        else:
            dedos_estirados_izq = [
                hand_landmarks[8].y < hand_landmarks[6].y,
                hand_landmarks[12].y < hand_landmarks[10].y,
                hand_landmarks[16].y < hand_landmarks[14].y,
                hand_landmarks[20].y < hand_landmarks[18].y
            ]
            indice_i, medio_i, anular_i, menique_i = dedos_estirados_izq
            
            puño_volante = not any(dedos_estirados_izq)
            mano_abierta = all(dedos_estirados_izq)
            
            pos_x = hand_landmarks[9].x
            pos_y = hand_landmarks[9].y
            
            dist_ok_izq = calcular_distancia(hand_landmarks[4], hand_landmarks[8])
            
            # --- MODO NUEVO 1: Gesto OK (Tecla E) ---
            if dist_ok_izq < 0.04 and medio_i:
                movimiento_gesto = "interactuar_e"
                camara_vertical = "centro"
                
            # --- MODO NUEVO 2: Tres dedos (Tecla F - Cubo de Hielo) ---
            elif indice_i and medio_i and anular_i and not menique_i:
                movimiento_gesto = "cubo_hielo_f"
                camara_vertical = "centro"
                
            # --- MODO 3: PUÑO CERRADO (Conducción) ---
            elif puño_volante:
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
                    
            # --- MODO 4: MANO ABIERTA (Pivote en seco) ---
            elif mano_abierta:
                if pos_x < 0.18:
                    movimiento_gesto = "girar_seco_izq"
                elif pos_x > 0.32:
                    movimiento_gesto = "girar_seco_der"
                else:
                    movimiento_gesto = "quieto"

                camara_vertical = "centro"
            
            # --- MODO 5: RELAJADO (Detenido) ---
            else:
                movimiento_gesto = "quieto"
                camara_vertical = "centro"

    return poder_gesto, movimiento_gesto, camara_vertical