# Intervenciones Empresariales · Cifras públicas

Página estática con las cifras agregadas de la estrategia de Intervenciones Empresariales de Uniempresarial, por periodo y programa académico. **No contiene nombres de empresas, NIT ni datos de personas.**

## Cómo se actualiza

1. Cada noche (02:00, hora de Colombia), el flujo de Power Automate `IE_19_EstadisticasPublicas` recalcula la lista de SharePoint `EstadisticasPublicas`.
2. Al terminar, envía las cifras a este repositorio con un evento `repository_dispatch` de tipo `estadisticas`.
3. La acción `.github/workflows/actualizar-datos.yml` valida la carga con `scripts/guardar_datos.py` y publica `data.json`.
   - **Qué acepta el validador:** solo periodo, programa y cinco números enteros por fila.
   - **Qué hace si no:** si la carga trae cualquier otro campo, la acción falla y no publica nada.
4. GitHub Pages vuelve a publicar la página con el nuevo `data.json`.

## Archivos

| Archivo | Para qué |
| --- | --- |
| `index.html` | La página. HTML, CSS y JavaScript sin dependencias externas |
| `data.json` | Las cifras. Lo escribe la acción; no se edita a mano |
| `scripts/guardar_datos.py` | Validador |
| `.github/workflows/actualizar-datos.yml` | Recibe el evento y publica |

## Ver la página en local

```
python -m http.server 8000
```

Luego abrir `http://127.0.0.1:8000/`. Abrir `index.html` directamente no funciona: el navegador no deja leer `data.json` desde un archivo local.
