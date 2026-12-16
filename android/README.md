# SOINU Festival · app Android

App Android (Java + XML) del festival, con la misma estética que la web.

- `SoinuFestival.apk`: el APK de depuración, listo para instalar.
- `SoinuFestival/`: el proyecto. En Android Studio, File → Open → esta carpeta.

Lee las entradas de la API de la web (`GET /api/entradas`) y compra con `POST /api/compras`.
Si la web no responde, enseña entradas de ejemplo.

## Probarla

1. Arranca la web escuchando en toda la red, no solo en el ordenador:

   ```
   uvicorn main:app --reload --host 0.0.0.0
   ```

   La primera vez Windows pregunta si deja a Python usar la red: hay que permitirlo
   (en «Redes privadas» o en la del aula).
2. Abre la app. La primera vez pide permiso de red local (Android 17): **Permitir**.
3. Si no conecta, ve a **Info → Conexión con la web**, escribe la IP del ordenador
   (en Windows: `ipconfig`, «Dirección IPv4») y pulsa **Guardar y probar**.
   El móvil tiene que estar en la misma red que el ordenador.

En el emulador la app usa sola `http://10.0.2.2:8000` (el ordenador visto desde el emulador).
En un móvil empieza con `http://172.16.2.113:8000` (el ordenador de clase de Eder).
