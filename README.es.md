# Nanini para la Touch Bar

*[Read in English](README.md)*

Nanini es un gatito blanco de pelo largo que vive en la Touch Bar de la MacBook Pro. Se queda sentado acompañándote: respira, te mira, mira a los lados, mueve una oreja y de vez en cuando te hace un parpadeo lento. Según lo que estés haciendo se pone lentes, audífonos, una boina o un gorro, y cuando vuelves al Mac te saluda con la manito. Es un plugin de [BetterTouchTool](https://folivora.ai), hermano de [nyan-touchbar](https://github.com/lahoal/nyan-touchbar), con el mismo funcionamiento por dentro.

![Nanini en su idle: respira, mira a los lados y parpadea](previews/normal.gif)

*Grabado en una Touch Bar real, pasando por varios moods:*

![Nanini en una Touch Bar real: normal, saludo, música, terminal, diseño, juegos, noche y mañana](previews/touchbar-real.gif)

Novedades de cada versión: [CHANGELOG.md](CHANGELOG.md) (en inglés).

## El idle

Un loop de 12 segundos al estilo de los compañeros de los JRPG: respira todo el tiempo, te mira y parpadea, mira a un lado (primero los ojos y después la cabeza), vuelve, mira al otro lado, mueve una oreja y te hace un parpadeo lento, que en idioma gato es cariño. En la idle solo está sentado; la manito aparece en el saludo y con la música.

## Moods

| | Estado | Cómo se detecta |
|---|---|---|
| ![](previews/greeting.gif) | **Hola**: te saluda con la manito unos segundos | Después de 5 min sin teclado ni mouse, al despertar la pantalla o cuando lo tocas 3 veces |
| ![](previews/music.gif) | **Música sonando**: ojitos felices, cabecea y golpea el suelo con la patita al ritmo | Variable de BTT `BTTCurrentlyPlaying` |
| ![](previews/terminal.gif) | **Terminal, editor o herramienta de desarrollo**: lentes de hacker y fondo matrix | `apps.json` → `terminal` |
| ![](previews/design.gif) | **App de diseño**: boina | `apps.json` → `diseno`, o una pestaña de Penpot, Figma o Canva |
| ![](previews/writing.gif) | **Escritura u oficina**: lápiz detrás de la oreja | `apps.json` → `escritura`, o una pestaña de Google Docs |
| ![](previews/chat.gif) | **Chat**: globo escribiendo | `apps.json` → `chat` |
| ![](previews/games.gif) | **Juego o launcher**: un control de videojuegos | `apps.json` → `juegos` |
| ![](previews/video.gif) | **Video**: palomitas | `apps.json` → `video`, o una pestaña de YouTube, Netflix o Twitch |
| ![](previews/microphone.gif) | **Micrófono en uso**: audífonos | CoreAudio |
| ![](previews/video-call.gif) | **Cámara en uso**: audífonos y corbata | CoreMediaIO |
| ![](previews/low-battery.gif) | **Batería ≤ 20 %**: fondo desteñido, ojos cansados y una pila en rojo | IOKit |
| ![](previews/charging.gif) | **Cargando**: rayo | IOKit |
| ![](previews/late-night.gif) | **De 0:00 a 6:00**: gorro de dormir y zzz | Reloj |
| ![](previews/morning.gif) | **De 7:00 a 10:00**: café humeante | Reloj |
| ![](previews/idle.gif) | **5 min sin teclado ni mouse**: se duerme, en cámara lenta | `CGEventSource` |
| ![](previews/high-cpu.gif) | **CPU sobre 70 % por 3 s**: gotas de sudor y animación al doble | `host_statistics` |
| ![](previews/hot.gif) | **Mac caliente**: lengua afuera y ondas de calor | `ProcessInfo.thermalState` |
| ![](previews/offline.gif) | **Sin red**: signo de pregunta y mira para todos lados | `NWPathMonitor` |
| ![](previews/halloween.gif) | **Fechas especiales**: sombrero de bruja (31 oct), gorro navideño (24 y 25 dic), gorro de fiesta con confeti (31 dic y 1 ene), chupalla (18 y 19 sep)¹ | Calendario |

¹ El 18 y 19 de septiembre son las Fiestas Patrias de Chile, y la chupalla es el sombrero de paja del huaso.

Los accesorios se combinan: con música y la terminal al frente, Nanini sale con lentes, notas y la patita al ritmo.

![](previews/terminal-music.gif)

Cuando dos cosas quieren el mismo lugar, una prioridad fija decide (tablas `POSES` y `ZONAS` en `generar.py`, que se copian tal cual al plugin):

- Pose: saludo > dormido (noche o inactivo) > música > cansado > lengua afuera > confundido > mirando al frente (juegos, video, cámara) > idle
- Cabeza: audífonos > fecha especial > boina > lápiz > gorro de dormir
- Regazo y lados: control > palomitas > café
- Arriba a la derecha: signo de pregunta > rayo > pila > zzz > notas > globo

Los accesorios de la cabeza vienen dibujados para cada forma de moverse (idle, dormido, música, quieto), así siguen a la cabeza cuando respira o mira a un lado.

## Botón de media

El mismo de nyan-touchbar: a la derecha del gato hay un botón ancho; el cielo y los colores cambian junto con el fondo del gato (azul, verde matrix con la terminal, desteñido con batería baja).

- **Toque:** play/pausa.
- **Deslizar a la derecha / izquierda:** siguiente / anterior.
- Sin reproductor, el botón es una silueta tenue y tocarlo cuenta como tocar al gato.
- Usa las teclas de media del sistema, así que controla lo que esté sonando.
- Cuando cambia el mood, unos destellos cruzan el panel hacia la cabeza del gato.

El widget mide 106 pt: gato de 52 (en primer plano, más cerca de su cara) y panel de 54, con un botón de 48. Tiene las esquinas redondeadas (8 pt) para fundirse con el negro de la Touch Bar.

## Ocultar un mood con triple toque

Toca al gato 3 veces seguidas y te saluda con la manito. El triple toque además oculta los moods decorativos que estén a la vista (café, palomitas, globo de chat y fechas especiales) hasta su próxima ocurrencia. Otro triple toque, sin nada que ocultar, los devuelve. Cada toque hace vibrar suave el trackpad y el triple toque, fuerte, con chispas. Los descartes se guardan en `~/Library/Application Support/Nanini/descartados.json`.

## Qué apps activan cada mood

Las listas están en `apps.json` (las mismas que nyan-touchbar). Para cambiarlas, copia el archivo a `~/Library/Application Support/Nanini/apps.json` y edítalo: el plugin lo relee al guardarlo.

- `apps`: bundle ID exacto, o un prefijo terminado en `*` (`com.jetbrains.*`). Para saber el de una app: `osascript -e 'id of app "Nombre"'`.
- `navegadores` y `titulos`: con un navegador al frente, se busca cada palabra en el título de la ventana activa.

## Instalación

Necesitas BetterTouchTool con soporte para plugins en Swift y las Command Line Developer Tools (`xcode-select --install`). Probado en BTT 6.958, macOS 15.7, MacBook Pro M1 (2020).

1. Descarga `Nanini.swift` desde el [último release](../../releases/latest), o tómalo de este repo.
2. Cópialo en `~/Library/Application Support/BetterTouchTool/Plugins/`. BTT lo compila solo y te pide confirmación.
3. En BTT → Touch Bar, agrega un widget **Plugin** y elige **Nanini**. Déjalo arriba de todo, con ubicación a la izquierda.
4. Si tu preset usa grupos de activación condicional (por ejemplo uno de "Music Playing"), agrega el widget también en esos grupos.
5. Cuando actualices el plugin, reinicia BTT.

Puede convivir con nyan-touchbar: tiene su propio identificador y su propia carpeta de configuración.

## Probar los moods

```bash
osascript -e 'tell application "BetterTouchTool" to set_string_variable "nanini_forzar" to "musica,terminal"'
```

Para volver a la detección automática, déjala vacía:

```bash
osascript -e 'tell application "BetterTouchTool" to set_string_variable "nanini_forzar" to ""'
```

Estados: `saludo`, `musica`, `terminal`, `diseno`, `escritura`, `chat`, `juegos`, `video`, `microfono`, `videollamada`, `bateria_baja`, `cargando`, `noche`, `manana`, `inactivo`, `cpu`, `caliente`, `sin_red`, `halloween`, `navidad`, `ano_nuevo`, `fiestas_patrias`. Para ver el panel encendido en pausa, usa `reproductor`. Cualquier otro valor (por ejemplo `normal`) muestra el idle.

## Modificar

- `dibujo.py`: el gato, sus poses y los accesorios, dibujados con código (Python 3 + Pillow) en una grilla de 52×30 px a escala ×2; el panel de media, en 36×20 a ×3.
- `generar.py`: las reglas (poses, familias, zonas), las tiras de sprites (96 cuadros para el gato, 12 para el panel) y las vistas de `previews/`. Embebe todo en `Nanini.swift` a partir de `Nanini.swift.in`. Edita la plantilla o los scripts, nunca `Nanini.swift` directamente:

```bash
python3 generar.py
```

Para revisar un cambio, `zsh pruebas/correr.sh` compila el plugin como lo hace BTT y corre las pruebas de comportamiento; `zsh pruebas/medir-cpu.sh etiqueta 60` mide la CPU de BetterTouchTool durante 60 s.

## Consumo

Core Animation reproduce los cuadros por su cuenta: cada capa recibe su tira una sola vez y una animación por pasos mueve la ventana visible, así que el plugin no tiene un timer por cuadro. El estado se revisa una vez por segundo y solo en el widget que está en pantalla.

## Créditos

Pixel art y código propios, a partir de las fotos de un gato blanco de verdad. El código se publica bajo licencia MIT.
