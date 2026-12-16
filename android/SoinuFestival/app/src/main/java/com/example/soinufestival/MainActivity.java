package com.example.soinufestival;

import android.animation.ObjectAnimator;
import android.animation.ValueAnimator;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.text.SpannableString;
import android.text.Spanned;
import android.text.style.ForegroundColorSpan;
import android.view.View;

import com.example.soinufestival.datos.Api;
import androidx.activity.EdgeToEdge;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.ContextCompat;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.fragment.app.Fragment;

import com.example.soinufestival.databinding.ActivityMainBinding;

/** La pantalla principal: cabecera arriba, la sección elegida en medio y el menú abajo (Entradas, Cartel, Info). */
public class MainActivity extends AppCompatActivity {

    /** Para abrir directamente una sección al volver de la confirmación de compra. */
    static final String SECCION = "seccion";
    static final String SECCION_CARTEL = "cartel";

    private ActivityMainBinding binding;

    /** Android 17 (API 37) pide permiso para conectarse a la red local, donde está la web de SOINU mientras se prueba. */
    private static final int ANDROID_17 = 37;
    private static final String RED_LOCAL = "android.permission.ACCESS_LOCAL_NETWORK";

    private final ActivityResultLauncher<String> pedirRedLocal =
            registerForActivityResult(new ActivityResultContracts.RequestPermission(), concedido -> {
                // Con o sin permiso, la portada vuelve a intentarlo (sin permiso enseña los precios de ejemplo)
                Fragment actual = getSupportFragmentManager().findFragmentById(R.id.contenido);
                if (actual instanceof InicioFragment) ((InicioFragment) actual).recargar();
            });

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        Api.iniciar(this);
        EdgeToEdge.enable(this);
        binding = ActivityMainBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());

        // La cabecera baja lo que ocupe la barra de estado; el menú de abajo ya se aparta solo de la barra de gestos
        ViewCompat.setOnApplyWindowInsetsListener(binding.cabecera, (v, insets) -> {
            Insets barras = insets.getInsets(WindowInsetsCompat.Type.systemBars());
            v.setPadding(v.getPaddingLeft(), barras.top, v.getPaddingRight(), 0);
            return insets;
        });

        prepararLogo();
        binding.comprar.setOnClickListener(v -> irAEntradas());

        binding.menu.setOnItemSelectedListener(item -> {
            int id = item.getItemId();
            if (id == R.id.nav_cartel) mostrar(new CartelFragment());
            else if (id == R.id.nav_info) mostrar(new InfoFragment());
            else mostrar(new InicioFragment());
            return true;
        });
        // Tocar otra vez la pestaña en la que ya estás vuelve arriba del todo
        binding.menu.setOnItemReselectedListener(item -> {
            Fragment actual = getSupportFragmentManager().findFragmentById(R.id.contenido);
            if (actual instanceof ArribaDelTodo) ((ArribaDelTodo) actual).subir();
        });

        if (savedInstanceState == null) mostrar(new InicioFragment());
        if (Build.VERSION.SDK_INT >= ANDROID_17
                && ContextCompat.checkSelfPermission(this, RED_LOCAL) != PackageManager.PERMISSION_GRANTED) {
            pedirRedLocal.launch(RED_LOCAL);
        }
    }

    @Override
    protected void onNewIntent(@NonNull Intent intent) {
        super.onNewIntent(intent);
        if (SECCION_CARTEL.equals(intent.getStringExtra(SECCION))) irACartel();
    }

    /** «SOINU» en tinta y el punto con el color de la marca, más el ecualizador que se mueve. */
    private void prepararLogo() {
        SpannableString logo = new SpannableString("SOINU.");
        logo.setSpan(new ForegroundColorSpan(Estilo.color(this, R.color.rosa)), 5, 6, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        binding.logo.setText(logo);

        long[] retrasos = {300, 800, 500};
        for (int i = 0; i < binding.eq.getChildCount(); i++) {
            View barra = binding.eq.getChildAt(i);
            barra.setPivotY(Estilo.dp(this, 18));   // crecen desde abajo
            ObjectAnimator anim = ObjectAnimator.ofFloat(barra, View.SCALE_Y, 0.25f, 1f);
            anim.setDuration(1100);
            anim.setRepeatCount(ValueAnimator.INFINITE);
            anim.setRepeatMode(ValueAnimator.REVERSE);
            anim.setCurrentPlayTime(retrasos[i]);
            anim.start();
        }
    }

    private void mostrar(Fragment fragmento) {
        getSupportFragmentManager().beginTransaction()
                .setCustomAnimations(android.R.anim.fade_in, android.R.anim.fade_out)
                .replace(R.id.contenido, fragmento)
                .commit();
    }

    // ---------- Para que las secciones puedan llevar a otras ----------

    public void irAEntradas() {
        if (binding.menu.getSelectedItemId() == R.id.nav_entradas) {
            Fragment actual = getSupportFragmentManager().findFragmentById(R.id.contenido);
            if (actual instanceof InicioFragment) ((InicioFragment) actual).bajarAEntradas();
        } else {
            InicioFragment inicio = new InicioFragment();
            inicio.setArguments(InicioFragment.argumentosBajarAEntradas());
            binding.menu.getMenu().findItem(R.id.nav_entradas).setChecked(true);
            mostrar(inicio);
        }
    }

    public void irACartel() {
        binding.menu.setSelectedItemId(R.id.nav_cartel);
    }

    /** Las secciones con scroll lo implementan para volver arriba al tocar otra vez su pestaña. */
    public interface ArribaDelTodo {
        void subir();
    }
}
