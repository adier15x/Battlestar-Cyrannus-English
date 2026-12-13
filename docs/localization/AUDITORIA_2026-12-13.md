# Auditoría bilingüe de Battlestar Cyrannus · 13 de diciembre de 2026

Se corrigieron **369 tokens visibles** en **19 archivos de juego** mediante **149 entradas** de la memoria de traducción. El lote cubre instrucciones de misión P0, prensa y estados narrativos P1, y una descripción portuaria P2. Quedan **8.552 entradas draft** en el inventario. El CSV de correcciones identifica la línea original española, el contexto, el campo, los dos textos ingleses y la evidencia de cada edición. [Correcciones](CORRECCIONES_2026-12-13.csv) · [Cobertura por archivo](AUDIT_COVERAGE_2026-12-13.csv)

## Revisiones comparadas

| Revisión | Commit | Árbol |
| --- | --- | --- |
| Inglés inicial, `main` | `1918da89e736c760a02b35e155c2dfdd049245a9` | `117e5435984b3429dd2bf220ee84f381b978e0e0` |
| Español de referencia | `a8e6fcde2c4ec2c169f17d3503897162fc813437` | `07acd8d3749315b0347eb574dc1a0f5fcbb1f962` |
| Español, HEAD consultado | `94f60014b96a25d672605ccc37f6b8013d1d9e1a` | `2c29347cbda67eafef814feb689478fefb378428` |
| Inglés, último commit con cambios de juego | `c0ea6b49c418614658b2dcef3ccf5ef84269f62a` | `0bdda7bd2bf5b401c371a018f9400afc47816552` |

Ambos clones partieron de `main`, limpios y alineados con `origin/main`. El lote se guardó localmente en `audit/english-localization-2026-12-13`. El subárbol inglés `data/` del lote es `2a98028128f972c1a466662b5c84096122949643`. El clon español terminó limpio en el mismo HEAD. La rama de trabajo quedó sin merge ni push.

El HEAD español cambia 28 archivos frente a la referencia fijada, con 9.821 inserciones y 69 eliminaciones. Incluye cambios de lógica en Némesis, despliegues y recuperación de los escuadrones, además de documentación y verificadores nuevos. Las correcciones inglesas siguen la lógica de la referencia fijada. [Comparación española](https://github.com/adier15x/Battlestar-Cyrannus/compare/a8e6fcde2c4ec2c169f17d3503897162fc813437...94f60014b96a25d672605ccc37f6b8013d1d9e1a)

## Método y alcance

- Se revisó la documentación del repositorio. La búsqueda de `AGENTS.md` en ambos clones no devolvió archivos. Se verificó la línea base inglesa antes de editar.
- Se leyó el inventario con `csv.DictReader` conservando comillas y saltos de línea CSV. Se agruparon filas por archivo, contexto, campo, fuente y estado. Los datos de juego contienen 6.652 fuentes distintas, 1.927 pares archivo/contexto y 19 campos distintos. Los filtros de texto señalaron 1.241 candidatos de negación, 124 de alternativas, 2.505 de cantidades y 952 de objetivos. Los grupos se solapan y son candidatos para revisión.
- Se cotejaron identificadores y nodos de misión, ramas, NPC, opciones y acciones de cada facción. El cotejo de tokens usa archivo, posición dentro de la línea y árbol jerárquico de nodos. Las inserciones de alias se tienen en cuenta al emparejar líneas. El verificador del lote restringe el cambio a las ocurrencias del CSV, compara los árboles parseados y exige igualdad de bytes en el resto de las líneas.
- Cada entrada modificada de la memoria se contrastó con todas sus ocurrencias. Se conservaron la puntuación estructural y los delimitadores del token. En las 26 correcciones con variables se verificaron su ortografía, orden y multiplicidad. Las noticias conservaron los separadores del original.
- Se revisaron los nombres en `DISPLAY_ALIASES.csv`, en definiciones cargadas por el motor y en los NPC. `Hera Gateway` es el nombre explícito de la definición jugable, aunque la tabla contiene `Hera Threshold` para el mismo identificador. El parche posterior de datos para `Paso de Tauron` establece `Tauron Pass`. Los nombres de los NPC y los encabezados persistentes se conservaron. [Alias de visualización](DISPLAY_ALIASES.csv) · [Carga de archivos en 0.11.4](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/Files.cpp) · [Nombres de sistemas en 0.11.4](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/System.cpp)

## Hallazgos y cambios

| Prioridad | Ocurrencias | Corrección |
| --- | ---: | --- |
| P0 | 147 | Janus usa `Sable's Cartular`, la bodega, el escáner de carga y la instrucción de evitar el abordaje. Meridian 03, 04 y 06 distinguen el abordaje, el escaneo de equipamiento y el escaneo de carga, con los nombres visibles, los retornos y las alternativas. Changing Front 2 aclara el objetivo de inhabilitar al `Jump Control Tender` o preservar ambos transportes y destruir o capturar a sus dos atacantes. Se verificaron los destinos y los 140.000 créditos de ambas facciones. También se corrigieron objetivos de Ghost Convoy, Custody, el reconocimiento minero, Jano, Sector, Ragnar, Undertow, Deadlock y Lantern. |
| P1 | 221 | La prensa usa `Colonial Dispatch Desk` y `Cylon Dispatch Desk`, `unit citation`, tiempos pasados y versiones coherentes entre el despacho y la sala de lectura para Wayfarer y Lantern. Se preservaron los corredores, los equipos reconocidos y la incertidumbre sobre bajas o control. Némesis distingue el regreso de Kestrel en otro casco y el relevo de Mara Venn por Tamsin Roe. Se alinearon los avisos de captura o desaparición de Peregrine y Mnemosyne en Operation Lantern y la descripción de `A0 Astromech Socket`. |
| P2 | 1 | Forgewater Repair Dock usa `docking arms`, `passing freighters` y `moorings`. |

En Changing Front la rama de convoy exige supervivencia mediante `save` y eliminación de las dos naves mediante `kill`. La rama de sabotaje activa `disable`. El código de 0.11.4 registra la captura por el jugador como pérdida de la nave para la condición correspondiente. En Némesis se cotejaron las seis misiones de Lost Routes XVIII–XX, las rutas de duelo y tregua, los reintentos y la supervivencia del mensajero. Se distinguen los flags del antagonista Kestrel de los del piloto homónimo de Peregrine. Los avisos de escuadrón corregidos son cuerpos de registros de captura, con sus marcadores de desaparecido, recuperación y muerte intactos. [Eventos y objetivos de NPC en 0.11.4](https://github.com/endless-sky/endless-sky/blob/v0.11.4/source/NPC.cpp)

| Archivo de juego | Ocurrencias | Archivo de juego | Ocurrencias |
| --- | ---: | --- | ---: |
| `operation_lantern.txt` | 118 | `ghost_convoy.txt` | 13 |
| `cyrannus_dispatch.txt` | 89 | `sector_campaign.txt` | 6 |
| `operation_meridian.txt` | 38 | `siege_of_ragnar.txt` | 6 |
| `nemesis.txt` | 26 | `deadlock_second_wave.txt` | 6 |
| `changing_front.txt` | 22 | `janus_uprising_side_stories.txt` | 5 |
| `custody_salvage.txt` | 20 | `industry_missions.txt` | 4 |
| `zz_cyrannus_continuity10.txt` | 4 | `zz_cyrannus_licenses16.txt` | 4 |
| `the_undertow.txt` | 4 | `agffa_recursos.txt` | 1 |
| `industry_ships.txt` | 1 | `jano_campaign06.txt` | 1 |
| `puertos_de_cyrannus.txt` | 1 | | |

Los dos commits de datos y localización suman 887 líneas agregadas y 887 eliminadas en 21 archivos, incluidas la memoria y el inventario regenerado. La comparación de estructura confirmó igualdad de identificadores, referencias, lógica, valores y acciones fuera de los tokens autorizados. Los recursos y los alias registrados se conservaron.

## Inventario antes y después

| Medida | Antes | Después |
| --- | ---: | ---: |
| Archivos de juego inventariados | 109 | 109 |
| Entradas de juego | 14.539 | 14.539 |
| Entradas totales con `plugin.txt` | 14.543 | 14.543 |
| `draft` | 8.866 | 8.552 |
| `reviewed` | 2.621 | 2.954 |
| `technical edit` | 373 | 354 |
| `retained` | 2.659 | 2.659 |
| `native display alias` | 21 | 21 |
| `empty` | 3 | 3 |

Las 1.865 ocurrencias del informe histórico se reproducen al sumar su tabla de cobertura y corresponden a la revisión anterior. La coincidencia de 14.539 entradas se limita a `data/`. Las cuatro entradas adicionales de la revisión actual son los metadatos. El lote convirtió 314 `draft` y 19 `technical edit` a `reviewed`, y corrigió 36 entradas ya revisadas. Entre las entradas retenidas figuran nombres de NPC e identificadores ingleses que el jugador debe poder reconocer. La etiqueta histórica se preservó para entradas ajenas al lote. [Informe anterior](EDITORIAL_REVIEW_2026-12-11.md) · [Cobertura anterior](EDITORIAL_COVERAGE_2026-12-11.csv)

## Validación ejecutada

### Automatización

| Comando desde el repositorio inglés | Salida | Resultado |
| --- | --- | --- |
| `python3 -B docs/localization/localize.py verify --source ../spanish-pinned --repo . --base a8e6fcde2c4ec2c169f17d3503897162fc813437` | 0 antes y después | Proyección desde la referencia, inventario y protección de recursos verificados. |
| `python3 -B docs/localization/test_localize.py -v` | 0 antes y después | 5 pruebas pasaron en cada ejecución. |
| `python3 -B docs/campaign_evolution/auditar.py --repo . --vanilla ../squashfs-root --out ../campaign-before --strict` y la misma orden con `../campaign-after` | 0 antes y después | 1.077 misiones, 2.656 dependencias y 0 errores. Los CSV de dependencias y hallazgos son idénticos. Se conservaron los 38 hallazgos previos, con 4 licencias sin origen, 22 patrones repetidos y 12 recompensas atípicas. |
| `python3 -B docs/campaign_evolution/verificar.py --base ../campaign-historical --repo .` | 0 antes y después | Regresiones acumulativas verificadas desde la referencia histórica `86a45ab1634f7ad80a9fe175be69287be6573bda`. |
| `python3 -B docs/localization/verify_editorial_audit_2026_12_13.py --before ../english-before --source ../spanish-pinned --repo .` | 0 | Las 369 correcciones del CSV coinciden con los tokens editados y se regenera la misma cobertura. |
| `python3 -B docs/localization/localize.py apply --source ../spanish-pinned --repo ../replay` y comparaciones con `diff -qr` y `cmp` | 0 | Repetición en una copia aparte con datos, metadatos e inventario idénticos byte a byte. |
| `git diff --check` y `git diff --cached --check` | 0 | Sin errores de espacio en el diff. |

### Motor Endless Sky 0.11.4.0 en Linux

| Comando | Salida | Resultado |
| --- | --- | --- |
| `AppRun --resources RECURSOS --config PERFIL --parse-assets` | 0 en los tres perfiles | Español fijado, inglés inicial e inglés corregido cargados. El motor informó `Parse completed with no error(s).` y los registros no contenían avisos ni errores. |
| `AppRun --resources RECURSOS --config PERFIL --ships --loaded --variants` y `--outfits --all` | 0 en los tres perfiles | 1.139 filas de naves y 1.174 de equipamiento idénticas byte a byte. |
| `AppRun --resources RECURSOS --config PERFIL --sales --ships --variants` y `--sales --outfits` | 0 en los tres perfiles | 98 astilleros con 549 referencias y 120 equipadores con 1.591 referencias. Coinciden todos los artículos por tienda, contando duplicados e independientemente del orden de exportación. |
| `bash docs/campaign_evolution/probar_motor.sh ../squashfs-root/AppRun ../squashfs-root` | 0 antes y después | `CYRANNUS_START_OK_colonial` y `CYRANNUS_START_OK_cylon`. Los dos inicios compraron una nave y aceptaron la incorporación prevista. |

Se utilizó el AppImage oficial extraído localmente y perfiles aislados. El comparador exploratorio inicial de catálogos terminó con código 1 al encontrar un astillero vacío emitido sin coma. El comparador corregido incluyó la tienda vacía y dio código 0. [Endless Sky 0.11.4](https://github.com/endless-sky/endless-sky/releases/tag/v0.11.4)

## Pendientes y casos ambiguos

- Las comprobaciones dirigidas en partidas siguen pendientes. Incluyen la bodega de Sable's Cartular sin abordaje, ambas rutas de Meridian 06, las dos alternativas y un transporte perdido en Changing Front 2, el archivo visual de Wayfarer y Lantern con fecha y nombre sustituidos, y las pérdidas, el retorno y las excepciones de Némesis y escuadrones. Los inicios automatizados únicamente cubren la incorporación de ambas facciones.
- Quedan pendientes los guardados históricos y Android. El lote conservó claves de registro y nombres de NPC para limitar el riesgo con partidas previas. Las partidas existentes pueden almacenar copias de textos anteriores.
- El `Cylon Phobos` conserva una descripción de 120 torpedos. El bloque del casco enumera 32 municiones hull y 32 shield, además de los dos tipos de escáner. La correspondencia entre la cifra narrativa y las variantes sigue pendiente de comprobación.
- El próximo lote queda delimitado por el inventario regenerado. Conviene trabajar por familia empezando por negaciones, objetivos y cuantías de misiones, incluidas entradas previamente revisadas. Las revisiones en español posteriores al commit fijado quedan como una sincronización independiente.

## Reproducir desde la rama

Los ejemplos suponen que los repositorios inglés y español son hermanos en el espacio de trabajo. Para ejecutar los comandos nativos, `../squashfs-root` es el directorio extraído del AppImage oficial. Las instantáneas de Git se generan en directorios nuevos.

```sh
mkdir -p ../english-before ../spanish-pinned ../campaign-historical
git archive 1918da89e736c760a02b35e155c2dfdd049245a9 | tar -x -C ../english-before
git -C ../spanish archive a8e6fcde2c4ec2c169f17d3503897162fc813437 | tar -x -C ../spanish-pinned
git archive 86a45ab1634f7ad80a9fe175be69287be6573bda data plugin.txt | tar -x -C ../campaign-historical
python3 -B docs/localization/localize.py verify --source ../spanish-pinned --repo . --base a8e6fcde2c4ec2c169f17d3503897162fc813437
python3 -B docs/localization/verify_editorial_audit_2026_12_13.py --before ../english-before --source ../spanish-pinned --repo .
python3 -B docs/localization/test_localize.py -v
python3 -B docs/campaign_evolution/auditar.py --repo ../english-before --vanilla ../squashfs-root --out ../campaign-before --strict
python3 -B docs/campaign_evolution/auditar.py --repo . --vanilla ../squashfs-root --out ../campaign-after --strict
python3 -B docs/campaign_evolution/verificar.py --base ../campaign-historical --repo .
bash docs/campaign_evolution/probar_motor.sh ../squashfs-root/AppRun ../squashfs-root
```

Para regenerar la cobertura, se ejecuta el verificador editorial con `--write-coverage`. Para repetir la proyección, se copia la documentación de localización a un destino nuevo con el mismo directorio de datos y se usa `localize.py apply` con `--repo` apuntando a ese destino. Los comandos nativos de exportación se ejecutan con una única edición del complemento por perfil. En los catálogos se compara por nombre de tienda con los artículos entre comillas como valores completos.
