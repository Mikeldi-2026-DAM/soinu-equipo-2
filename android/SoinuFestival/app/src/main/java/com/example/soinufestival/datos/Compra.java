package com.example.soinufestival.datos;

import org.json.JSONException;
import org.json.JSONObject;

/** Una compra hecha, tal y como la devuelve POST /api/compras. El total lo calcula siempre el servidor. */
public class Compra {
    public int id;
    public int tipoId;
    public int cantidad;
    public int total;
    public String fecha;
    public String nombre;
    public String correo;

    public static Compra desdeJson(JSONObject j) throws JSONException {
        Compra c = new Compra();
        c.id = j.getInt("id");
        c.tipoId = j.getInt("tipo_id");
        c.cantidad = j.getInt("cantidad");
        c.total = j.getInt("total");
        c.fecha = j.optString("fecha", "");
        c.nombre = j.optString("nombre", "");
        c.correo = j.optString("correo", "");
        return c;
    }

    public JSONObject aJson() {
        try {
            return new JSONObject()
                    .put("id", id).put("tipo_id", tipoId).put("cantidad", cantidad).put("total", total)
                    .put("fecha", fecha).put("nombre", nombre).put("correo", correo);
        } catch (JSONException e) {
            throw new IllegalStateException(e);
        }
    }
}
