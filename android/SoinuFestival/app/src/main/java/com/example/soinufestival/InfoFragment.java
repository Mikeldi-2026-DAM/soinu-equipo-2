package com.example.soinufestival;

import android.graphics.Typeface;
import android.os.Bundle;
import android.text.SpannableString;
import android.text.Spanned;
import android.text.style.StyleSpan;
import android.transition.TransitionManager;
import android.view.Gravity;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.text.InputType;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;

import com.example.soinufestival.databinding.FragmentPaginaBinding;
import com.example.soinufestival.datos.Api;
import com.example.soinufestival.datos.Entrada;
import com.google.android.material.card.MaterialCardView;

import java.util.List;

/** «Antes de subir»: horarios, cómo llegar, qué llevar y preguntas frecuentes (lo mismo que /info de la web). */
public class InfoFragment extends Fragment implements MainActivity.ArribaDelTodo {

    private FragmentPaginaBinding binding;

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater, @Nullable ViewGroup container, @Nullable Bundle savedInstanceState) {
        binding = FragmentPaginaBinding.inflate(inflater, container, false);
        return binding.getRoot();
    }

    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        binding.titulo.setText("Antes de subir");
        binding.subtitulo.setText("Todo lo que necesitas saber para disfrutar los tres días sin sorpresas.");

        LinearLayout horarios = caja("🕔", "Horarios");
        fila(horarios, "Puertas", "17:30");
        fila(horarios, "Primer concierto", "18:00");
        fila(horarios, "Último concierto", "hacia las 03:30");
        fila(horarios, "Cierre del recinto", "04:00");
        parrafo(horarios, "Con la pulsera puedes salir y volver a entrar el mismo día las veces que quieras.");

        LinearLayout llegar = caja("🚌", "Cómo llegar");
        punto(llegar, "•", R.color.rosa, "Lanzadera desde el centro:", " cada 10 minutos de 17:00 a 04:30. Ida y vuelta, 3 €.");
        punto(llegar, "•", R.color.rosa, "Andando:", " unos 40 minutos de subida por el camino del monte, señalizado y con luz por la noche.");
        punto(llegar, "•", R.color.rosa, "En bici:", " aparcamiento vigilado y gratuito junto a la entrada.");
        punto(llegar, "•", R.color.rosa, "En coche:", " arriba no hay sitio para aparcar. Deja el coche abajo y sube en la lanzadera.");

        LinearLayout llevar = caja("🎒", "Qué llevar");
        punto(llevar, "✔", R.color.verde, null, "La entrada en el móvil y el DNI");
        punto(llevar, "✔", R.color.verde, null, "Chubasquero: en el monte el tiempo cambia rápido");
        punto(llevar, "✔", R.color.verde, null, "Crema solar y gorra para las primeras horas");
        punto(llevar, "✔", R.color.verde, null, "Una botella vacía: hay fuentes de agua gratis");
        punto(llevar, "✘", R.color.error, null, "Vidrio, latas ni comida de fuera");
        punto(llevar, "✘", R.color.error, null, "Sillas, paraguas grandes ni drones");

        LinearLayout limpio = caja("♻️", "Monte limpio");
        parrafo(limpio, "Usamos vasos reutilizables: el primero cuesta 1 € y te lo devolvemos al dejarlo en cualquier barra.");
        parrafo(limpio, "Dentro se paga con la pulsera, que recargas en la entrada o en la web. Lo que no gastes te lo devolvemos después del festival.");

        TextView tituloFaq = new TextView(requireContext());
        tituloFaq.setTextAppearance(R.style.Soinu_Titulo);
        tituloFaq.setTextSize(22);
        tituloFaq.setText("Preguntas frecuentes");
        LinearLayout.LayoutParams lpFaq = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lpFaq.topMargin = Estilo.dp(requireContext(), 14);
        lpFaq.bottomMargin = Estilo.dp(requireContext(), 12);
        binding.contenido.addView(tituloFaq, lpFaq);

        LinearLayout faq = caja(null, null);
        pregunta(faq, "¿Pueden venir menores?", "A partir de 16 años, con una autorización firmada por su madre, padre o tutor. Los menores de 16 pueden entrar acompañados de un adulto responsable.");
        pregunta(faq, "¿Qué pasa si llueve?", "El festival sigue con lluvia. Solo se pararía un concierto si hubiera tormenta eléctrica, y se recuperaría más tarde si da tiempo.");
        pregunta(faq, "¿Puedo cambiar el día de mi entrada?", "Sí. Las entradas de un día no tienen día fijo: eliges cuál usar al entrar.");
        pregunta(faq, "¿Me devolvéis el dinero si no puedo ir?", "Hasta 30 días antes del festival te devolvemos el importe entero. Después ya no, pero puedes pasar la entrada a otra persona cambiando el nombre.");
        pregunta(faq, "¿Cómo es la zona accesible?", "Una plataforma elevada frente al escenario Monte, con rampa, aseos adaptados al lado y sitio para el acompañante, que entra gratis.");

        botones();
        servidor();
    }

    @Override
    public void onDestroyView() {
        super.onDestroyView();
        binding = null;
    }

    // ---------- Piezas ----------

    /** Una caja blanca semitransparente con su título; devuelve dónde meter el contenido. */
    private LinearLayout caja(@Nullable String icono, @Nullable String titulo) {
        MaterialCardView tarjeta = new MaterialCardView(requireContext(), null, 0);
        tarjeta.setCardBackgroundColor(Estilo.color(requireContext(), R.color.caja));
        tarjeta.setRadius(Estilo.dp(requireContext(), 19));
        tarjeta.setStrokeColor(Estilo.color(requireContext(), R.color.linea));
        tarjeta.setStrokeWidth(Estilo.dp(requireContext(), 1));
        tarjeta.setCardElevation(0);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lp.bottomMargin = Estilo.dp(requireContext(), 14);

        LinearLayout dentro = new LinearLayout(requireContext());
        dentro.setOrientation(LinearLayout.VERTICAL);
        int p = Estilo.dp(requireContext(), 20);
        dentro.setPadding(p, titulo == null ? Estilo.dp(requireContext(), 4) : p, p, titulo == null ? Estilo.dp(requireContext(), 4) : Estilo.dp(requireContext(), 12));
        if (titulo != null) {
            TextView t = new TextView(requireContext());
            t.setTextAppearance(R.style.Soinu_Titulo);
            t.setTextSize(18);
            t.setText(icono + "  " + titulo);
            t.setPadding(0, 0, 0, Estilo.dp(requireContext(), 12));
            dentro.addView(t);
        }
        tarjeta.addView(dentro);
        binding.contenido.addView(tarjeta, lp);
        return dentro;
    }

    /** Dato y valor en la misma línea, como el <dl> de la web. */
    private void fila(LinearLayout caja, String dato, String valor) {
        LinearLayout f = new LinearLayout(requireContext());
        f.setOrientation(LinearLayout.HORIZONTAL);
        f.setPadding(0, Estilo.dp(requireContext(), 4), 0, Estilo.dp(requireContext(), 4));
        TextView d = texto(dato, R.color.suave, 15);
        TextView v = texto(valor, R.color.tinta, 15);
        v.setTypeface(getResources().getFont(R.font.inter_medium));
        v.setGravity(Gravity.END);
        f.addView(d, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        f.addView(v);
        caja.addView(f);
    }

    private void parrafo(LinearLayout caja, String texto) {
        TextView t = texto(texto, R.color.tinta, 15);
        t.setLineSpacing(0, 1.2f);
        t.setPadding(0, Estilo.dp(requireContext(), 6), 0, Estilo.dp(requireContext(), 6));
        caja.addView(t);
    }

    /** Una línea de lista con su marca (•, ✔ o ✘) y, si hace falta, el principio en negrita. */
    private void punto(LinearLayout caja, String marca, int colorMarca, @Nullable String negrita, String resto) {
        LinearLayout f = new LinearLayout(requireContext());
        f.setOrientation(LinearLayout.HORIZONTAL);
        f.setPadding(0, Estilo.dp(requireContext(), 5), 0, Estilo.dp(requireContext(), 5));
        TextView m = texto(marca, colorMarca, 15);
        m.setTypeface(getResources().getFont(R.font.inter_bold));
        m.setMinWidth(Estilo.dp(requireContext(), 22));

        String todo = (negrita == null ? "" : negrita) + resto;
        SpannableString s = new SpannableString(todo);
        if (negrita != null) s.setSpan(new StyleSpan(Typeface.BOLD), 0, negrita.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        TextView t = texto("", R.color.tinta, 15);
        t.setText(s);
        t.setLineSpacing(0, 1.15f);

        f.addView(m);
        f.addView(t, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        caja.addView(f);
    }

    /** Pregunta que se abre y se cierra al tocarla, como <details> en la web. */
    private void pregunta(LinearLayout caja, String pregunta, String respuesta) {
        if (caja.getChildCount() > 0) {
            View linea = new View(requireContext());
            linea.setBackgroundColor(Estilo.color(requireContext(), R.color.linea));
            caja.addView(linea, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, Estilo.dp(requireContext(), 1)));
        }
        LinearLayout bloque = new LinearLayout(requireContext());
        bloque.setOrientation(LinearLayout.VERTICAL);
        int v = Estilo.dp(requireContext(), 14);
        bloque.setPadding(0, v, 0, v);

        LinearLayout cabecera = new LinearLayout(requireContext());
        cabecera.setOrientation(LinearLayout.HORIZONTAL);
        cabecera.setGravity(Gravity.CENTER_VERTICAL);
        TextView p = texto(pregunta, R.color.tinta, 16);
        p.setTypeface(getResources().getFont(R.font.inter_bold));
        TextView signo = texto("+", R.color.rosa, 22);
        signo.setTypeface(getResources().getFont(R.font.unbounded_bold));
        cabecera.addView(p, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        cabecera.addView(signo);

        TextView r = texto(respuesta, R.color.suave, 15);
        r.setLineSpacing(0, 1.2f);
        r.setPadding(0, Estilo.dp(requireContext(), 8), 0, 0);
        r.setVisibility(View.GONE);

        bloque.addView(cabecera);
        bloque.addView(r);
        bloque.setClickable(true);
        bloque.setFocusable(true);
        bloque.setOnClickListener(x -> {
            TransitionManager.beginDelayedTransition(binding.contenido);
            boolean abrir = r.getVisibility() != View.VISIBLE;
            r.setVisibility(abrir ? View.VISIBLE : View.GONE);
            signo.setText(abrir ? "−" : "+");
        });
        caja.addView(bloque);
    }

    private void botones() {
        LinearLayout fila = new LinearLayout(requireContext());
        fila.setOrientation(LinearLayout.HORIZONTAL);
        fila.setPadding(0, Estilo.dp(requireContext(), 8), 0, 0);

        TextView comprar = new TextView(requireContext(), null, 0, R.style.Soinu_Boton);
        comprar.setText("Comprar entradas");
        comprar.setOnClickListener(v -> ((MainActivity) requireActivity()).irAEntradas());
        TextView cartel = new TextView(requireContext(), null, 0, R.style.Soinu_Boton_Secundario);
        cartel.setText("Ver el cartel");
        cartel.setOnClickListener(v -> ((MainActivity) requireActivity()).irACartel());

        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lp.setMarginEnd(Estilo.dp(requireContext(), 10));
        fila.addView(comprar, lp);
        fila.addView(cartel);
        binding.contenido.addView(fila);
    }

    /** Dónde está la web: en clase la IP del ordenador cambia, así que se puede escribir aquí. */
    private void servidor() {
        View hueco = new View(requireContext());
        binding.contenido.addView(hueco, new LinearLayout.LayoutParams(1, Estilo.dp(requireContext(), 24)));

        LinearLayout caja = caja("🔌", "Conexión con la web");
        parrafo(caja, "La app pide las entradas a la web de SOINU. Escribe la IP del ordenador donde está "
                + "uvicorn (con --host 0.0.0.0) y pulsa «Guardar y probar». El móvil tiene que estar en la misma red.");

        EditText campo = new EditText(requireContext(), null, 0, R.style.Soinu_Campo);
        campo.setText(Api.base());
        campo.setHint("http://172.16.2.113:8000");
        campo.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        campo.setImeOptions(EditorInfo.IME_ACTION_DONE);
        LinearLayout.LayoutParams lpCampo = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lpCampo.topMargin = Estilo.dp(requireContext(), 8);
        caja.addView(campo, lpCampo);

        TextView estado = texto("", R.color.suave, 14);
        estado.setPadding(0, Estilo.dp(requireContext(), 10), 0, 0);

        TextView probar = new TextView(requireContext(), null, 0, R.style.Soinu_Boton);
        probar.setText("Guardar y probar");
        LinearLayout.LayoutParams lpBoton = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lpBoton.topMargin = Estilo.dp(requireContext(), 12);
        caja.addView(probar, lpBoton);
        caja.addView(estado);

        Runnable guardar = () -> {
            String direccion = Api.cambiarBase(requireContext(), campo.getText().toString());
            campo.setText(direccion);
            InputMethodManager teclado = requireContext().getSystemService(InputMethodManager.class);
            teclado.hideSoftInputFromWindow(campo.getWindowToken(), 0);
            estado.setTextColor(Estilo.color(requireContext(), R.color.suave));
            estado.setText("Probando " + direccion + "…");
            Api.entradas(new Api.Respuesta<List<Entrada>>() {
                @Override
                public void bien(List<Entrada> entradas) {
                    if (binding == null) return;
                    estado.setTextColor(Estilo.color(requireContext(), R.color.verde));
                    estado.setText("✔ Conectado: " + entradas.size() + " tipos de entrada a la venta.");
                }

                @Override
                public void mal(String mensaje) {
                    if (binding == null) return;
                    estado.setTextColor(Estilo.color(requireContext(), R.color.error));
                    estado.setText("✘ No responde " + direccion + ". Comprueba la IP, que uvicorn "
                            + "esté con --host 0.0.0.0 y que el móvil esté en la misma red.");
                }
            });
        };
        probar.setOnClickListener(v -> guardar.run());
        campo.setOnEditorActionListener((v, accion, evento) -> {
            if (accion == EditorInfo.IME_ACTION_DONE) { guardar.run(); return true; }
            return false;
        });
    }

    private TextView texto(String s, int color, float sp) {
        TextView t = new TextView(requireContext());
        t.setText(s);
        t.setTextColor(Estilo.color(requireContext(), color));
        t.setTextSize(sp);
        return t;
    }

    @Override
    public void subir() {
        if (binding != null) binding.scroll.smoothScrollTo(0, 0);
    }
}
