package com.example.soinufestival;

import android.content.Context;
import android.graphics.LinearGradient;
import android.graphics.Shader;
import android.text.SpannableString;
import android.text.Spanned;
import android.text.style.ForegroundColorSpan;
import android.text.style.RelativeSizeSpan;
import android.util.TypedValue;
import android.widget.TextView;

import androidx.core.content.ContextCompat;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

/** Los «toques» de la web que en Android no salen solo con XML: letras con degradado, precios, fechas… */
public final class Estilo {

    private Estilo() { }

    /** Rellena las letras con un degradado de izquierda a derecha (como el «SOINU» de la web). */
    public static void degradado(TextView texto, int colorInicio, int colorFin) {
        texto.post(() -> {
            float ancho = texto.getPaint().measureText(texto.getText().toString());
            texto.getPaint().setShader(new LinearGradient(0, 0, Math.max(ancho, 1), 0,
                    colorInicio, colorFin, Shader.TileMode.CLAMP));
            texto.invalidate();
        });
    }

    public static void degradadoSoinu(TextView texto) {
        Context c = texto.getContext();
        degradado(texto, color(c, R.color.rosa), color(c, R.color.naranja));
    }

    /** «25 €», con el símbolo pequeño y gris, como .precio small de la web. */
    public static CharSequence precio(Context c, int euros) {
        String texto = euros + " €";
        SpannableString s = new SpannableString(texto);
        int inicio = texto.length() - 1;
        s.setSpan(new RelativeSizeSpan(0.45f), inicio, texto.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        s.setSpan(new ForegroundColorSpan(color(c, R.color.suave)), inicio, texto.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        return s;
    }

    /** El color de cada tarjeta de entrada, en el mismo orden que la web: coral, ámbar, verde, azul. */
    public static int colorDeEntrada(Context c, int posicion) {
        int[] colores = {R.color.rosa, R.color.naranja, R.color.violeta, R.color.cian};
        return color(c, colores[posicion % colores.length]);
    }

    /** El color de un día del cartel ("rosa", "naranja" o "cian"). */
    public static int colorDeDia(Context c, String nombre) {
        switch (nombre) {
            case "naranja": return color(c, R.color.naranja);
            case "cian": return color(c, R.color.cian);
            default: return color(c, R.color.rosa);
        }
    }

    /** «2026-12-16T13:05:00» → «16/12/2026 13:05» */
    public static String fecha(String iso) {
        try {
            return LocalDateTime.parse(iso).format(DateTimeFormatter.ofPattern("dd/MM/yyyy HH:mm"));
        } catch (RuntimeException e) {
            return iso;
        }
    }

    public static int color(Context c, int id) {
        return ContextCompat.getColor(c, id);
    }

    public static int dp(Context c, float dp) {
        return Math.round(TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, dp, c.getResources().getDisplayMetrics()));
    }
}
