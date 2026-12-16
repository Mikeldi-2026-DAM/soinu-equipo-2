package com.example.soinufestival.datos;

import org.json.JSONException;
import org.json.JSONObject;

/** Un tipo de entrada, con los mismos campos que GET /api/entradas de la web. */
public class Entrada {
    public int id;
    public String nombre;
    public String descripcionCorta;
    public String descripcion;
    public int precio;            // euros enteros: sin céntimos, como en la web
    public int plazasTotales;
    public int plazasLibres;
    public int maxPorCompra;
    public String dias;
    public String zona;

    public Entrada(int id, String nombre, String descripcionCorta, String descripcion, int precio,
                   int plazasTotales, int plazasLibres, int maxPorCompra, String dias, String zona) {
        this.id = id;
        this.nombre = nombre;
        this.descripcionCorta = descripcionCorta;
        this.descripcion = descripcion;
        this.precio = precio;
        this.plazasTotales = plazasTotales;
        this.plazasLibres = plazasLibres;
        this.maxPorCompra = maxPorCompra;
        this.dias = dias;
        this.zona = zona;
    }

    public boolean agotada() {
        return plazasLibres <= 0;
    }

    /** Quedan pocas: el 10 % o menos, igual que «¡Últimas N!» en la portada de la web. */
    public boolean quedanPocas() {
        return !agotada() && plazasLibres <= plazasTotales * 0.1;
    }

    /** Lo máximo que se puede pedir ahora: el límite por compra o las plazas que quedan. */
    public int maximoAhora() {
        return Math.min(maxPorCompra, plazasLibres);
    }

    public static Entrada desdeJson(JSONObject j) throws JSONException {
        return new Entrada(
                j.getInt("id"),
                j.getString("nombre"),
                j.optString("descripcion_corta", ""),
                j.optString("descripcion", ""),
                j.getInt("precio"),
                j.getInt("plazas_totales"),
                j.getInt("plazas_libres"),
                j.getInt("max_por_compra"),
                j.optString("dias", ""),
                j.optString("zona", ""));
    }

    public JSONObject aJson() {
        try {
            return new JSONObject()
                    .put("id", id).put("nombre", nombre)
                    .put("descripcion_corta", descripcionCorta).put("descripcion", descripcion)
                    .put("precio", precio).put("plazas_totales", plazasTotales)
                    .put("plazas_libres", plazasLibres).put("max_por_compra", maxPorCompra)
                    .put("dias", dias).put("zona", zona);
        } catch (JSONException e) {
            throw new IllegalStateException(e);
        }
    }
}
