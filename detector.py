# detector.py
from typing import Any

def obtener_nombre_gesto(resultados: Any) -> str:
    """
    Determina el gesto de la mano basado en la posición de los dedos.
    Retorna el nombre de la llave del meme correspondiente.
    """
    if not resultados.hand_landmarks:
        return "meme1"

    mano = resultados.hand_landmarks[0]

    # Comparamos la punta del dedo (tip) con la articulación intermedia (pip)
    dedos_levantados = [
        mano[8].y < mano[6].y,   # Índice
        mano[12].y < mano[10].y, # Medio
        mano[16].y < mano[14].y, # Anular
        mano[20].y < mano[18].y  # Meñique
    ]
    
    indice, medio, anular, menique = dedos_levantados

    # 1. Puño (Ningún dedo arriba) -> meme2
    if not any(dedos_levantados): 
        return "meme2"
    
    # 2. Amor y Paz (Índice y Medio arriba) -> meme5
    if indice and medio and not (anular or menique): 
        return "meme5"
    
    # 3. Apuntar (Solo índice arriba) -> meme4
    if indice and not any([medio, anular, menique]): 
        return "meme4"
    
    # 4. Gesto "3" (Índice, Medio y Anular arriba) -> meme3
    if indice and medio and anular and not menique: 
        return "meme3"

    # Por defecto, volvemos a la expresión neutra
    return "meme1"