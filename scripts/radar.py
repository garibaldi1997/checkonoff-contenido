#!/usr/bin/env python3
"""Radar de reels del nicho (Business Discovery de Instagram).

Lee las cuentas públicas de radar/cuentas.txt (empresas y creadores de RRHH, nómina y negocio en México),
toma sus publicaciones recientes y marca las que rindieron muy por encima del promedio de su propia cuenta
(likes + 3 × comentarios). Guarda estado/radar.json y estado/radar.md para que el plan semanal adapte los formatos.
No vuelve a publicar contenido de otros: solo analiza qué funcionó. Las hojas de cuadros (radar_hojas/) nunca se suben
al repositorio: van como artefacto temporal de 1 día para que el explorador vea cómo está hecha cada pieza.
"""
import json, os, statistics, subprocess, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

R = Path(__file__).resolve().parents[1]
GRAPH = "https://graph.facebook.com/" + os.environ.get("GRAPH_VERSION", "v26.0")
TOKEN = os.environ.get("META_TOKEN_CHECKONOFF", "").strip()
IG = "17841415891192650"  # Instagram de CheckONOFF
CAMPOS = "username,name,followers_count,media_count,media.limit(30){id,media_type,media_product_type,caption,like_count,comments_count,timestamp,permalink,media_url}"


def consultar(usuario):
    q = urllib.parse.urlencode({"fields": f"business_discovery.username({usuario}){{{CAMPOS}}}", "access_token": TOKEN})
    try:
        with urllib.request.urlopen(f"{GRAPH}/{IG}?{q}", timeout=60) as r:
            return json.load(r)["business_discovery"]
    except urllib.error.HTTPError as e:
        return {"error": json.load(e).get("error", {}).get("message", str(e))[:160]}


def hojas(destacados, n=14):
    """Baja en temporal las n mejores y arma una hoja de cuadros (cada 2 s, más el segundo 0 y 1)."""
    sal = R / "radar_hojas"; sal.mkdir(exist_ok=True); tmp = sal / "tmp"
    for i, x in enumerate(destacados[:n]):
        url = x.pop("_url", None)
        if not url: continue
        try:
            urllib.request.urlretrieve(url, tmp)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-vf", "select='isnan(prev_selected_t)+lt(t\\,1.01)*gte(t-prev_selected_t\\,1)+gte(t-prev_selected_t\\,2)',scale=220:-2,tile=8x3",
                            "-frames:v", "1", "-fps_mode", "vfr", str(sal / f"{i:02d}_{x['cuenta']}_{x['fecha']}.jpg")], check=True, timeout=120)
        except Exception as e:
            print("sin hoja:", x["enlace"], repr(e)[:120])
    tmp.unlink(missing_ok=True)


def main():
    cuentas = [l.strip().lstrip("@") for l in (R / "radar/cuentas.txt").read_text().splitlines() if l.strip() and not l.startswith("#")]
    salida, destacados, fallas = {}, [], []
    for u in cuentas:
        d = consultar(u)
        if "error" in d:
            fallas.append(f"@{u}: {d['error']}"); continue
        posts = d.get("media", {}).get("data", [])
        score = lambda p: (p.get("like_count") or 0) + 3 * (p.get("comments_count") or 0)
        med = statistics.median([score(p) for p in posts]) if posts else 0
        dias = [(datetime.now(timezone.utc) - datetime.fromisoformat(p["timestamp"].replace("+0000", "+00:00"))).days for p in posts if p.get("timestamp")]
        salida[u] = {"dias_sin_publicar": min(dias, default=None), "seguidores": d.get("followers_count"), "publicaciones": d.get("media_count"), "mediana": med}
        for p in posts:
            s = score(p)
            if med and s >= 3 * med and s >= 30:
                destacados.append({"cuenta": u, "seguidores": d.get("followers_count"), "veces_promedio": round(s / med, 1),
                                   "tipo": p.get("media_product_type") or p.get("media_type"), "likes": p.get("like_count"),
                                   "comentarios": p.get("comments_count"), "fecha": p.get("timestamp", "")[:10],
                                   "enlace": p.get("permalink"), "texto": (p.get("caption") or "")[:300],
                                   "_url": p.get("media_url")})
    if not salida:
        raise SystemExit("Ninguna cuenta se pudo leer; no se toca el radar anterior. " + "; ".join(fallas))
    destacados.sort(key=lambda x: -x["veces_promedio"])
    recientes = [x for x in destacados if (datetime.now(timezone.utc).date() - datetime.fromisoformat(x["fecha"]).date()).days <= 90]
    hojas(recientes)
    for x in destacados: x.pop("_url", None)
    ahora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    (R / "estado/radar.json").write_text(json.dumps({"revisado": ahora, "cuentas": salida, "destacados": destacados, "fallas": fallas}, ensure_ascii=False, indent=1))
    md = [f"# Radar de reels del nicho\n_Revisado: {ahora}_\n", "## Lo que más funcionó (contra la mediana de su propia cuenta)\n"]
    for x in destacados[:25]:
        md.append(f"- **{x['veces_promedio']}×** · @{x['cuenta']} ({x['seguidores']} seg.) · {x['tipo']} · {x['likes']} likes, {x['comentarios']} coment. · {x['fecha']} · [ver]({x['enlace']})\n  > {x['texto'][:160].replace(chr(10), ' ')}")
    md.append("\n## Cuentas revisadas\n" + "\n".join(f"- @{u}: {v['seguidores']} seguidores, mediana {v['mediana']}" for u, v in salida.items()))
    if fallas:
        md.append("\n## No se pudieron leer\n" + "\n".join(f"- {f}" for f in fallas))
    (R / "estado/radar.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
