# Teams Status Automator (MST-API) | WIP!!!

*[English](README-en.md) | [日本語](README-jp.md)*

¡Mantén tu estado de Microsoft Teams sincronizado con tu horario de la vida real de forma automática!

Este proyecto es un sistema automatizado que actualiza el mensaje de estado en Microsoft Teams según un horario definido. Utiliza una arquitectura modular separando la lógica de decisión, de la ejecución, lo que le permite funcionar en la nube sin necesidad de API Keys de administrador de Office 365 ni Microsoft Graph API.

## Arquitectura
El proyecto consta de 3 partes:
1. **Fake API (`api.py`)**: Calcula qué estado deberías tener en este momento basado en tu horario, zona horaria, y festivos.
2. **Schedules (`schedules.py`)**: Archivo de configuración que contiene tu horario de disponibilidad por días de la semana y fechas festivas.
3. **Teams Client (`teams_client.py`)**: Un bot de Playwright que abre Teams en un navegador *headless*, y hace una simulación para actualizar tu mensaje de estado con la información que le da la Fake API.

---

## Cómo usar este proyecto

Cualquier persona puede tener este sistema funcionando 24/7 sin mantener un servidor encendido utilizando los contenedores de GitHub Actions. Sigue estos pasos:

### 1. Haz Fork de este repositorio
Haz clic en el botón **"Fork"** en la parte superior derecha de esta página para copiar este proyecto a tu propia cuenta de GitHub.

### 2. Configura tu Horario (`schedules.py`)
Clona tu Fork en tu computadora o edita el archivo `schedules.py` directamente en GitHub.
Los días de la semana son representados por números, donde `0` es Lunes y `6` es Domingo.
Ajusta las horas de tus bloques (en formato 24 horas `HH:MM`).

### 3. Genera tu Sesión de Teams
El bot necesita acceder a tu cuenta de Teams, pero no guardará tus credenciales. Esto se trabaja en una Sesión temporal.
1. Ejecuta localmente en tu computadora lo siguiente:
   ```bash
   pip install playwright
   playwright install chromium
   python save_session.py
   ```
2. Se abrirá un navegador. Inicia sesión en tu cuenta de Microsoft Teams (con tu 2FA si es necesario).
3. Una vez iniciada la sesión completamente, cierra la ventana del navegador manualmente.
4. Se habrá creado un archivo llamado `session.json` en tu carpeta.
> **⚠️ RECOMENDACION:** Nunca subas el archivo `session.json` a GitHub en tus Commits. Asegúrate de que `.gitignore` lo esté implementando correctamente.

### 4. Configura el Secret en GitHub
Para que GitHub Actions pueda usar tu sesión de forma segura:
1. Abre tu repositorio en GitHub.
2. Ve a **Settings > Secrets and variables > Actions**.
3. Haz clic en **New repository secret**.
4. En el nombre, pon **exactamente** `SESSION_JSON`.
5. En el valor, abre tu archivo `session.json` que generaste en el paso 3, copia absolutamente todo el texto y pégalo.
6. Guarda el Secret.

### 5. Configurar Zona Horaria (Opcional)
Por defecto, la API usa la zona horaria `America/Bogota`. Puedes cambiar esto editando las variables de entorno en `.github/workflows/status.yml` y agregando el `TIMEZONE` en el paso que inicia la Fake API o modificando el archivo `.env` si corres todo de manera local.

---

## Uso Local y Lua

También puedes utilizar la API para cosas fuera de Teams (ej. Mostrar tu estado en un Widget de escritorio vía Lua o Discord RPC).
Simplemente corre:
```bash
uvicorn api:app --reload
```
Y haz una petición GET a `http://127.0.0.1:8000/status`. Obtendrás un Payload en JSON y un gato ASCII dentro de tu estado.