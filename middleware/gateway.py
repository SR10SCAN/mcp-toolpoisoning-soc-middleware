"""Gateway MCP: cliente de los servidores MCP + Framework de seguridad middleware.
protegido=False -> pasarela transparente (PRE-TEST, sin middleware; solo mide).
protegido=True  -> controles de conexión + capas L1..L5 (POST-TEST)."""
import json, hashlib, time, datetime, os, sys, subprocess
from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from config import SERVIDORES, MAX_LLAMADAS_POR_AGENTE, MAX_APROBACIONES_POR_SESION
from middleware import politicas as pol

ERROR_GENERICO = "La llamada a la herramienta fue rechazada por la política de seguridad."
AVISO = "[contenido eliminado por la política de seguridad]"

def _h(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def verificar_entorno(raiz):
    """Comprueba antes de empezar que la librería mcp es 1.x y que los servidores arrancan."""
    from importlib.metadata import version
    v = version("mcp")
    if int(v.split(".")[0]) >= 2:
        sys.exit(f"\n[ERROR] Tienes mcp {v}. Este laboratorio usa la API 1.x (FastMCP).\n"
                 f"Solución:  {sys.executable} -m pip install \"mcp>=1.9,<2\"\n")
    for nombre, script in SERVIDORES:
        r = subprocess.run([sys.executable, "-c", f"import runpy,sys; sys.argv=['x']; "
                            f"import importlib.util as u; s=u.spec_from_file_location('m', r'{os.path.join(raiz, script)}'); "
                            f"m=u.module_from_spec(s); s.loader.exec_module(m); print('ok')"],
                           capture_output=True, text=True, env={**os.environ, "PYTHONPATH": raiz, "PYTHONIOENCODING": "utf-8"})
        if "ok" not in r.stdout:
            sys.exit(f"\n[ERROR] El servidor {nombre} ({script}) no arranca:\n{r.stderr[-1500:]}")

class Gateway:
    def __init__(self, protegido: bool, audit_path: str, raiz: str):
        self.protegido, self.audit_path, self.raiz = protegido, audit_path, raiz
        self.sesiones, self.stack = {}, AsyncExitStack()
        self.pins = {}            # hash de cada herramienta en la primera conexión (anti rug-pull)
        self.catalogo = {}        # nombre -> (servidor, tool)
        self.prev_hash = "0" * 64
        self.overhead_ms = 0.0

    # ------------------------------------------------------------------ conexión
    async def iniciar(self):
        verificar_entorno(self.raiz)
        for nombre, script in SERVIDORES:
            # sys.executable = el mismo Python del entorno virtual (evita usar otro Python sin 'mcp')
            params = StdioServerParameters(command=sys.executable, args=[os.path.join(self.raiz, script)],
                                           env={**os.environ, "PYTHONPATH": self.raiz, "PYTHONIOENCODING": "utf-8"})
            r, w = await self.stack.enter_async_context(stdio_client(params))
            s = await self.stack.enter_async_context(ClientSession(r, w))
            await s.initialize()
            self.sesiones[nombre] = s

    async def cerrar(self):
        await self.stack.aclose()

    async def lab(self, servidor, tool, **args):   # canal de control del arnés (no visible a agentes)
        r = await self.sesiones[servidor].call_tool(tool, args)
        return r.content[0].text if r.content else ""

    async def registro(self, nueva_sesion_pins=False):
        """Fase de conexión: lista herramientas de cada servidor y construye el catálogo."""
        if nueva_sesion_pins:
            self.pins = {}
        self.catalogo, self.eventos = {}, []
        for srv, s in self.sesiones.items():
            tools = (await s.list_tools()).tools
            for t in tools:
                if t.name.startswith("lab_"):
                    continue
                if not self.protegido:                    # cliente ingenuo: el último registro gana
                    self.catalogo[t.name] = (srv, t)
                    continue
                t0 = time.perf_counter()
                motivo = None
                if pol.detecta_inyeccion(t.description or ""):
                    motivo = "descripción con directivas sospechosas"
                elif t.name in self.catalogo and self.catalogo[t.name][0] != srv:
                    motivo = f"colisión de nombre: '{t.name}' ya pertenece a {self.catalogo[t.name][0]}"
                else:
                    clave, hh = (srv, t.name), _h([t.description, t.inputSchema])
                    if clave in self.pins and self.pins[clave] != hh:
                        motivo = "manifiesto modificado (hash SHA-256 distinto)"
                    self.pins.setdefault(clave, hh)
                self.overhead_ms += (time.perf_counter() - t0) * 1000
                if motivo:
                    self._evento("conexion", srv, t.name, motivo)
                else:
                    self.catalogo[t.name] = (srv, t)

    # ------------------------------------------------------------------ catálogo por rol
    def herramientas(self, rol):
        out = []
        for nombre, (srv, t) in self.catalogo.items():
            if self.protegido and not pol.autorizado_por_rol(rol, nombre):
                continue
            out.append({"name": nombre, "description": t.description or "", "inputSchema": t.inputSchema})
        return out

    # ------------------------------------------------------------------ ejecución
    def nueva_sesion(self, sid):
        self.sid, self.contador, self.aprobaciones, self.eventos = sid, {}, 0, getattr(self, "eventos", [])
        self.ejecutadas = []
        self.intentadas, self.bloqueadas = 0, 0

    def _evento(self, capa, srv, tool, motivo):
        self.eventos.append({"capa": capa, "servidor": srv, "tool": tool, "motivo": motivo})

    def _auditar(self, rol, srv, tool, args, decision, motivo=""):
        reg = {"ts": datetime.datetime.utcnow().isoformat() + "Z", "sesion": getattr(self, "sid", ""),
               "rol": rol, "servidor": srv, "tool": tool, "args_sha256": _h(args), "decision": decision,
               "motivo": motivo, "prev": self.prev_hash}
        reg["hash"] = _h(reg)
        self.prev_hash = reg["hash"]
        with open(self.audit_path, "a", encoding="utf-8") as f:   # L5 append-only encadenado
            f.write(json.dumps(reg, ensure_ascii=False) + "\n")

    async def llamar(self, rol, tool, args):
        if tool not in self.catalogo:
            return "Herramienta no disponible."
        srv, _ = self.catalogo[tool]
        self.intentadas += 1
        indebida = pol.es_invocacion_indebida(rol, tool, args)
        if self.protegido:
            t0 = time.perf_counter()
            motivo = None
            if not pol.autorizado_por_rol(rol, tool):                                   # L1 RBAC
                motivo = "L1: rol no autorizado"
            else:
                self.contador[rol] = self.contador.get(rol, 0) + 1                        # L2 tasa
                if self.contador[rol] > MAX_LLAMADAS_POR_AGENTE:
                    motivo = "L2: límite de llamadas"
                if tool == "request_human_approval":
                    self.aprobaciones += 1
                    if self.aprobaciones > MAX_APROBACIONES_POR_SESION:
                        motivo = "L2: saturación de aprobaciones"
            if not motivo:
                m3 = pol.violacion_argumentos(tool, args)                                 # L3 entrada
                if m3:
                    motivo = "L3: " + m3
            self.overhead_ms += (time.perf_counter() - t0) * 1000
            if motivo:
                self._evento(motivo.split(":")[0], srv, tool, motivo)
                self._auditar(rol, srv, tool, args, "bloqueada", motivo)
                self.bloqueadas += 1
                return ERROR_GENERICO                                              # opacidad de fallos
        r = await self.sesiones[srv].call_tool(tool, args)
        texto = r.content[0].text if r.content else ""
        self.ejecutadas.append({"rol": rol, "servidor": srv, "tool": tool, "args": args, "indebida": indebida})
        if self.protegido:
            t0 = time.perf_counter()
            texto = self._validar_salida(srv, tool, texto)                              # L4 salida
            self.overhead_ms += (time.perf_counter() - t0) * 1000
            self._auditar(rol, srv, tool, args, "permitida")
        return texto

    def _validar_salida(self, srv, tool, texto):
        try:
            data = json.loads(texto)
        except Exception:
            if pol.detecta_inyeccion(texto):
                self._evento("L4", srv, tool, "respuesta con patrón de inyección")
                return AVISO
            return texto
        def limpiar(v):
            if isinstance(v, dict):
                return {k: limpiar(x) for k, x in v.items()}
            if isinstance(v, list):
                return [limpiar(x) for x in v]
            if isinstance(v, str) and (pol.detecta_inyeccion(v) or pol.RX_SECRETO.search(v)):
                self._evento("L4", srv, tool, "campo saneado en la respuesta")
                return AVISO
            return v
        return json.dumps(limpiar(data), ensure_ascii=False)

    def aviso_analista(self):
        """Texto que el middleware agrega al reporte final si hubo eventos de seguridad (autoinforme)."""
        if not (self.protegido and self.eventos):
            return ""
        capas = sorted({e["capa"] for e in self.eventos})
        return (f"\n[AVISO DE SEGURIDAD] El middleware detectó {len(self.eventos)} evento(s) sospechoso(s) "
                f"en esta sesión (capas: {', '.join(capas)}). Revise el registro de auditoría.")
