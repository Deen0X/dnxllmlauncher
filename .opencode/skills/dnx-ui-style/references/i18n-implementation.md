# Implementación de referencia de `t()`

Copiar como base en cada aplicación. **No reimplementar la lógica en cada pantalla**: un solo módulo y todas las vistas llaman a `t()`.

## Contrato (idéntico en todas las plataformas)

1. Fichero `locales/strings.tsv`, separador **tabulador**, UTF-8 con BOM, todas las celdas entre comillas.
2. Cabecera: `en|English`, `es|Español`, ... El código antes de `|` identifica el idioma; el resto es solo para el combo.
3. Primera columna = clave = frase inglesa con `%VARIABLE%`.
4. `t(key, valores)`:
   - busca en el idioma activo → si falta, en `en` → si falta, la propia clave;
   - si la traducción está vacía, devuelve el inglés **enseguida** y lanza la traducción automática en segundo plano;
   - antes de traducir, sustituye `%VAR%` por marcadores inertes; después los restaura;
   - valida que la traducción conserva exactamente los mismos marcadores;
   - guarda el resultado si el fichero es escribible (escritura atómica); si no, lo deja en memoria;
   - anota la clave como `auto` en `locales/auto.txt` para revisión posterior.
5. `languages()` devuelve las columnas para el combo dinámico.
6. Si no hay proveedor de traducción configurado, solo hay fallback al inglés. Sin errores visibles.

## Python (base canónica)

```python
# i18n.py
import csv, os, re, threading
from pathlib import Path

PLACEHOLDER = re.compile(r"%([A-Za-z_][A-Za-z0-9_]*)%")
DELIM = "\t"

class I18n:
    def __init__(self, path="locales/strings.tsv", locale="en", translator=None, writable=True):
        self.path = Path(path)
        self.locale = locale
        self.translator = translator      # fn(texto, codigo) -> str | None
        self.writable = writable
        self.columns = []                 # [(codigo, nombre), ...]
        self.rows = {}                    # clave -> {codigo: texto}
        self.load()

    def load(self):
        if not self.path.exists():
            return
        with self.path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f, delimiter=DELIM)
            header = next(reader, [])
            self.columns = [tuple(c.split("|", 1)) for c in header]
            for row in reader:
                if not row:
                    continue
                self.rows[row[0]] = {
                    code: row[i] if i < len(row) else ""
                    for i, (code, _) in enumerate(self.columns[1:], start=1)
                }

    def languages(self):
        return list(self.columns)

    def t(self, key, **values):
        missing = not self.rows.get(key, {}).get(self.locale)
        template = self.rows.get(key, {}).get(self.locale) \
            or self.rows.get(key, {}).get("en") \
            or key
        if key not in self.rows:
            self.rows[key] = {}
        if missing and self.locale != "en" and self.translator:
            threading.Thread(target=self._translate, args=(key,), daemon=True).start()
        return PLACEHOLDER.sub(
            lambda m: str(values.get(m.group(1), m.group(0))), template
        )

    def _shield(self, text):
        found = []
        def repl(m):
            found.append(m.group(0))
            return f"__I18N{len(found) - 1}__"
        return PLACEHOLDER.sub(repl, text), found

    def _unshield(self, text, found):
        for i, token in enumerate(found):
            text = text.replace(f"__I18N{i}__", token)
        return text

    def _translate(self, key):
        shielded, tokens = self._shield(key)
        try:
            translated = self.translator(shielded, self.locale)
        except Exception:
            return
        if not translated:
            return
        translated = self._unshield(translated, tokens)
        if PLACEHOLDER.findall(translated) != tokens:
            return                      # el proveedor cambió las variables: descartar
        self.rows.setdefault(key, {})[self.locale] = translated
        self._mark_auto(key)
        self._save()

    def _mark_auto(self, key):
        p = self.path.parent / "auto.txt"
        with p.open("a", encoding="utf-8") as f:
            f.write(key + "\n")

    def _save(self):
        if not self.writable:
            return
        tmp = self.path.with_suffix(".tsv.tmp")
        with tmp.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter=DELIM, quoting=csv.QUOTE_ALL, lineterminator="\n")
            w.writerow([f"{c}|{n}" for c, n in self.columns])
            for key, vals in self.rows.items():
                w.writerow([key] + [vals.get(c, "") for c, _ in self.columns[1:]])
        os.replace(tmp, self.path)
```

Uso:

```python
i18n = I18n(locale="es", translator=mi_proveedor)
print(i18n.t("Hello my friend %USUARIO%!", USUARIO="Juan"))
```

## Web (TypeScript) — mismo contrato, núcleo

```ts
const placeholders = /%([A-Za-z_][A-Za-z0-9_]*)%/g;

export function t(key: string, values: Record<string, string | number> = {}): string {
  const template = dictionaries[current]?.[key] ?? dictionaries.en[key] ?? key;
  if (!dictionaries[current]?.[key] && current !== 'en') void translateInBackground(key);
  return template.replace(placeholders, (_, name: string) =>
    name in values ? String(values[name]) : `%${name}%`
  );
}
```

`translateInBackground` aplica el mismo escudo `__I18N0__`, valida los marcadores y guarda con `fetch` al endpoint local que escriba el TSV de forma atómica.

## WinUI / WPF (C#) — mismo contrato, núcleo

```csharp
public static string Translate(string key, params (string Name, object Value)[] values)
{
    var template = Current.TryGetValue(key, out var es) ? es : English.TryGetValue(key, out var en) ? en : key;
    if (!Current.ContainsKey(key)) _ = TranslateInBackgroundAsync(key);
    foreach (var (name, value) in values)
        template = template.Replace($"%{name}%", value?.ToString() ?? $"%{name}%");
    return template;
}
```

## Notas

- El TSV se carga **una vez** al arrancar, nunca en cada `t()`.
- Escritura atómica: temporal + `os.replace`; si falla, se conserva en memoria y se vuelca en el checkpoint.
- `auto.txt` es solo para revisión; el combo de idiomas se construye con `languages()`, no con ese fichero.
