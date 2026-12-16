package com.example.soinufestival;

import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.core.graphics.ColorUtils;
import androidx.fragment.app.Fragment;

import com.example.soinufestival.databinding.FragmentPaginaBinding;
import com.example.soinufestival.databinding.ItemCabezaBinding;
import com.example.soinufestival.databinding.ItemGrupoBinding;
import com.example.soinufestival.datos.Datos;
import com.google.android.material.card.MaterialCardView;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** El cartel: se elige el día y salen los cabezas de cartel en grande y el resto por orden de hora. */
public class CartelFragment extends Fragment implements MainActivity.ArribaDelTodo {

    private FragmentPaginaBinding binding;
    private final List<TextView> botonesDia = new ArrayList<>();
    private LinearLayout lista;
    private int diaElegido = 0;

    @Nullable
    @Override
    public View onCreateView(@NonNull LayoutInflater inflater, @Nullable ViewGroup container, @Nullable Bundle savedInstanceState) {
        binding = FragmentPaginaBinding.inflate(inflater, container, false);
        return binding.getRoot();
    }

    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        binding.titulo.setText("Cartel");
        binding.subtitulo.setText("Tres días y dos escenarios: Monte, el grande, al aire libre, y Carpa, bajo techo.");
        crearSelectorDeDias();
        lista = new LinearLayout(requireContext());
        lista.setOrientation(LinearLayout.VERTICAL);
        binding.contenido.addView(lista);
        elegirDia(0);
    }

    @Override
    public void onDestroyView() {
        super.onDestroyView();
        binding = null;
        botonesDia.clear();
    }

    /** Tres píldoras, una por día; la elegida se rellena con el color de ese día. */
    private void crearSelectorDeDias() {
        LinearLayout fila = new LinearLayout(requireContext());
        fila.setOrientation(LinearLayout.HORIZONTAL);
        fila.setPadding(0, 0, 0, Estilo.dp(requireContext(), 18));
        for (int i = 0; i < Datos.CARTEL.size(); i++) {
            TextView boton = new TextView(requireContext());
            boton.setText(Datos.CARTEL.get(i).nombre);
            boton.setTextAppearance(R.style.Soinu_Titulo);
            boton.setTextSize(14);
            boton.setGravity(android.view.Gravity.CENTER);
            int vertical = Estilo.dp(requireContext(), 11);
            boton.setPadding(0, vertical, 0, vertical);
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
            if (i > 0) lp.setMarginStart(Estilo.dp(requireContext(), 8));
            final int dia = i;
            boton.setOnClickListener(v -> elegirDia(dia));
            fila.addView(boton, lp);
            botonesDia.add(boton);
        }
        binding.contenido.addView(fila);
    }

    private void elegirDia(int dia) {
        diaElegido = dia;
        for (int i = 0; i < botonesDia.size(); i++) {
            int color = Estilo.colorDeDia(requireContext(), Datos.CARTEL.get(i).color);
            GradientDrawable fondo = new GradientDrawable();
            fondo.setCornerRadius(Estilo.dp(requireContext(), 99));
            TextView b = botonesDia.get(i);
            if (i == dia) {
                fondo.setColor(color);
                b.setTextColor(0xFFFFFFFF);
                b.setElevation(Estilo.dp(requireContext(), 4));
            } else {
                fondo.setColor(0xE6FFFFFF);
                fondo.setStroke(Estilo.dp(requireContext(), 1), Estilo.color(requireContext(), R.color.linea));
                b.setTextColor(Estilo.color(requireContext(), R.color.tinta));
                b.setElevation(0);
            }
            b.setBackground(fondo);
            b.setSelected(i == dia);
        }
        pintarDia();
    }

    private void pintarDia() {
        Datos.Dia dia = Datos.CARTEL.get(diaElegido);
        int color = Estilo.colorDeDia(requireContext(), dia.color);
        LayoutInflater inflater = getLayoutInflater();
        lista.removeAllViews();

        List<Datos.Grupo> cabezas = new ArrayList<>();
        List<Datos.Grupo> resto = new ArrayList<>();
        for (Datos.Grupo g : dia.grupos) (g.cabeza ? cabezas : resto).add(g);
        Comparator<Datos.Grupo> porHora = Comparator.comparingInt(Datos.Grupo::minutosDesdeLaTarde);
        cabezas.sort(porHora);
        resto.sort(porHora);

        for (Datos.Grupo g : cabezas) {
            ItemCabezaBinding c = ItemCabezaBinding.inflate(inflater, lista, true);
            c.franja.setBackgroundColor(color);
            c.etiqueta.setTextColor(color);
            c.nombre.setText(g.nombre);
            c.detalle.setText(g.estilo + " · Escenario " + g.escenario);
            c.hora.setText(g.hora);
            c.hora.setTextColor(color);
        }

        // El resto, todos en una caja, separados por una línea fina
        MaterialCardView caja = new MaterialCardView(requireContext(), null, 0);
        caja.setCardBackgroundColor(Estilo.color(requireContext(), R.color.caja));
        caja.setRadius(Estilo.dp(requireContext(), 19));
        caja.setStrokeColor(Estilo.color(requireContext(), R.color.linea));
        caja.setStrokeWidth(Estilo.dp(requireContext(), 1));
        caja.setCardElevation(0);
        LinearLayout.LayoutParams lpCaja = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lpCaja.topMargin = Estilo.dp(requireContext(), 6);
        LinearLayout filas = new LinearLayout(requireContext());
        filas.setOrientation(LinearLayout.VERTICAL);
        int lado = Estilo.dp(requireContext(), 18);
        filas.setPadding(lado, Estilo.dp(requireContext(), 4), lado, Estilo.dp(requireContext(), 4));
        caja.addView(filas);
        lista.addView(caja, lpCaja);

        for (int i = 0; i < resto.size(); i++) {
            Datos.Grupo g = resto.get(i);
            if (i > 0) {
                View linea = new View(requireContext());
                linea.setBackgroundColor(Estilo.color(requireContext(), R.color.linea));
                filas.addView(linea, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, Estilo.dp(requireContext(), 1)));
            }
            ItemGrupoBinding f = ItemGrupoBinding.inflate(inflater, filas, true);
            f.hora.setText(g.hora);
            f.hora.setTextColor(color);
            f.nombre.setText(g.nombre);
            f.detalle.setText(g.estilo);
            f.escenario.setText(g.escenario.toUpperCase());
            // Monte con el color del día; Carpa, en gris
            boolean monte = "Monte".equals(g.escenario);
            int colorEscenario = monte ? color : Estilo.color(requireContext(), R.color.suave);
            f.escenario.setTextColor(colorEscenario);
            GradientDrawable pildora = new GradientDrawable();
            pildora.setCornerRadius(Estilo.dp(requireContext(), 99));
            pildora.setColor(ColorUtils.setAlphaComponent(colorEscenario, 0x1F));
            f.escenario.setBackground(pildora);
        }
    }

    @Override
    public void subir() {
        if (binding != null) binding.scroll.smoothScrollTo(0, 0);
    }
}
