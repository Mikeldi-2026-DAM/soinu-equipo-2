package com.example.soinufestival.datos;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Lo que la app trae de serie, copiado de main.py de la web (soinu-equipo-2):
 * las entradas por si el servidor no responde, y el cartel, que la web no da por la API.
 */
public final class Datos {

    private Datos() { }

    /** Las cuatro entradas de la web, con todas las plazas libres. Solo se usan sin conexión. */
    public static List<Entrada> entradasDeEjemplo() {
        return new ArrayList<>(Arrays.asList(
                new Entrada(1, "General (1 día)", "Acceso a la pista un día a elegir.",
                        "Entrada de un día para la pista del festival. Elige el día al entrar; "
                                + "con la pulsera puedes salir y volver a entrar ese mismo día.",
                        25, 300, 300, 6, "Un día a elegir", "Pista"),
                new Entrada(2, "Adaptada", "Zona accesible; el acompañante entra gratis.",
                        "Entrada para personas con movilidad reducida o necesidades de accesibilidad. "
                                + "Plataforma elevada con buena visibilidad, acceso directo sin escaleras y aseos "
                                + "adaptados al lado. Incluye la entrada gratuita de un acompañante.",
                        20, 20, 20, 2, "Un día a elegir", "Plataforma accesible"),
                new Entrada(3, "Abono 3 días", "Los tres días del festival por menos.",
                        "Abono para los tres días del festival con acceso a la pista. "
                                + "Sale más barato que comprar tres entradas generales.",
                        60, 150, 150, 4, "Los tres días", "Pista"),
                new Entrada(4, "VIP", "Zona VIP con barra propia y una consumición.",
                        "Acceso a la zona VIP junto al escenario, con barra y aseos propios "
                                + "y una consumición incluida. Válida para un día a elegir.",
                        90, 30, 30, 2, "Un día a elegir", "Zona VIP")));
    }

    // ---------- El cartel ----------

    /** Un grupo del cartel. Escenario: Monte (el grande, al aire libre) o Carpa (la pequeña, bajo techo). */
    public static class Grupo {
        public final String nombre, estilo, hora, escenario;
        public final boolean cabeza;

        Grupo(String nombre, String estilo, String hora, String escenario, boolean cabeza) {
            this.nombre = nombre;
            this.estilo = estilo;
            this.hora = hora;
            this.escenario = escenario;
            this.cabeza = cabeza;
        }

        /** Para ordenar por hora: lo de después de medianoche (00:30, 02:45…) va al final de la noche. */
        public int minutosDesdeLaTarde() {
            int h = Integer.parseInt(hora.substring(0, 2));
            int m = Integer.parseInt(hora.substring(3, 5));
            if (h < 12) h += 24;
            return h * 60 + m;
        }
    }

    /** Un día del cartel y su color: rosa, naranja o cian, como en la web. */
    public static class Dia {
        public final String nombre;
        public final String color;
        public final List<Grupo> grupos;

        Dia(String nombre, String color, Grupo... grupos) {
            this.nombre = nombre;
            this.color = color;
            this.grupos = Arrays.asList(grupos);
        }
    }

    private static Grupo g(String nombre, String estilo, String hora, String escenario) {
        return new Grupo(nombre, estilo, hora, escenario, false);
    }

    private static Grupo cabeza(String nombre, String estilo, String hora, String escenario) {
        return new Grupo(nombre, estilo, hora, escenario, true);
    }

    public static final List<Dia> CARTEL = Arrays.asList(
            new Dia("Viernes", "rosa",
                    cabeza("Los Faros del Norte", "Indie rock", "23:30", "Monte"),
                    cabeza("Marea Eléctrica", "Electrónica", "01:30", "Monte"),
                    g("La Niebla", "Folk", "18:30", "Carpa"),
                    g("Hondartza Club", "Surf rock", "20:00", "Monte"),
                    g("Ane Lur", "Pop", "21:30", "Monte"),
                    g("Txori Beltza", "Post-punk", "22:30", "Carpa"),
                    g("Neón Atlántico", "Synth-pop", "00:30", "Carpa"),
                    g("Kresal", "DJ set", "02:45", "Carpa")),
            new Dia("Sábado", "naranja",
                    cabeza("Gaueko", "Rock", "23:30", "Monte"),
                    cabeza("Vértigo Azul", "Indie pop", "21:45", "Monte"),
                    g("Pólvora Suave", "Soul", "19:00", "Carpa"),
                    g("Las Gaviotas Ruidosas", "Garage", "20:15", "Monte"),
                    g("Ilargi Gorria", "Rap", "22:45", "Carpa"),
                    g("Itsaso Beltz", "Darkwave", "00:15", "Carpa"),
                    g("Cumbre Sonora", "Cumbia electrónica", "01:15", "Monte"),
                    g("Erreka", "DJ set", "02:45", "Carpa")),
            new Dia("Domingo", "cian",
                    cabeza("Sirenas de Hormigón", "Rock", "22:30", "Monte"),
                    cabeza("Mendi Gaua", "Electrónica", "00:30", "Monte"),
                    g("Zirimiri", "Shoegaze", "18:00", "Carpa"),
                    g("Brisa Kalima", "Pop", "19:00", "Monte"),
                    g("Polaroid Fantasma", "Indie", "20:30", "Monte"),
                    g("Txistularis del Futuro", "Folk electrónico", "21:30", "Carpa"),
                    g("Bat, Bi, Hiru!", "Punk", "23:30", "Carpa"),
                    g("Azken Argia", "DJ set de cierre", "01:45", "Carpa")));

    /** Todos los nombres, primero los cabezas de cartel: para la cinta que pasa en la portada. */
    public static List<String> gruposParaLaCinta() {
        List<String> cabezas = new ArrayList<>();
        List<String> resto = new ArrayList<>();
        for (Dia d : CARTEL) {
            for (Grupo gr : d.grupos) {
                (gr.cabeza ? cabezas : resto).add(gr.nombre);
            }
        }
        cabezas.addAll(resto);
        return cabezas;
    }
}
