# SOINU Festival · app Android

App Android (Java + XML) del festival, con la misma estética que la web.

- `SoinuFestival.apk`: el APK de depuración, listo para instalar.
- `SoinuFestival/`: el proyecto. En Android Studio, File → Open → esta carpeta.

Lee las entradas de la API de la web (`GET /api/entradas`) y compra con `POST /api/compras`.
Si la web no responde, enseña entradas de ejemplo.

## Probarla

1. Arranca la web: `uvicorn main:app --reload` (puerto 8000).
2. Abre la app en el emulador. La primera vez pide permiso de red local (Android 17): **Permitir**.

En el emulador, el PC es `10.0.2.2`. En un móvil de verdad, cambia `BASE` en
`app/src/main/java/com/example/soinufestival/datos/Api.java` por la IP del PC en la wifi
y añádela en `app/src/main/res/xml/network_security_config.xml`.
