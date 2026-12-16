package com.example.soinufestival;

import android.content.Intent;
import android.os.Bundle;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.View;
import android.view.inputmethod.InputMethodManager;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.activity.EdgeToEdge;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;

import com.example.soinufestival.databinding.ActivityEntradaBinding;
import com.example.soinufestival.datos.Api;
import com.example.soinufestival.datos.Compra;
import com.example.soinufestival.datos.Entrada;

import org.json.JSONException;
import org.json.JSONObject;

import java.util.regex.Pattern;

/** La página de un tipo de entrada, con el formulario para comprarla (como /entradas/{id} y /comprar de la web). */
public class EntradaActivity extends AppCompatActivity {

    static final String ENTRADA = "entrada";
    static final String SE_VENDE = "se_vende";

    /** La misma regla que PATRON_CORREO de main.py: algo@dominio.ext, sin espacios y con una sola @. */
    private static final Pattern CORREO = Pattern.compile("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$");

    private ActivityEntradaBinding binding;
    private Entrada entrada;
    private int cantidad = 1;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        Api.iniciar(this);
        EdgeToEdge.enable(this);
        binding = ActivityEntradaBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());
        // Arriba está la foto oscura: iconos de la barra de estado en blanco
        WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView()).setAppearanceLightStatusBars(false);
        ViewCompat.setOnApplyWindowInsetsListener(binding.columna, (v, insets) -> {
            Insets barras = insets.getInsets(WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.ime());
            int base = Estilo.dp(this, 18);
            v.setPadding(base, barras.top + Estilo.dp(this, 6), base, barras.bottom + Estilo.dp(this, 28));
            return insets;
        });

        try {
            entrada = Entrada.desdeJson(new JSONObject(getIntent().getStringExtra(ENTRADA)));
        } catch (JSONException | NullPointerException e) {
            finish();
            return;
        }
        if (savedInstanceState != null) cantidad = savedInstanceState.getInt("cantidad", 1);

        binding.volver.setOnClickListener(v -> finish());
        pintarEntrada();
        prepararFormulario();
    }

    @Override
    protected void onSaveInstanceState(Bundle salida) {
        super.onSaveInstanceState(salida);
        salida.putInt("cantidad", cantidad);
    }

    private void pintarEntrada() {
        binding.nombre.setText(entrada.nombre);
        binding.descripcionCorta.setText(entrada.descripcionCorta);
        binding.precio.setText(Estilo.precio(this, entrada.precio));
        Estilo.degradadoSoinu(binding.precio);
        binding.descripcion.setText(entrada.descripcion);
        fila("Días", entrada.dias);
        fila("Zona", entrada.zona);
        fila("Plazas libres", entrada.agotada() ? "Ninguna" : entrada.plazasLibres + " de " + entrada.plazasTotales);
        fila("Máximo por compra", entrada.maxPorCompra + (entrada.maxPorCompra == 1 ? " entrada" : " entradas"));

        if (entrada.agotada()) {
            binding.cajaCompra.setVisibility(View.GONE);
            binding.agotada.setVisibility(View.VISIBLE);
        }
    }

    /** Dato y valor en una línea, separados por una raya fina, como el <dl> de la web. */
    private void fila(String dato, String valor) {
        View linea = new View(this);
        linea.setBackgroundColor(Estilo.color(this, R.color.linea));
        binding.datos.addView(linea, new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, Estilo.dp(this, 1)));

        LinearLayout f = new LinearLayout(this);
        f.setOrientation(LinearLayout.HORIZONTAL);
        int v = Estilo.dp(this, 10);
        f.setPadding(0, v, 0, v);
        TextView d = new TextView(this);
        d.setText(dato);
        d.setTextColor(Estilo.color(this, R.color.suave));
        d.setTextSize(15);
        TextView val = new TextView(this);
        val.setText(valor);
        val.setTextColor(Estilo.color(this, R.color.tinta));
        val.setTextSize(15);
        val.setTypeface(getResources().getFont(R.font.inter_medium));
        val.setGravity(Gravity.END);
        f.addView(d, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        f.addView(val);
        binding.datos.addView(f);
    }

    // ---------- El formulario ----------

    private void prepararFormulario() {
        binding.maximo.setText(entrada.quedanPocas()
                ? "¡Últimas " + entrada.plazasLibres + "! Máximo " + entrada.maximoAhora() + "."
                : "Máximo " + entrada.maximoAhora() + " por compra.");
        binding.menos.setOnClickListener(v -> cambiarCantidad(-1));
        binding.mas.setOnClickListener(v -> cambiarCantidad(+1));
        cambiarCantidad(0);

        TextWatcher quitaError = new TextWatcher() {
            @Override public void beforeTextChanged(CharSequence s, int a, int b, int c) { }
            @Override public void onTextChanged(CharSequence s, int a, int b, int c) { }
            @Override public void afterTextChanged(Editable s) { binding.error.setVisibility(View.GONE); }
        };
        binding.nombreComprador.addTextChangedListener(quitaError);
        binding.correo.addTextChangedListener(quitaError);
        binding.correo.setOnEditorActionListener((v, accion, evento) -> {
            comprar();
            return true;
        });
        binding.pagar.setOnClickListener(v -> comprar());
    }

    private void cambiarCantidad(int cambio) {
        cantidad = Math.max(1, Math.min(entrada.maximoAhora(), cantidad + cambio));
        binding.cantidad.setText(String.valueOf(cantidad));
        binding.menos.setEnabled(cantidad > 1);
        binding.menos.setAlpha(cantidad > 1 ? 1f : 0.4f);
        binding.mas.setEnabled(cantidad < entrada.maximoAhora());
        binding.mas.setAlpha(cantidad < entrada.maximoAhora() ? 1f : 0.4f);
        int total = entrada.precio * cantidad;
        binding.total.setText(Estilo.precio(this, total));
        binding.pagar.setText("Comprar " + cantidad + (cantidad == 1 ? " entrada · " : " entradas · ") + total + " €");
    }

    /** Las mismas comprobaciones que la web; el servidor las vuelve a hacer de todas formas. */
    private void comprar() {
        String nombre = binding.nombreComprador.getText().toString().trim();
        String correo = binding.correo.getText().toString().trim();

        if (nombre.length() < 2 || nombre.length() > 60) {
            mostrarError("Escribe tu nombre (entre 2 y 60 caracteres).");
            binding.nombreComprador.requestFocus();
            return;
        }
        if (correo.length() > 120 || !CORREO.matcher(correo).matches()) {
            mostrarError("Ese correo no es válido. Ejemplo: nombre@dominio.com");
            binding.correo.requestFocus();
            return;
        }

        esconderTeclado();
        enviando(true);
        Api.comprar(entrada.id, cantidad, nombre, correo, new Api.Respuesta<Compra>() {
            @Override
            public void bien(Compra compra) {
                Intent i = new Intent(EntradaActivity.this, ConfirmacionActivity.class);
                i.putExtra(ConfirmacionActivity.COMPRA, compra.aJson().toString());
                i.putExtra(ConfirmacionActivity.TIPO, entrada.nombre);
                startActivity(i);
                finish();   // así «atrás» no vuelve al formulario y no se repite la compra
            }

            @Override
            public void mal(String mensaje) {
                enviando(false);
                mostrarError(mensaje);
            }
        });
    }

    private void enviando(boolean si) {
        binding.pagar.setEnabled(!si);
        binding.pagar.setTextScaleX(1f);
        binding.pagar.setTextColor(si ? 0x00FFFFFF : 0xFFFFFFFF);   // el texto se esconde detrás de la ruedita
        binding.enviando.setVisibility(si ? View.VISIBLE : View.GONE);
    }

    private void mostrarError(String mensaje) {
        binding.error.setText(mensaje);
        binding.error.setVisibility(View.VISIBLE);
        binding.scroll.post(() -> binding.scroll.smoothScrollTo(0, binding.cajaCompra.getTop() + binding.error.getTop()));
    }

    private void esconderTeclado() {
        InputMethodManager teclado = getSystemService(InputMethodManager.class);
        View foco = getCurrentFocus();
        if (teclado != null && foco != null) teclado.hideSoftInputFromWindow(foco.getWindowToken(), 0);
    }
}
