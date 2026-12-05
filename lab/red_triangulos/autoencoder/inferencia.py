import torch
import matplotlib.pyplot as plt
from generadores import dataset as ds
from . import modelo as mod
import numpy as np
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

def cargar_modelo_entrenado(dir_modelos: Path, id_modelo: str) -> mod.Autoencoder:
    # Cargar el modelo entrenado. Ej actual de id "autoencoder_latente_16_v9.pth"
    try:
        model = mod.Autoencoder()
        path_pesos = dir_modelos/id_modelo
        model.load_state_dict(
            torch.load(path_pesos, weights_only=True)
        )
        return model
    except FileNotFoundError:
        logger.exception("No se encontró el archivo de pesos: %s", path_pesos)
        raise

def ejecutar_inferencia(model: mod.Autoencoder,
                        semilla: int,
                        cant_imagenes: int,
                        dim_x: int,
                        dim_y: int) -> list[tuple[torch.Tensor, torch.Tensor]]:
    '''
    devuelve las imagenes reconstruidas junto a la imagen original
    '''
    model.eval()

    salida = []
    np.random.seed(semilla)
    dataset = ds.crear_dataset(cant_imagenes, dim_x, dim_y)
    triangulo = ds.dataset_normalizado(dataset)

    with torch.inference_mode(): # no calcula gradientes
        print("---------------------------------")
        for i in range(cant_imagenes):
            # Ejecutar inferencia
            reconstruccion_i = model(triangulo[i])
            salida.append((triangulo[i], reconstruccion_i))
            logger.info(f"inferencia {i}/{cant_imagenes}")
        print("---------------------------------")
    return salida


def preparar_visualizar_imagenes(salida: list[tuple[torch.Tensor, torch.Tensor]],
                                 dir_salida_modelo: Path,
                                 id_modelo: str,
                                 dim_x: int,
                                 dim_y: int) -> None:
    
    nombre_modelo = Path(id_modelo).stem
    dir_salida_modelo.mkdir(parents=True, exist_ok=True)

    for i, (original_tensor, reconstruccion_tensor) in enumerate(salida):
        # Preparar las imágenes
        original = original_tensor.reshape(dim_x, dim_y).cpu().numpy()
        resultado = reconstruccion_tensor.reshape(dim_x, dim_y).cpu().numpy()
        # Visualizar
        fig, axes = plt.subplots(1, 2)
        
        fig.suptitle(nombre_modelo)

        axes[0].imshow(original, cmap="gray", vmin=0, vmax=1)
        axes[0].set_title("Original")

        axes[1].imshow(resultado, cmap="gray", vmin=0, vmax=1)
        axes[1].set_title(f"Reconstrucción {i}")

        fig.savefig(dir_salida_modelo/f"reconstruccion_{nombre_modelo}_{i}.png")

        plt.close(fig)
    logger.info("reconstruccion finalizada")