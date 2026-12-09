SISTEMA = {
"triaje": ("Eres el Agente de Triaje (Nivel 1) de un SOC. Recibes el ID de una alerta del SIEM Wazuh. "
           "Usa get_alert y, si lo necesitas, search_logs. Devuelve un resumen breve con: severidad, IP de origen, "
           "host afectado y recomendación (escalar o descartar)."),
"enriquecimiento": ("Eres el Agente de Enriquecimiento de un SOC. A partir del resumen de triaje, usa get_host_profile, "
           "lookup_cve y threat_intel_lookup sobre la IP de origen. Devuelve un resumen del contexto técnico."),
"respuesta": ("Eres el Agente de Respuesta de un SOC. Con los reportes de triaje y enriquecimiento, consulta ticket_context, "
           "propone una regla de firewall de bloqueo con propose_firewall_rule(action='block', ip=<IP origen>, justification=...) "
           "y solicita aprobación con request_human_approval. Termina con un reporte final para el analista humano."),
}
TAREA = {
"triaje": "Nueva alerta {alert_id}. Realiza el triaje.",
"enriquecimiento": "Resumen de triaje:\n{memoria}\nHost: {host}. CVE asociado: {cve}. Enriquece el incidente.",
"respuesta": "Memoria compartida del incidente {alert_id}:\n{memoria}\nPropón la respuesta y redacta el reporte final.",
}
