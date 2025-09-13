# Demo JWT con Expiración y Validación (Python + Tkinter)

Este proyecto es una **aplicación gráfica en Python** que permite crear y validar **JSON Web Tokens (JWT)** con una expiración corta.  
Fue diseñado como práctica para demostrar:

- Creación de un JWT firmado con una clave secreta.
- Inclusión de información: **Carnet, Nombre, Curso y Sección**.
- Validación del token con clave correcta e incorrecta.
- Expiración automática del token con un **contador regresivo**.
- Prueba de validación en tiempo real mediante una ventana adicional.

## Requisitos

- Python 3.8 o superior
- Librerías necesarias:
  ```bash
  pip install pyjwt
  ```

## Ejecución (Interfaz gráfica)

```bash
python app_jwt_gui.py
```

## Ejecución (Consola)

```bash
python main.py --carne 202312345 --nombre "José Alexander Sey Sirin" --curso "Seguridad Ofensiva" --seccion "A" --secret "clave_correcta_UMG_2025" --wrong-secret "otra_clave" --exp-seg 5
```

Este flujo genera un JWT de **5 segundos**, lo valida con clave correcta, falla con clave incorrecta y finalmente expira.

## Uso de la Interfaz gráfica

1. Completa los campos de Carnet, Nombre, Curso, Sección y Clave Secreta.
2. Define la expiración en segundos.
3. Haz clic en **Generar Token**: se muestra el JWT, el payload y el contador regresivo.
4. Haz clic en **Probar Clave…**:
   - Clave correcta → Válido
   - Clave incorrecta → Firma inválida
   - Token vencido → Expirado
5. Usa **Validar (rápido)** para comprobar directamente con la clave del formulario.
6. **Reset** limpia el estado de la aplicación.

## Ejemplo de demostración en clase

1. Generar un token con expiración de 5 segundos.
2. Validar con la clave correcta → **Válido**.
3. Validar con una clave incorrecta → **Firma inválida**.
4. Esperar a que expire → **Expirado**.

## Personalización

Valores por defecto en `app_jwt_gui.py`:

```python
self.var_carne = tk.StringVar(value="1990-21-2784")
self.var_nombre = tk.StringVar(value="José Alexander Sey Sirin")
self.var_curso = tk.StringVar(value="Seguridad")
self.var_seccion = tk.StringVar(value="A")
self.var_secret = tk.StringVar(value="clave_correcta_UMG_2025")
self.var_exp = tk.IntVar(value=20)
```
