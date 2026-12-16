package com.example.soinufestival.datos;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Habla con la API JSON de la web de SOINU (soinu-equipo-2, arrancada con uvicorn).
 * La red nunca va en el hilo principal: cada llamada se hace en segundo plano
 * y la respuesta vuelve al hilo principal para poder tocar la pantalla.
 */
public final class Api {

    /** 10.0.2.2 es «el ordenador» visto desde el emulador de Android. */
    private static final String EN_EMULADOR = "http://10.0.2.2:8000";
    /** En un móvil de verdad, la IP del ordenador en la red del aula. Se puede cambiar en Info. */
    private static final String EN_MOVIL = "http://172.16.2.113:8000";

    private static final String PREFERENCIAS = "soinu";
    private static final String CLAVE_SERVIDOR = "servidor";

    private static String base = EN_EMULADOR;

    private static final int ESPERA_MS = 5000;
    private static final ExecutorService SEGUNDO_PLANO = Executors.newSingleThreadExecutor();
    private static final Handler PRINCIPAL = new Handler(Looper.getMainLooper());

    private Api() { }

    // ---------- La dirección del servidor ----------

    /** Lee la dirección guardada; si no hay ninguna, usa la del emulador o la del móvil. */
    public static void iniciar(Context contexto) {
        SharedPreferences p = contexto.getSharedPreferences(PREFERENCIAS, Context.MODE_PRIVATE);
        base = p.getString(CLAVE_SERVIDOR, esEmulador() ? EN_EMULADOR : EN_MOVIL);
    }

    public static String base() {
        return base;
    }

    /** Guarda la dirección que escribe el usuario. Acepta «172.16.2.113», «172.16.2.113:8000» o la URL entera. */
    public static String cambiarBase(Context contexto, String escrita) {
        String s = escrita.trim();
        while (s.endsWith("/")) s = s.substring(0, s.length() - 1);
        if (!s.startsWith("http://") && !s.startsWith("https://")) s = "http://" + s;
        String sinEsquema = s.substring(s.indexOf("://") + 3);
        if (!sinEsquema.contains(":")) s = s + ":8000";
        base = s;
        contexto.getSharedPreferences(PREFERENCIAS, Context.MODE_PRIVATE)
                .edit().putString(CLAVE_SERVIDOR, s).apply();
        return s;
    }

    private static boolean esEmulador() {
        return Build.FINGERPRINT.contains("generic") || Build.FINGERPRINT.contains("emulator")
                || Build.MODEL.contains("sdk_gphone") || Build.PRODUCT.contains("sdk");
    }

    public interface Respuesta<T> {
        void bien(T datos);
        void mal(String mensaje);
    }

    /** GET /api/entradas */
    public static void entradas(Respuesta<List<Entrada>> respuesta) {
        SEGUNDO_PLANO.execute(() -> {
            try {
                Resultado r = pedir("GET", "/api/entradas", null);
                if (r.codigo != 200) throw new IOException("Código " + r.codigo);
                JSONArray lista = new JSONArray(r.cuerpo);
                List<Entrada> entradas = new ArrayList<>();
                for (int i = 0; i < lista.length(); i++) {
                    entradas.add(Entrada.desdeJson(lista.getJSONObject(i)));
                }
                PRINCIPAL.post(() -> respuesta.bien(entradas));
            } catch (IOException | JSONException e) {
                Log.w("SoinuApi", "GET /api/entradas falló", e);
                PRINCIPAL.post(() -> respuesta.mal(sinConexion()));
            }
        });
    }

    /** POST /api/compras. Responde 201 con la compra, 422 si los datos están mal o 409 si no quedan plazas. */
    public static void comprar(int tipoId, int cantidad, String nombre, String correo, Respuesta<Compra> respuesta) {
        SEGUNDO_PLANO.execute(() -> {
            try {
                JSONObject cuerpo = new JSONObject()
                        .put("tipo_id", tipoId).put("cantidad", cantidad)
                        .put("nombre", nombre).put("correo", correo);
                Resultado r = pedir("POST", "/api/compras", cuerpo.toString());
                if (r.codigo == 201) {
                    Compra compra = Compra.desdeJson(new JSONObject(r.cuerpo));
                    PRINCIPAL.post(() -> respuesta.bien(compra));
                } else {
                    String mensaje = mensajeDeError(r);
                    PRINCIPAL.post(() -> respuesta.mal(mensaje));
                }
            } catch (IOException | JSONException e) {
                Log.w("SoinuApi", "POST /api/compras falló", e);
                PRINCIPAL.post(() -> respuesta.mal(sinConexion() + " No se ha hecho ninguna compra."));
            }
        });
    }

    public static String sinConexion() {
        return "No hay conexión con la web de SOINU (" + base + "). ¿Está uvicorn en marcha? "
                + "Puedes cambiar la dirección en Info.";
    }

    /** FastAPI manda {"detail": "texto"} en los 409 y 404, y {"detail": [lista]} cuando falla la validación. */
    private static String mensajeDeError(Resultado r) {
        try {
            Object detalle = new JSONObject(r.cuerpo).get("detail");
            if (detalle instanceof String) return (String) detalle;
        } catch (JSONException ignorada) {
            // si no se entiende la respuesta, mensaje genérico
        }
        return "Revisa los datos: nombre de 2 a 60 letras y un correo válido.";
    }

    // ---------- La petición HTTP ----------

    private static class Resultado {
        final int codigo;
        final String cuerpo;

        Resultado(int codigo, String cuerpo) {
            this.codigo = codigo;
            this.cuerpo = cuerpo;
        }
    }

    private static Resultado pedir(String metodo, String ruta, String json) throws IOException {
        HttpURLConnection con = (HttpURLConnection) new URL(base + ruta).openConnection();
        try {
            con.setRequestMethod(metodo);
            con.setConnectTimeout(ESPERA_MS);
            con.setReadTimeout(ESPERA_MS);
            con.setRequestProperty("Accept", "application/json");
            if (json != null) {
                con.setDoOutput(true);
                con.setRequestProperty("Content-Type", "application/json; charset=utf-8");
                try (OutputStream salida = con.getOutputStream()) {
                    salida.write(json.getBytes(StandardCharsets.UTF_8));
                }
            }
            int codigo = con.getResponseCode();
            InputStream entrada = codigo >= 400 ? con.getErrorStream() : con.getInputStream();
            return new Resultado(codigo, leer(entrada));
        } finally {
            con.disconnect();
        }
    }

    private static String leer(InputStream entrada) throws IOException {
        if (entrada == null) return "";
        try (InputStream in = entrada) {
            ByteArrayOutputStream bytes = new ByteArrayOutputStream();
            byte[] trozo = new byte[4096];
            int n;
            while ((n = in.read(trozo)) != -1) bytes.write(trozo, 0, n);
            return bytes.toString(StandardCharsets.UTF_8.name());
        }
    }
}
