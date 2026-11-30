# Guía didáctica: buscar lavadoras con Python y .NET

**Nivel:** iniciación · **Duración estimada:** 60-90 min · **Idioma:** español

## Objetivos de aprendizaje

Al terminar serás capaz de:

1. Entender cómo se obtiene información pública de varias tiendas de forma responsable.
2. Ejecutar el buscador en modo demo y contra la red.
3. Filtrar resultados por precio, capacidad y marca.
4. Exportar y leer JSON/CSV.
5. Añadir una tienda nueva al catálogo.
6. Compilar y usar la versión .NET en Windows.
7. Verificar el espejo GitHub ↔ GitLab y entender una release.

## Lección 1 · El problema

Cada tienda publica sus productos de una forma distinta. La mayoría incluye datos estructurados `schema.org` en un bloque:

```html
<script type="application/ld+json">
  {"@type":"Product","name":"Lavadora 9 kg","offers":{"price":"449,00","priceCurrency":"EUR"}}
</script>
```

El programa lee ese bloque primero. Si no existe, busca enlaces con la palabra "lavadora" y un precio cercano. Después **normaliza**:

| Dato | Entrada | Salida |
| --- | --- | --- |
| Precio | `1.299,00 €` | `1299.0` |
| Capacidad | `Lavadora 9 kg 1400 rpm` | `9.0` |
| Clase | `Clase A+++` | `A` |

> Actividad: abre una web de electrodomésticos, pulsa clic derecho → "Ver código fuente" y busca `application/ld+json`.

## Lección 2 · Primera ejecución (sin red)

El modo `--demo` usa 17 ejemplos incluidos. Es ideal para aprender sin depender de internet:

```bash
python3 python/buscar_lavadoras.py --demo
```

Observa la tabla: está ordenada de menor a mayor precio. Cuenta cuántas tiendas aparecen (16).

**Pregunta:** ¿por qué la primera fila es AliExpress? Respuesta: porque `159.00` es el precio más bajo.

## Lección 3 · Filtros

```bash
python3 python/buscar_lavadoras.py --demo --min-kg 9 --max-precio 500
python3 python/buscar_lavadoras.py --demo --marca samsung
python3 python/buscar_lavadoras.py --demo --tiendas carrefour,lidl,amazon_es
python3 python/buscar_lavadoras.py --demo --limite 3
```

El filtro de marca ignora tildes y mayúsculas: `samsung` encuentra `Samsung`.

**Ejercicio 1:** obtén las lavadoras de al menos 10 kg que cuesten menos de 450 €.
<details><summary>Solución</summary>

```bash
python3 python/buscar_lavadoras.py --demo --min-kg 10 --max-precio 450
```
</details>

## Lección 4 · Exportar resultados

```bash
python3 python/buscar_lavadoras.py --demo --json --csv --html --salida mis_ofertas
```

Se crean `mis_ofertas.json`, `mis_ofertas.csv` y `mis_ofertas.html`. Ábrelos con un editor de texto o una hoja de cálculo.

```bash
python3 -c "import json; d=json.load(open('mis_ofertas.json')); print(len(d), d[0]['titulo'])"
```

Cada registro contiene: `tienda_id`, `tienda`, `titulo`, `url`, `precio`, `moneda`, `kg`, `clase_energetica`, `marca`, `fuente`.

**Ejercicio 2:** calcula el precio medio de los resultados del demo.
<details><summary>Solución</summary>

```bash
python3 -c "import json; d=json.load(open('mis_ofertas.json')); print(sum(x['precio'] for x in d)/len(d))"
```
</details>

## Lección 5 · Búsqueda real y ampliación del catálogo

```bash
python3 python/buscar_lavadoras.py --listar-tiendas
python3 python/buscar_lavadoras.py -q "lavadora 9 kg" --tiendas carrefour,lidl --delay 2 --csv
```

Si una tienda devuelve `[aviso] ... 403`, significa que el sitio bloqueó la petición: no intentes saltarte esa protección; omítela o actualiza la URL.

Para añadir una tienda edita `python/buscar_lavadoras.py`:

```python
Tienda("mi_tienda", "Mi Tienda", "supermercado", "ES", "EUR",
       "https://www.mitienda.es/buscar?texto={q}")
```

y la entrada equivalente en `dotnet/Program.cs` (`new("mi_tienda", ...)`).

## Lección 6 · La versión .NET en Windows

1. Instala el [.NET 10 SDK](https://dotnet.microsoft.com/download).
2. Abre PowerShell en la carpeta del proyecto.
3. Compila y ejecuta:

```powershell
dotnet build dotnet/BuscadorLavadoras.csproj -c Release
dotnet run --project dotnet/BuscadorLavadoras.csproj -c Release -- --demo --json
```

El proyecto **no usa NuGet externo**: solo `System.Text.Json`, `HttpClient` y expresiones regulares del propio runtime. Por eso compila sin conexión.

**Ejercicio 3:** ejecuta la versión .NET con `--max-precio 300 --csv` y compara el número de resultados con Python. Deben coincidir.

## Lección 7 · Espejo y release

- GitHub → GitLab: GitHub Actions usa el secreto `GLAB_TOKEN`.
- GitLab → GitHub: GitLab CI usa la variable enmascarada `GH_TOKEN`.
- Los pushes con refs idénticos son *no-op*: el espejo no entra en bucle.
- Si las dos copias divergen, gana la última sincronización. Trabaja siempre en GitHub.

Comprueba el espejo:

```bash
python3 scripts/verificar_mirror.py --prueba
```

El script crea un tag `mirror-test-...` en GitHub, espera a que aparezca en GitLab, hace lo contrario y borra los tags de prueba. `main` no se toca.

Crea el ZIP de la release con `python3 scripts/empaquetar.py --version 1.0.0`.

## Glosario

| Término | Significado |
| --- | --- |
| HTML | Lenguaje para mostrar páginas web |
| JSON-LD | Datos estructurados incrustados en HTML |
| scraping | Lectura automatizada de páginas públicas |
| robots.txt | Archivo que indica qué puede leer un robot |
| deduplicación | Eliminar resultados repetidos |
| mirror / espejo | Copia automática de un repositorio en otra plataforma |
| release | Versión publicada con archivos descargables |

## Errores frecuentes

- **`python3: no encontrado`** → usa `python` en Windows.
- **`No module named ...`** → el script no importa módulos externos; comprueba la ruta.
- **`[aviso] 403/429`** → la tienda limita el acceso; aumenta `--delay` o excluye esa tienda.
- **`dotnet: no encontrado`** → instala el SDK correcto y reinicia la terminal.
- **El espejo no sincroniza** → revisa que los tokens tengan permisos de escritura y que las CI estén activas.

---

Siguiente lectura: [README](../README.md) · [English tutorial](TUTORIAL_EN.md) · [Guía n'asturianu](GUIA_DIDACTICA_AST.md)
