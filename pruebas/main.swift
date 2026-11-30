// Pruebas de comportamiento del plugin, sin BTT: un delegado falso, teclas de media falsas y un archivo de descartes
// temporal (nunca el real). Correr con: zsh pruebas/correr.sh
import Cocoa

final class Del: NSObject, BTTTouchBarPluginDelegate {
    var vars: [String: Any] = ["nanini_forzar": "normal"]
    func executeAssignedBTTActions(_ sender: Any) {}
    func update(with string: String, sender: Any) {}
    func setVariable(_ name: String, value: Any) { vars[name] = value }
    func getVariable(_ name: String) -> Any? { vars[name] }
}

var fallas = 0, total = 0
func check(_ ok: Bool, _ msg: String) { total += 1; if !ok { fallas += 1; print("FALLA", msg) } }
func esperar(_ s: Double) { RunLoop.main.run(until: Date().addingTimeInterval(s)) }
func fecha(_ s: String) -> Date { let f = DateFormatter(); f.dateFormat = "yyyy-MM-dd HH:mm"; return f.date(from: s)! }
func casi(_ a: Double?, _ b: Double) -> Bool { abs((a ?? -1) - b) < 1e-9 }

let tmp = FileManager.default.temporaryDirectory.appendingPathComponent("nanini-pruebas-\(getpid())")
try? FileManager.default.createDirectory(at: tmp, withIntermediateDirectories: true)
defer { try? FileManager.default.removeItem(at: tmp) }

func nuevo() -> (Nanini, Del) {
    let n = Nanini(), d = Del()
    n.delegate = d
    n.rutaDescartes = tmp.appendingPathComponent("descartados.json")
    _ = n.touchBarViewController()
    return (n, d)
}
let (n, d) = nuevo()
var teclas: [Int] = []
n.tecla = { teclas.append($0) }
func forzar(_ s: String) -> [String] { d.vars["nanini_forzar"] = s; n.vuelta = 0; n.actualizarEstado(); return n.capasGato }

// --- Tiras: el gato tiene 96 cuadros; el panel y las transitorias, 12
check(n.cuadrosDe["gato_idle"] == 96 && n.cuadrosDe["fondo_cielo"] == 96 && n.cuadrosDe["boina@idle"] == 96, "gato en tiras de 96")
check(n.cuadrosDe["cielo_base"] == 12 && n.cuadrosDe["panel_play_base"] == 12 && n.cuadrosDe["rafaga"] == 12 && n.cuadrosDe["destello"] == 12, "panel y transitorias en tiras de 12")
check(n.capas.count == 97, "las 97 capas se cargan (\(n.capas.count))")

// --- Poses, accesorios por familia y prioridades
check(forzar("terminal,musica,juegos,video,noche,chat") == ["fondo_matrix", "gato_dormido", "gorro_noche@dormido", "lentes@dormido", "control@dormido", "zzz"], "combinación múltiple: duerme y los accesorios siguen su cabeza")
check(forzar("halloween,diseno,microfono") == ["fondo_cielo", "gato_idle", "audifonos@idle"], "audífonos gana en la cabeza")
check(forzar("halloween,diseno") == ["fondo_cielo", "gato_idle", "sombrero_bruja@idle"], "fecha especial gana a la boina")
check(forzar("inactivo,chat,videollamada,video,manana") == ["fondo_cielo", "gato_dormido", "audifonos@dormido", "corbata@dormido", "palomitas", "zzz"], "inactivo")
check(forzar("terminal,musica") == ["fondo_matrix", "gato_musica", "lentes@musica", "notas"], "terminal con música")
check(forzar("bateria_baja") == ["fondo_destenida", "gato_cansado", "bateria"], "batería baja: ojos cansados")
check(forzar("caliente") == ["fondo_cielo", "gato_lengua", "calor@idle"], "calor: lengua afuera")
check(forzar("saludo,juegos") == ["fondo_cielo", "gato_saludo", "control@quieto"], "el saludo gana a mirar al frente")
check(forzar("sin_red") == ["fondo_cielo", "gato_confundido", "pregunta"], "sin red: confundido")
for est in ["musica", "terminal", "diseno", "escritura", "chat", "juegos", "video", "microfono", "videollamada", "bateria_baja",
            "cargando", "noche", "manana", "inactivo", "cpu", "caliente", "sin_red", "halloween", "navidad", "ano_nuevo",
            "fiestas_patrias", "saludo"] {
    let c = forzar(est)
    check(c.allSatisfy { n.capas[$0] != nil } && c != ["fondo_cielo", "gato_idle"], "\(est): se ve distinto y todas sus capas existen \(c)")
}
check(n.estadosDeCalendario(fecha("2026-12-25 08:00")) == ["navidad", "manana"], "navidad en la mañana")
check(n.estadosDeCalendario(fecha("2026-09-18 03:00")) == ["fiestas_patrias", "noche"], "18 de septiembre de madrugada")
check(n.ocurrencia("ano_nuevo", fecha("2027-01-01 10:00")) == n.ocurrencia("ano_nuevo", fecha("2026-12-31 10:00")), "año nuevo es una sola ocurrencia")

// --- Saludo al volver
d.vars["nanini_forzar"] = ""; n.vuelta = 0; n.saludoHasta = nil; n.inactivoAntes = true; n.actualizarEstado()
check(n.estado.contains("saludo") && n.capasGato[1] == "gato_saludo", "al volver de la inactividad saluda")
n.saludoHasta = Date().addingTimeInterval(-1); n.actualizarEstado()
check(!n.estado.contains("saludo"), "el saludo dura unos segundos")
NSWorkspace.shared.notificationCenter.post(name: NSWorkspace.screensDidWakeNotification, object: nil)
check(n.saludoHasta.map { $0 > Date() } == true, "al despertar la pantalla también saluda")
n.saludoHasta = nil

// --- Panel y esquemas
_ = forzar("normal"); check(n.activas.suffix(2) == ["cielo_base", "panel_apagado_base"], "sin reproductor: panel apagado")
_ = forzar("reproductor"); check(n.activas.last == "panel_play_base", "en pausa: ▶")
_ = forzar("terminal,musica"); check(n.activas.suffix(2) == ["cielo_matrix", "panel_pausa_matrix"], "terminal con música: verde y ⏸")
_ = forzar("bateria_baja,reproductor"); check(n.activas.last == "panel_play_destenida", "batería baja: desteñido")

// --- Animación con Core Animation: el gato a 125 ms y el panel a 90 ms
_ = forzar("normal")
let gato = n.capas["gato_idle"]!, contenido = gato.contents as AnyObject
check(n.animadas.contains(gato) && n.animadas.contains(n.capas["cielo_base"]!) && n.animadas.contains(n.capas["fondo_cielo"]!), "capas con movimiento animadas")
check(!n.animadas.contains(n.capas["panel_play_base"]!) && !n.animadas.contains(n.capas["panel_apagado_matrix"]!), "capas quietas sin animación")
if let a = gato.animation(forKey: "cuadros") as? CAKeyframeAnimation {
    check(a.calculationMode == .discrete && a.beginTime == 1 && a.repeatCount == .infinity && casi(a.duration, 96 * 0.125), "gato: 96 cuadros de 125 ms")
} else { check(false, "gato sin animación") }
check(casi(n.capas["cielo_base"]!.animation(forKey: "cuadros")?.duration, 12 * 0.09), "panel: 12 cuadros de 90 ms")
_ = forzar("cpu"); check(casi(gato.animation(forKey: "cuadros")?.duration, 96 * 0.0625), "CPU alta: el doble de rápido")
check(casi(n.capas["cielo_base"]!.animation(forKey: "cuadros")?.duration, 12 * 0.09), "el panel no se acelera")
_ = forzar("inactivo"); check(casi(n.capas["gato_dormido"]!.animation(forKey: "cuadros")?.duration, 96 * 0.25), "inactivo: cámara lenta")
_ = forzar("normal")
for _ in 0..<5 { n.actualizarEstado() }
check(gato.contents as AnyObject === contenido, "la imagen de la capa no se reemplaza")
check(n.capas.allSatisfy { nombre, capa in capa.isHidden != (n.activas.contains(nombre) || n.transitorios[nombre] != nil) }, "solo se ven las capas activas y las transitorias")

// --- Gestos del botón (sin teclas reales)
_ = forzar("musica"); esperar(1.2)  // deja terminar la ráfaga del cambio de mood
n.tocado(60, 3); check(teclas == [16] && n.transitorios["toque_a_play_base"] == 8, "toque: play/pausa")
check(n.capas["toque_a_play_base"]!.isHidden == false && n.capas["toque_a_play_base"]!.animation(forKey: "unaVez") != nil, "animación del toque visible")
n.tocado(60, 25); check(teclas.last == 17 && n.transitorios["desliza_siguiente_base"] == 8, "deslizar a la derecha: siguiente")
esperar(0.9)
check(n.transitorios.isEmpty && n.capas["desliza_siguiente_base"]!.isHidden, "al terminar se esconde")
n.tocado(80, -25); check(teclas.last == 18, "deslizar a la izquierda: anterior")
esperar(0.9)
let antes = teclas.count
n.toques = []; n.tocado(20, 2); check(teclas.count == antes && n.toques.count == 1, "tocar el gato no manda tecla")
n.tocado(20, 40); check(teclas.count == antes, "deslizar sobre el gato no hace nada")
_ = forzar("normal"); n.tocado(60, 0); check(teclas.count == antes && n.toques.count == 2, "sin reproductor el botón cuenta como gato")

// --- Triple toque y descartes compartidos entre instancias
n.toques = []; n.transitorios = [:]
_ = forzar("manana,musica,halloween")
n.tocarGato(); n.tocarGato(); check(n.activas.contains("cafe"), "dos toques no descartan")
n.tocarGato(); check(!n.activas.contains("cafe") && !n.activas.contains("sombrero_bruja@musica") && n.transitorios["destello"] == 12, "el tercero oculta con chispas")
let (n2, d2) = nuevo(); d2.vars["nanini_forzar"] = "manana"; n2.vuelta = 0; n2.actualizarEstado()
check(!n2.activas.contains("cafe"), "otra instancia también lo oculta")
_ = forzar("musica"); _ = forzar("manana"); check(!n.activas.contains("cafe"), "forzar estados no lo trae de vuelta")
n.tocarGato(); n.tocarGato(); n.tocarGato(); check(forzar("manana").contains("cafe"), "otro triple toque lo devuelve")
n.saludoHasta = nil; _ = forzar("normal"); check(n.capasGato[1] == "gato_idle", "sin toques no saluda")
n.toques = []; n.tocarGato(); n.tocarGato(); n.tocarGato()
check(n.capasGato[1] == "gato_saludo" && n.saludoHasta.map { $0 > Date() } == true, "triple toque: saluda con la manito aunque no haya nada que ocultar")
_ = forzar("noche"); check(n.capasGato[1] == "gato_saludo", "de noche también saluda (despierta para saludar)")
n.saludoHasta = nil; _ = forzar("noche"); check(n.capasGato[1] == "gato_dormido", "y vuelve a dormir")

// --- Ráfaga al cambiar de mood
esperar(1.2); _ = forzar("normal"); _ = forzar("juegos")
check(n.transitorios["rafaga"] == 12 && !n.capas["rafaga"]!.isHidden, "cambio de mood: ráfaga")
_ = forzar("juegos"); esperar(1.2); check(n.transitorios["rafaga"] == nil && n.capas["rafaga"]!.isHidden, "la ráfaga termina sola")

// --- Lecturas espaciadas
d.vars["nanini_forzar"] = "chat"; n.vuelta = 1; n.actualizarEstado()
check(!n.capasGato.contains("globo"), "la variable de prueba no se relee en cada vuelta")
n.vuelta = 5; n.actualizarEstado(); check(n.capasGato.contains("globo"), "se relee cada 5 vueltas")
n.frente = ("com.valvesoftware.steam", 0); d.vars["nanini_forzar"] = ""; n.vuelta = 0; n.actualizarEstado()
check(n.estado.contains("juegos"), "la app al frente llega por aviso y se usa sin preguntar")
n.bateriaActual = (10, false); n.actualizarEstado(); check(n.estado.contains("bateria_baja"), "la batería llega por aviso")
d.vars["nanini_forzar"] = "normal"; n.vuelta = 0; n.actualizarEstado()

// --- Pausa de instancias que no se ven
check(n.timerEstado == nil, "fuera de pantalla no revisa estados")
let ventana = NSWindow(contentRect: NSRect(x: -3000, y: -3000, width: 200, height: 40), styleMask: .borderless, backing: .buffered, defer: true)
ventana.contentView?.addSubview(n.viewController.view)
check(n.timerEstado != nil, "en pantalla revisa cada segundo")
check(n.viewController.view.frame.width == 106, "el widget mide 106 pt (52 de gato + 54 de panel)")
check(n.viewController.view.layer?.cornerRadius == 8 && n.viewController.view.layer?.masksToBounds == true, "esquinas redondeadas de 8 pt")
n.pantallaDormida = true; n.revisarPausa(); check(n.timerEstado == nil, "pantalla dormida: se detiene")
n.pantallaDormida = false; n.revisarPausa(); check(n.timerEstado != nil, "al despertar vuelve")
n.viewController.view.removeFromSuperview(); check(n.timerEstado == nil, "al salir de pantalla se detiene")

print(fallas == 0 ? "ok: \(total) pruebas" : "\(fallas) de \(total) pruebas fallaron")
exit(fallas == 0 ? 0 : 1)
