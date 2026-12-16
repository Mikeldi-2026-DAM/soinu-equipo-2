package com.example.soinufestival;

import android.animation.ObjectAnimator;
import android.animation.ValueAnimator;
import android.content.Intent;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.text.SpannableString;
import android.text.Spanned;
import android.text.TextUtils;
import android.text.style.ForegroundColorSpan;
import android.text.style.StyleSpan;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.view.animation.PathInterpolator;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.core.content.ContextCompat;
import androidx.fragment.app.Fragment;

import com.example.soinufestival.databinding.FragmentInicioBinding;
import com.example.soinufestival.databinding.ItemEntradaBinding;
import com.example.soinufestival.databinding.ItemMotivoBinding;
import com.example.soinufestival.datos.Api;
import com.example.soinufestival.datos.Datos;
import com.example.soinufestival.datos.Entrada;

import java.util.List;

/** La portada: el reclamo del festival sobre la foto y, debajo, las entradas que se venden. */
public class InicioFragment extends Fragment implements MainActivity.ArribaDelTodo {

    private static final String BAJAR = "bajar_a_entradas";

    private FragmentInicioBinding binding;
    private boolean primeraCarga = true;

    static Bundle argumentosBajarAEntradas() {
        Bundle b = new Bundle();
        b.putBoolean(BAJAR, true);
        return b;
    }

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater, @Nullable ViewGroup container, @Nullable Bundle savedInstanceState) {
        binding = FragmentInicioBinding.inflate(inflater, container, false);
        return binding.getRoot();
    }

    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        Estilo.degradado(binding.titulo,
                Estilo.color(requireContext(), R.color.titulo_claro_1),
                Estilo.color(requireContext(), R.color.titulo_claro_2));
        prepararDirecto();
        prepararMotivos();
        prepararCinta();
        prepararAviso();
        binding.verCartel.setOnClickListener(v -> ((MainActivity) requireActivity()).irACartel());
        aparecer();
    }

    @Override
    public void onResume() {
        super.onResume();
        cargarEntradas();   // al volver de una compra, las plazas libres han cambiado
    }

    @Override
    public void onDestroyView() {
        super.onDestroyView();
        binding = null;
    }

    // ---------- El reclamo ----------

    /** El punto rojo «en directo» de la etiqueta, que late. */
    private void prepararDirecto() {
        Drawable punto = ContextCompat.getDrawable(requireContext(), R.drawable.punto);
        if (punto == null) return;
        punto = punto.mutate();
        ((GradientDrawable) punto).setColor(Estilo.color(requireContext(), R.color.directo));
        int lado = Estilo.dp(requireContext(), 8);
        punto.setBounds(0, 0, lado, lado);
        binding.antetitulo.setCompoundDrawablesRelative(punto, null, null, null);
        ObjectAnimator latido = ObjectAnimator.ofInt(punto, "alpha", 255, 90);
        latido.setDuration(900);
        latido.setRepeatCount(ValueAnimator.INFINITE);
        latido.setRepeatMode(ValueAnimator.REVERSE);
        latido.addUpdateListener(a -> { if (binding != null) binding.antetitulo.invalidate(); });
        latido.start();
    }

    private void prepararMotivos() {
        String[][] motivos = {
                {"Del atardecer a la madrugada", "Los primeros conciertos empiezan con el sol cayendo sobre el mar, y la noche sigue arriba."},
                {"Sal y vuelve a entrar", "Con la pulsera entras y sales el mismo día las veces que quieras."},
                {"Para todo el mundo", "Plataforma accesible con buena visibilidad, y el acompañante entra gratis."},
                {"Con la cuadrilla", "Hasta 6 entradas por compra: venid juntos y no os perdáis entre el público."},
        };
        LayoutInflater inflater = getLayoutInflater();
        for (int i = 0; i < motivos.length; i++) {
            ItemMotivoBinding m = ItemMotivoBinding.inflate(inflater, binding.motivos, true);
            m.titulo.setText(motivos[i][0]);
            m.texto.setText(motivos[i][1]);
            GradientDrawable punto = (GradientDrawable) m.punto.getBackground().mutate();
            punto.setColor(Estilo.colorDeEntrada(requireContext(), i));
        }
    }

    private void prepararCinta() {
        binding.cinta.setText(TextUtils.join("   ·   ", Datos.gruposParaLaCinta()));
        binding.cinta.setContentDescription("Algunos grupos del cartel");
        binding.cinta.setSelected(true);   // sin esto la cinta no se mueve
    }

    private void prepararAviso() {
        String fuerte = "Las plazas son limitadas.";
        SpannableString s = new SpannableString(fuerte + " Cuando se acaban, se acaban.");
        s.setSpan(new StyleSpan(android.graphics.Typeface.BOLD), 0, fuerte.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        s.setSpan(new ForegroundColorSpan(Estilo.color(requireContext(), R.color.aviso_claro)), 0, fuerte.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        binding.aviso.setText(s);
    }

    /** Como en la web: el texto aparece escalonado al abrir la portada. */
    private void aparecer() {
        PathInterpolator suave = new PathInterpolator(.2f, .7f, .2f, 1f);
        for (int i = 0; i < binding.reclamo.getChildCount(); i++) {
            View v = binding.reclamo.getChildAt(i);
            v.setAlpha(0f);
            v.setTranslationY(Estilo.dp(requireContext(), 14));
            v.animate().alpha(1f).translationY(0).setStartDelay(i * 70L).setDuration(700).setInterpolator(suave).start();
        }
    }

    // ---------- Las entradas ----------

    /** Vuelve a pedir las entradas (por ejemplo, después de aceptar el permiso de red local). */
    public void recargar() {
        if (binding != null) cargarEntradas();
    }

    private void cargarEntradas() {
        Api.entradas(new Api.Respuesta<List<Entrada>>() {
            @Override
            public void bien(List<Entrada> entradas) {
                if (binding == null) return;
                binding.sinConexion.setVisibility(View.GONE);
                pintarEntradas(entradas, true);
            }

            @Override
            public void mal(String mensaje) {
                if (binding == null) return;
                binding.sinConexion.setText(mensaje + "\nMientras tanto, ves los precios de ejemplo.");
                binding.sinConexion.setVisibility(View.VISIBLE);
                pintarEntradas(Datos.entradasDeEjemplo(), false);
            }
        });
    }

    private void pintarEntradas(List<Entrada> entradas, boolean seVende) {
        binding.cargando.setVisibility(View.GONE);
        binding.listaEntradas.removeAllViews();
        LayoutInflater inflater = getLayoutInflater();
        for (int i = 0; i < entradas.size(); i++) {
            Entrada e = entradas.get(i);
            ItemEntradaBinding t = ItemEntradaBinding.inflate(inflater, binding.listaEntradas, true);
            int color = Estilo.colorDeEntrada(requireContext(), i);

            t.franja.setBackgroundColor(color);
            t.nombre.setText(e.nombre);
            t.descripcion.setText(e.descripcionCorta);
            t.precio.setText(Estilo.precio(requireContext(), e.precio));

            if (e.agotada()) {
                t.tarjeta.setAlpha(0.55f);
                t.plazas.setVisibility(View.GONE);
                t.medidor.setVisibility(View.GONE);
                t.comprar.setVisibility(View.GONE);
                t.agotada.setVisibility(View.VISIBLE);
                t.tarjeta.setClickable(false);
            } else {
                if (e.quedanPocas()) {
                    t.plazas.setText("¡Últimas " + e.plazasLibres + "!");
                    t.plazas.setTextColor(Estilo.color(requireContext(), R.color.rosa));
                    t.plazas.setTypeface(t.plazas.getTypeface(), android.graphics.Typeface.BOLD);
                } else {
                    t.plazas.setText("Quedan " + e.plazasLibres + " de " + e.plazasTotales);
                }
                t.medidor.setIndicatorColor(color);
                t.medidor.setProgress(Math.round(e.plazasLibres * 100f / e.plazasTotales));
                View.OnClickListener abrir = v -> abrirEntrada(e, seVende);
                t.tarjeta.setOnClickListener(abrir);
                t.comprar.setOnClickListener(abrir);
            }

            if (primeraCarga) {
                View tarjeta = t.getRoot();
                tarjeta.setAlpha(0f);
                tarjeta.setTranslationY(Estilo.dp(requireContext(), 14));
                float alfaFinal = e.agotada() ? 0.55f : 1f;
                tarjeta.animate().alpha(alfaFinal).translationY(0).setStartDelay(150 + i * 80L).setDuration(600).start();
            }
        }
        primeraCarga = false;

        Bundle args = getArguments();
        if (args != null && args.getBoolean(BAJAR)) {
            args.remove(BAJAR);
            bajarAEntradas();
        }
    }

    private void abrirEntrada(Entrada e, boolean seVende) {
        Intent i = new Intent(requireContext(), EntradaActivity.class);
        i.putExtra(EntradaActivity.ENTRADA, e.aJson().toString());
        i.putExtra(EntradaActivity.SE_VENDE, seVende);
        startActivity(i);
    }

    public void bajarAEntradas() {
        if (binding == null) return;
        binding.scroll.post(() -> {
            if (binding != null) binding.scroll.smoothScrollTo(0, binding.panel.getTop());
        });
    }

    @Override
    public void subir() {
        if (binding != null) binding.scroll.smoothScrollTo(0, 0);
    }
}
