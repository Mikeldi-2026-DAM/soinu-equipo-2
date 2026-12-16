package com.example.soinufestival;

import android.content.Intent;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.activity.EdgeToEdge;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;

import com.example.soinufestival.databinding.ActivityConfirmacionBinding;
import com.example.soinufestival.datos.Compra;

import org.json.JSONException;
import org.json.JSONObject;

/** La compra hecha, con forma de entrada (como /compra/{id} de la web). */
public class ConfirmacionActivity extends AppCompatActivity {

    static final String COMPRA = "compra";
    static final String TIPO = "tipo";

    private ActivityConfirmacionBinding binding;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
        binding = ActivityConfirmacionBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());
        // Arriba está la foto oscura: iconos de la barra de estado en blanco
        WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView()).setAppearanceLightStatusBars(false);
        ViewCompat.setOnApplyWindowInsetsListener(binding.columna, (v, insets) -> {
            Insets barras = insets.getInsets(WindowInsetsCompat.Type.systemBars());
            int base = Estilo.dp(this, 18);
            v.setPadding(base, barras.top + Estilo.dp(this, 24), base, barras.bottom + Estilo.dp(this, 28));
            return insets;
        });

        Compra compra;
        try {
            compra = Compra.desdeJson(new JSONObject(getIntent().getStringExtra(COMPRA)));
        } catch (JSONException | NullPointerException e) {
            finish();
            return;
        }

        binding.avisoCorreo.setText("Te hemos enviado " + (compra.cantidad == 1 ? "la entrada" : "las entradas")
                + " a " + compra.correo + ". Enséñala" + (compra.cantidad == 1 ? "" : "s") + " en la puerta con tu DNI.");
        binding.tipo.setText(getIntent().getStringExtra(TIPO));
        fila("Cantidad", compra.cantidad + (compra.cantidad == 1 ? " entrada" : " entradas"));
        fila("A nombre de", compra.nombre);
        fila("Correo", compra.correo);
        fila("Fecha", Estilo.fecha(compra.fecha));

        binding.numero.setText("#" + compra.id);
        binding.total.setText(compra.total + " €");
        Estilo.degradadoSoinu(binding.numero);
        Estilo.degradadoSoinu(binding.total);

        binding.inicio.setOnClickListener(v -> volver(null));
        binding.cartel.setOnClickListener(v -> volver(MainActivity.SECCION_CARTEL));
    }

    private void fila(String dato, String valor) {
        LinearLayout f = new LinearLayout(this);
        f.setOrientation(LinearLayout.HORIZONTAL);
        int v = Estilo.dp(this, 5);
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
        LinearLayout.LayoutParams lpValor = new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1.6f);
        f.addView(d, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        f.addView(val, lpValor);
        binding.cuerpo.addView(f);
    }

    /** Vuelve a la pantalla principal que ya estaba abierta, sin crear otra encima. */
    private void volver(String seccion) {
        Intent i = new Intent(this, MainActivity.class);
        i.addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        if (seccion != null) i.putExtra(MainActivity.SECCION, seccion);
        startActivity(i);
        finish();
    }
}
