# 🔍 busq_lavadoras_7000

Buscador de **lavadoras** en tiendas, supermercados e hipermercados, con dos implementaciones equivalentes:

- **Python** (biblioteca estándar, sin dependencias) → [`python/buscar_lavadoras.py`](python/buscar_lavadoras.py)
- **.NET / C#** (net10.0, sin paquetes NuGet externos) → [`dotnet/`](dotnet/)

Ambas consultan páginas públicas, extraen resultados de `schema.org/JSON-LD` (con fallback de texto), deduplican, filtran y exportan a **JSON, CSV y HTML**. Incluyen modo `--demo` para funcionar sin red.

Repositorio: **GitHub** <https://github.com/BENDER35/busq_lavadoras_7000> · espejo en **GitLab** <https://gitlab.com/BENDER_5000/busq_lavadoras_7000>

> **Alcance realista:** "todas las tiendas" es un objetivo abierto. El catálogo incluye 16 cadenas de España (hipermercados, supermercados, grandes almacenes y tiendas online) y está diseñado para ampliarse en una línea. No se pueden garantizar webs que cambian de maquetación, exigen login o bloquean bots; esos casos se notifican como aviso y no detienen la búsqueda.

## 🚀 Inicio rápido

### Python

```bash
python3 python/buscar_lavadoras.py --demo --json --csv --salida ofertas
python3 python/buscar_lavadoras.py -q "lavadora 9 kg" --max-precio 500 --min-kg 9 --html
python3 python/buscar_lavadoras.py --listar-tiendas
python3 python/buscar_lavadoras.py --tiendas carrefour,lidl,amazon_es -q lavadora --csv
python3 -m unittest discover -s python -v
```

### .NET (Windows, Linux o macOS)

```powershell
dotnet build dotnet/BuscadorLavadoras.csproj -c Release
dotnet run --project dotnet/BuscadorLavadoras.csproj -c Release -- --demo --json --csv
dotnet run --project dotnet/BuscadorLavadoras.csproj -c Release -- -q "lavadora 9 kg" --max-precio 500 --html
dotnet run --project dotnet/BuscadorLavadoras.csproj -c Release -- --listar-tiendas
```

En Windows también puedes ejecutar el binario generado:

```powershell
.\dotnet\bin\Release\net10.0\buscar-lavadoras.exe --demo --json
```

Requiere [.NET 10 SDK](https://dotnet.microsoft.com/download). Si tienes otra versión, cambia `<TargetFramework>` en `dotnet/BuscadorLavadoras.csproj`.

## ⚙️ Opciones (iguales en Python y .NET)

| Opción | Descripción |
| --- | --- |
| `-q, --query TEXTO` | Texto a buscar (por defecto `lavadora`) |
| `--tiendas IDS` | Ids separados por comas; por defecto todas |
| `--listar-tiendas` | Muestra el catálogo y termina |
| `--max-precio N` | Precio máximo |
| `--min-kg N` | Capacidad mínima en kg |
| `--marca TEXTO` | Filtro por marca (subcadena, sin distinción de tildes) |
| `--limite N` | Máximo de resultados (`0` = sin límite) |
| `--demo` | Datos de ejemplo sin acceso a la red |
| `--json / --csv / --html` | Exportar archivos (se pueden combinar) |
| `--salida RUTA` | Prefijo de los archivos de salida |
| `--timeout N`, `--delay N` | Segundos por petición y entre tiendas |
| `--no-robots` | No consultar `robots.txt` (desaconsejado) |
| `--user-agent UA` | Identificador del cliente HTTP |
| `-v, --verbose` | Información adicional por tienda |

**Salida por defecto:** tabla ordenada por precio en la terminal; los archivos se escriben solo si se piden las opciones de exportación.

## 🧩 Catálogo de tiendas

`carrefour`, `hipercor`, `elcorteingles`, `alcampo`, `eroski`, `dia`, `lidl`, `aldi`, `mediamarkt`, `fnac`, `worten`, `pccomponentes`, `amazon_es`, `aliexpress`, `ebay_es`, `ikea_es`.

Para añadir otra tienda, agrega una entrada en `TIENDAS` (Python) y en `Catalogo` (C#) con la plantilla de URL que contenga `{q}`. Ejemplo:

```python
Tienda("mi_tienda", "Mi Tienda", "supermercado", "ES", "EUR",
       "https://www.mitienda.es/buscar?texto={q}")
```

Si la web publica `Product` de schema.org, la extracción funciona sola; si no, se usa el fallback de texto.

## 🛡️ Uso responsable

- Se consultan **páginas públicas** sin credenciales, sin eludir captchas ni bloqueos.
- Se respeta `robots.txt` por defecto y se aplica un retardo entre tiendas.
- Los precios son orientativos y pueden estar desactualizados: **verifícalos en la tienda antes de comprar**.
- No se almacenan datos personales ni se realizan compras.

## 🔁 Espejo bidireccional automático

| Dirección | Mecanismo | Configuración |
| --- | --- | --- |
| GitHub → GitLab | GitHub Actions | Secreto `GLAB_TOKEN` (token de GitLab con permiso `write_repository`) |
| GitLab → GitHub | GitLab CI | Variable enmascarada `GH_TOKEN` (token de GitHub con permiso `repo`) |

Cada lado clona `--mirror` y envía `refs/heads/*` y `refs/tags/*` al otro. Cuando los refs ya coinciden, `git push` no produce cambios y **no se genera un nuevo evento**, por lo que no hay bucle infinito. Si alguien modifica ambas copias, gana la última sincronización (*last-write-wins*): evita editar directamente en GitLab; usa GitHub como fuente principal.

Verificación local (necesita `gh` y `glab` autenticados):

```bash
python3 scripts/verificar_mirror.py                 # compara el SHA de main
python3 scripts/verificar_mirror.py --prueba        # crea un tag en cada lado y comprueba la réplica
```

Para rotar tokens: actualiza el secreto/variable y vuelve a ejecutar la verificación.

## 📦 Release

```bash
python3 scripts/empaquetar.py --version 1.0.0
gh release create v1.0.0 release/busq_lavadoras_7000_v1.0.0.zip \
  --title "v1.0.0" --generate-notes
```

El ZIP incluye código Python, proyecto .NET, documentación, CI y el script de verificación, SIN `bin/`, `obj/` ni `__pycache__`.

## 📚 Documentación didáctica

- Español → [`docs/GUIA_DIDACTICA_ES.md`](docs/GUIA_DIDACTICA_ES.md)
- English → [`docs/TUTORIAL_EN.md`](docs/TUTORIAL_EN.md)
- Bable/asturianu → [`docs/GUIA_DIDACTICA_AST.md`](docs/GUIA_DIDACTICA_AST.md)

## 🧪 Pruebas

```bash
python3 -m unittest discover -s python -v
dotnet build dotnet/BuscadorLavadoras.csproj -c Release
```

## 📄 Licencia

MIT — ver [`LICENSE`](LICENSE).
