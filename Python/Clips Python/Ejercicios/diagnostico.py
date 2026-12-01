import clips

# Datos de los 6 equipos (las rayas '-' se omiten para que tomen 'desconocido')
equipos_aula = [
    {"id": "pc01", "navega": "no", "ping_externo": "ok"},
    {"id": "pc02", "navega": "no", "ping_externo": "falla", "ping_gateway": "ok", "ip": "si", "led": "encendido"},
    {"id": "pc03", "navega": "no", "ping_externo": "falla", "ping_gateway": "ok", "ip": "si", "led": "encendido"},
    {"id": "pc04", "navega": "no", "ping_externo": "falla", "ping_gateway": "falla", "ip": "no", "led": "apagado"},
    {"id": "pc05", "navega": "no", "ping_externo": "falla", "ping_gateway": "falla", "ip": "no", "led": "encendido"},
    {"id": "pc06", "navega": "si", "ping_externo": "ok", "ping_gateway": "ok", "ip": "si", "led": "encendido"},
]

informe = []

def registrar(equipo, texto):
    informe.append((str(equipo), texto))

def insertar_equipos(env, lista_equipos):
    plantilla = env.find_template("equipo")
    for datos in lista_equipos:
        # Convertimos cada valor str a clips.Symbol
        hecho_simbolos = {k: clips.Symbol(v) for k, v in datos.items()}
        plantilla.assert_fact(**hecho_simbolos)

def explicar_diagnosticos(env):
    print("\n--- EXPLICACIÓN (CÓMO SE LLEGÓ AL DIAGNÓSTICO) ---")
    # Agrupamos los hechos 'equipo' y 'diagnostico' por id
    equipos_hechos = {}
    diagnosticos = {}
    
    for f in env.facts():
        if f.template.name == "equipo":
            equipos_hechos[str(f["id"])] = f
        elif f.template.name == "diagnostico":
            eq = str(f["equipo"])
            diagnosticos.setdefault(eq, []).append((str(f["problema"]), str(f["regla"])))

    for eq_id in sorted(equipos_hechos.keys()):
        if eq_id not in diagnosticos:
            print(f"[{eq_id}]: Sin problemas detectados (todo correcto o datos insuficientes).")
        else:
            pasos = [f"problema '{prob}' (deducido por {regla})" for prob, regla in diagnosticos[eq_id]]
            print(f"[{eq_id}]: " + " -> ".join(pasos))

# --- EJECUCIÓN PRINCIPAL ---
env = clips.Environment()
env.define_function(registrar)
env.load("red.clp")

# Puedes probar estrategias aquí: clips.Strategy.DEPTH o clips.Strategy.BREADTH
env.strategy = clips.Strategy.DEPTH 

env.reset()
insertar_equipos(env, equipos_aula)

print("--- EJECUCIÓN PASO A PASO (AGENDA) ---")
paso = 1
while True:
    agenda = [(a.name, a.salience) for a in env.activations()]
    if not agenda:
        break
    print(f"Ciclo {paso} | Agenda: {agenda}")
    env.run(1)
    paso += 1

print("\n--- INFORME DE ACCIONES ---")
for item in informe:
    print(item)

explicar_diagnosticos(env)