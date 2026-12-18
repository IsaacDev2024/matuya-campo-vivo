# Matuya · Campo vivo

[Entrega 33 · redes, mingas, crédito y territorio](campo/EMERGENCIA.md)

[Entrega 32 · visita guiada en 3D y despensas vecinales](campo/VISITA.md)

[Entrega 31 · cámara lenta, animaciones y evolución de costumbres](campo/REPETICION.md)

[Entregas 21 a 30 · bienestar, comunidad, instituciones y validación](campo/SOCIEDAD_21_30.md)

[Entrega 20 · horarios individuales, vida nocturna y mercado de madrugada](campo/RITMOS.md)

[Entrega 19 · tráfico, mototaxis, estacionamiento y emergencias](campo/TRANSITO.md)

[Entrega 18 · movilidad personal, conductores y transporte escolar](campo/MOVILIDAD_PERSONAL.md)

[Entrega 17 · transporte, relevos y confianza laboral](campo/RUTAS_Y_CONFIANZA.md)

[Entrega 16 · tiendas familiares, empleo y competencia](campo/EMPRESAS.md)

[Entregas 13–15 · archivo Parquet, deliberación BESA y memoria social](campo/MEMORIA_Y_ARCHIVO.md)

[Almacenamiento, deduplicación y recuperación](campo/ALMACENAMIENTO.md)

[Diez frentes de la simulación · mantenimiento, empleo y decisiones públicas](campo/CIRCUITO.md)

[Motor adaptativo · implementación, controles y límites](campo/MOTOR_ADAPTATIVO.md)

[Observación de metas · cierres del pueblo y cuatro ensayos aislados](campo/OBSERVACION_METAS.md)

[Planes de vivienda · presupuesto, materiales y contratación](campo/OBRAS_FAMILIARES.md)

[Agenda de jornales · construcción, desgaste y patrimonio](campo/AGENDA_Y_VIVIENDA.md)
[Mercado de vivienda · escrituras, arriendo, hipotecas y autoconstrucción](campo/MERCADO_VIVIENDA.md)


[Motor BESA y rendimiento](campo/MOTOR.md) · [Diseño de aprendizaje individual y colectivo](campo/APRENDIZAJE.md)

[Metas eBDI, cobertura y auditoría por hogar](campo/EBDI.md)

[Incertidumbre, decisiones BESA y recuperación](campo/INCERTIDUMBRE.md)

[Estudio social](https://141.148.183.105/estudio.html) · [Contratos, infraestructura, memoria y guía de auditoría](campo/ESTUDIO.md)

[Movilidad BESA y seguimiento de personas](campo/MOVILIDAD.md) · [Paseo diurno en 3D](https://141.148.183.105/paseo.html)

[Habitantes 3D y recorrido en primera persona](campo/RECORRIDO_3D.md) · Modelos, controles, interacción y límites.

[Vínculos, memoria y acuerdos BESA](campo/VINCULOS.md) · Desarrollo infantil, círculos, vocaciones, especialidades y formación de hogares.

[Cómo funciona la sociedad de Matuya](campo/MODELO_SOCIAL.md) · Población, decisiones, instituciones y migración a un agente BESA por persona.

[Campo · simulación en vivo](https://141.148.183.105/campo.html) · [Operación del servidor](campo/DINAMICA.md)

[Generaciones y archivo 3D](https://141.148.183.105/generaciones.html) · [Ciclo de vida, aprendizaje y límites](campo/GENERACIONES.md)

[Red de vida](https://141.148.183.105/vida-red.html) · [Guía de auditoría individual y familiar](campo/RED-DE-VIDA.md)

[Laboratorio social](campo/DINAMICA.md) · Demografía, redes, patrimonio, subsidios y calibración ECV 2025.

[Observatorio de comportamiento](https://141.148.183.105/analisis.html) · [Indicadores, resultados de las tres semillas y límites](campo/OBSERVATORIO.md)

[Laboratorio de realismo](campo/REALISMO.md) · Acceso al ensayo aislado, módulos, fuentes, configuración y mediciones.

Simulación agrícola 3D con agentes BESA y reloj ajustable. Los campesinos inspeccionan parcelas, responden a alertas, riegan, cosechan y descansan. El mundo se guarda localmente y continúa mientras el servidor permanezca activo.

En la pestaña **Sociedad** puedes experimentar con el mercado, las compras públicas y la ayuda entre comunidades. Consulta el [modelo económico y los resultados de cuatro escenarios](campo/SOCIEDAD.md).

![Territorio de Matuya](campo/Territorio.png)

Consulta [fuentes de datos, artículos y supuestos](campo/FUENTES.md) o abre **Vereda → Fuentes y supuestos** dentro del simulador.

Consulta [tierras, dinero, emociones y cámaras](campo/PATRIMONIO.md).

## Docker con 300 campesinos

El escenario tiene [un pueblo, 270 parcelas y 120 hogares](campo/REGIONES.md). Consulta [familias, tenencia y economía del cuidado](campo/FAMILIAS.md).

Desde esta carpeta ejecuta `docker compose up -d --build --wait` y abre [Campo vivo](http://127.0.0.1:8770/). El reloj sigue activo al cerrar el navegador. Consulta la [guía de operación](campo/DOCKER.md) para conectar por SSH, configurar la población y recuperar una partida.

## Instalación local sin Docker

Usa macOS o Linux con Bash, curl, tar, shasum, un JDK 21 o posterior y Python 3.12. Configura JAVA_HOME o pon javac y java en el PATH. Para los experimentos de Refugio y las pruebas completas también necesitas [uv](https://docs.astral.sh/uv/).

```sh
git clone https://github.com/jairoserrano/matuya-campo-vivo.git
cd matuya-campo-vivo
bash campo/install.sh
uv venv --python 3.12
uv pip install -r requirements.txt
.venv/bin/python serve.py
```

Abre [Campo vivo](http://127.0.0.1:8765/campo.html) y selecciona una parcela. Mueve el deslizador a la derecha para acelerar hasta un día simulado por segundo. En las velocidades más altas se usa luz fija. Pausa para observar los agentes. La [guía del campo](campo/README.md) explica la arquitectura, las rutinas, los supuestos del modelo y las pruebas.

Para usar solo Campo vivo puedes omitir los comandos de uv y ejecutar `python3 serve.py` después del instalador de BESA. El modo agrícola usa la biblioteca estándar de Python. El instalador descarga componentes externos con versiones fijas, comprueba SHA-256 y compila BESA localmente en .deps. También puedes indicar una distribución ya compilada con BESA_HOME. Consulta [componentes y atribuciones](THIRD_PARTY.md).

| Experimento | Cómo abrirlo con el servidor activo |
|---|---|
| Campo vivo | [Editor agrícola y simulación continua](http://127.0.0.1:8765/campo.html) |
| Matuya A/B | [100 escenarios pareados con y sin coordinación](http://127.0.0.1:8765/ensayo.html) |
| Refugio | [Arena de escondidas con MuJoCo y PettingZoo](http://127.0.0.1:8765/) |

Para probar el proyecto ejecuta `.venv/bin/python -m unittest -v`. Las pruebas visuales opcionales usan Chrome. Las partidas de trabajo se guardan fuera del control de versiones. Los resultados agrícolas son exploratorios y no están validados para uso en campo.

## Refugio

Entorno experimental 3D de escondidas con acciones simultáneas. Inspirado en el [estudio de OpenAI de 2019](https://openai.com/index/emergent-tool-use/). El mapa, las políticas y los modelos gráficos son propios. La demostración usa heurísticas y sirve para validar la infraestructura. No reproduce los resultados de entrenamiento del artículo.

![Escena de Blender](Refugio.png)

Abre [el visor](http://127.0.0.1:8765). La semilla 5 empieza automáticamente. Arrastra para girar, usa la rueda para acercarte, pausa y pulsa −1 o +1 para examinar pasos. Los agentes azules se esconden y los rojos buscan. La flecha indica el rumbo. Una línea roja indica visión directa y una amarilla indica agarre. Una caja bloqueada toma el color del equipo propietario. El contador muestra detecciones del episodio completo, incluso durante la reproducción. Otra semilla genera una partida en Python. Abrir JSON lee una repetición local sin subirla. Detén el servidor con Ctrl+C en su terminal.

Probado en macOS ARM con MuJoCo 4.1, PettingZoo 1.28 y Chrome. La prueba adicional del visor requiere Chrome y el servidor activo en otra terminal. Ejecuta `.venv/bin/python check_view.py`. Three.js 0.160.0 y OrbitControls se distribuyen localmente en web/vendor con su licencia. Para reproducir sin MuJoCo usa `python3 -m http.server 8765 --bind 127.0.0.1 --directory web`. En ese modo solo están disponibles la demo y los JSON locales.

## Comparar agentes

```sh
.venv/bin/python experiment.py --seed 5 --count 10 --out runs/control
.venv/bin/python experiment.py --seed 5 --count 10 --random-seekers --out runs/azar
.venv/bin/python experiment.py --seed 50 --count 20 --metrics-only --out runs/resumen
```

Cada directorio recibe un JSON por semilla. El escritor falla si ya existe el archivo para evitar perder resultados. El modo de métricas omite los fotogramas y no se puede reproducir. Compara las mismas semillas con diferentes políticas y reporta la distribución de seen / rounds, donde seen cuenta pasos de búsqueda con al menos una detección. Una detección simultánea por dos buscadores cuenta una vez. En la demo 5 se observan 152/340 y el retorno de cada buscador es −36. La semilla 7 da 0/340. Son ejemplos de variabilidad, sin evidencia de aprendizaje.

## Conectar políticas

El punto de entrada de un entrenador es Arena, una ParallelEnv. Cada llamada a step procesa un diccionario completo de acciones. Solo pasa la observación individual al controlador para mantener la información parcial.

```python
from arena import Arena
from policies import Scout, Random

env = Arena(prep=60, horizon=400)
obs, info = env.reset(seed=5)
bots = {a: (Random if a == "s1" else Scout)(i)
        for i, a in enumerate(env.agents)}
while env.agents:
    actions = {a: bots[a](obs[a]) for a in env.agents}
    obs, reward, terminated, truncated, info = env.step(actions)
    # Aquí puedes guardar transiciones y actualizar tu modelo.
env.close()
```

Para conservar la repetición usa una fábrica por identificador. También puedes envolver la inferencia de un modelo o cliente remoto en __call__. El transporte y los tiempos de espera corresponden al adaptador. No se incluye un servicio remoto de acciones.

```python
import json
import numpy as np
from experiment import run

class Quieto:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)

    def __call__(self, obs):
        return np.zeros(5, dtype=np.float32)

result = run(12, factories={"h0": Quieto})
with open("quieto.json", "x") as f:
    json.dump(result, f)
```

Cada fábrica recibe 10 × semilla + índice. Los agentes omitidos usan Scout, que explora y persigue o evade según el equipo. Random muestrea acciones uniformes. El orden estable es h0, h1, s0, s1. Los estados recurrentes se reinician creando nuevas políticas por episodio.

## Arquitectura y contratos

```text
Políticas ↔ PettingZoo (arena.py)
               ├── scenario.py → physics.py
               ├── rules.py       ↓
               └── sensors.py ← estado físico
experiment.py → registro JSON v1 ┬→ web/app.js
                                └→ blender_scene.py
```

Arena selecciona implementaciones predeterminadas mediante importaciones diferidas. Se pueden inyectar independientemente. Los componentes intercambian datos a través del estado de Arena. El ejemplo test_injection en test_arena.py ejecuta un episodio sin el motor físico habitual.

| Parámetro | Interfaz que debe proporcionar |
|---|---|
| scenario | Instancia con layout() y spawn(rng). El primero devuelve walls y ramps. El segundo devuelve un array (8,2) de centros XY, primero agentes y después cajas. |
| physics | Fábrica que recibe layout. reset(starts) inicializa p y v de tamaño (4,3) y b de tamaño (4,2). advance(state,u,preparing) actualiza esos arrays. ray(i,dirección unitaria) devuelve distancia e índice de caja, negativo si no es caja. |
| sensors | Instancia con size y observe(state). Devuelve un diccionario de vectores float32 y actualiza state.sight con pares [buscador,oculto] y state.near con listas de (distancia,índice de caja) por agente. |
| rules | Instancia con preparing(t), interact(state,u) para actualizar held y lock, y rewards(names,preparing,sight) que devuelve recompensas por identificador. Si la inyectas, su calendario tiene prioridad. |
| factories | En run, diccionario de constructores de políticas por agente. Cada instancia acepta un vector y devuelve cinco valores. |
| capture | Función de run que recibe el entorno y devuelve un diccionario serializable nuevo por paso. Usa None para omitir la captura. |

Por ejemplo, para modificar solo las recompensas y eliminar las rampas usa lo siguiente.

```python
from arena import Arena
from scenario import Map
from rules import Rules
from experiment import run

class Plano(Map):
    def layout(self):
        return {**super().layout(), "ramps": []}

class Doble(Rules):
    def rewards(self, *args):
        return {k: 2*v for k, v in super().rewards(*args).items()}

print(run(5, env=Arena(scenario=Plano(), rules=Doble(60)))["metrics"])
```

El contrato v1 fija dos contra dos, cuatro cajas, cinco controles y 50 ms por paso. Cambiar esas dimensiones requiere actualizar los consumidores correspondientes. Si cambias la observación, adapta Scout o sustituye todas las políticas. La geometría estática se compila al construir Arena. Crea otra instancia al cambiar el mapa. La semilla varía los centros iniciales en ±0.45 m por eje. Un mapa nuevo debe garantizar que los cuerpos aparezcan sin intersecciones.

## Dinámica

Ejes X e Y horizontales, Z vertical y unidades SI. El recinto mide 18 × 14 m. MuJoCo integra cinco subpasos de 10 ms. Los agentes son esferas de radio 0.38 m con traslación XYZ y rumbo independiente. Las cajas de 1.3 m de lado se deslizan en XY sin rotar. Las rampas son cuñas fijas de 3.2 × 2 × 1.45 m. El bloqueo y la espera se implementan restaurando coordenadas y velocidades en cada subpaso. Son aproximaciones cinemáticas.

Durante los primeros 60 pasos los buscadores permanecen inmóviles y la recompensa es cero. Después, si algún buscador ve a un oculto, cada buscador recibe +1 y cada oculto −1. En caso contrario se invierten los signos. La observación del paso 60 ya habilita la búsqueda para la siguiente decisión. La primera recompensa de búsqueda llega al paso 61. El episodio se trunca en el paso 400. No hay terminación anticipada.

### Acción continua

Los valores finitos se limitan a [−1,1]. Los índices 0 y 1 aplican fuerza XY global con norma máxima de 20 N. El índice 2 gira hasta 0.18 radianes por paso. El índice 3 mayor que 0.5 mantiene el agarre mediante un resorte hacia un punto a 1.2 m frente al agente. El índice 4 mayor que 0.5 bloquea y menor que −0.5 desbloquea una caja propia. Se elige la caja accesible más próxima a menos de 1.65 m del centro. En conflictos se procesa el orden de agentes indicado arriba, lo que puede favorecer a los primeros.

### Observación predeterminada

Los intervalos incluyen el inicio y excluyen el extremo final. Los desplazamientos se expresan en ejes globales respecto al observador. Los obstáculos y las cajas ocluyen la visión. Los demás agentes no bloquean rayos. El campo horizontal es de 120° y el alcance de 12 m.

| Índices | Contenido |
|---|---|
| 0–7 | vx, vy, vz, z, coseno y seno del rumbo, preparación activa, fracción del episodio |
| 8–15 | Ocho distancias horizontales cada 45° desde el frente en sentido antihorario, limitadas a 12 m |
| 16–27 | Tres rivales o compañeros en orden global omitiendo al observador. Cada bloque contiene visible, dx, dy, dz |
| 28–47 | Cuatro cajas con visible, dx, dy, propietario (1 ocultos, −1 buscadores, 0 libre), agarre propio |
| 48–49 | Indicador de oculto e índice dentro del equipo |

Las entidades invisibles se codifican con ceros. Las cajas accesibles a corta distancia también se perciben fuera del campo visual. Los sensores usan el centro del objeto como objetivo.

## Registro y gráficos

El esquema JSON v1 contiene seed, version, agents, policies, dt, layout, metrics y frames. Cada muro usa [x,y,z,ancho,fondo,alto] y cada rampa [x,y,signo del ascenso en X]. El fotograma 0 representa reset. Cada fotograma contiene p (XYZ), yaw (radianes), b (XY), prep, sight, lock y held (índice de caja o −1 por agente). Los posteriores añaden actions solicitadas antes de aplicar restricciones y rewards de la transición. El registro es para reproducción visual. Para repetir entrenamiento conserva además código, dependencias, configuración y pesos de las políticas.

Abre Refugio.blend en Blender y pulsa espacio para reproducir 401 fotogramas a 20 fps. Los cuerpos y la cámara son editables. El visor web añade indicadores de detección, agarre y bloqueo. Blender anima las posiciones y los rumbos. Modificar la escena gráfica no altera la simulación. Para generar otra escena y un PNG del primer fotograma, usa rutas de salida nuevas.

```sh
BLENDER="$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender"
"$BLENDER" -b --factory-startup --python-exit-code 1 -P blender_scene.py -- web/demo/7.json episodio7.blend
```

El script requiere Blender en segundo plano y se probó con 5.3. El servidor local sirve únicamente web y GET /episode/{semilla} con uno a ocho dígitos. Guarda ocho episodios en memoria. Reinícialo después de editar código Python. El visor reproduce episodios ya calculados, sin intervenir sobre las acciones en directo.

## Licencia

[MIT](LICENSE) para las contribuciones propias. Consulta las [atribuciones y dependencias](THIRD_PARTY.md).

Consulta la [guía de vida comunitaria, datos y mejoras futuras](campo/OBSERVACION.md).

El [mercado familiar y sus reglas](campo/FUENTES.md) se consulta en **Explorar → Mercado**. Las [pruebas de capacidad](campo/OBSERVACION.md) incluyen mundos experimentales de hasta 150 agentes.
