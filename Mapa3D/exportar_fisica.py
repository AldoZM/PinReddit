# Exports the physics of the Gemini table to JSON, from the same generator that builds the 3D model.
# It builds no geometry: it runs the build_* functions of generar_mapa_pinball.py with the primitives
# (add_box, add_wall_segment, ...) swapped for ones that only record their name and size. So the physics
# and the drawing come from the same source: if the generator changes, export again.
#
# Coordinates: px of the 400 x 760 prototype (x to the right, y toward the player, z up).
#
# Usage (Blender 4.5 or 5.x, no window, opens or saves no .blend):
#   blender (Windows: the Steam one, C:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe) --background --factory-startup --python exportar_fisica.py -- OUTPUT.json

import collections
import inspect
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
salida = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.join(AQUI, "mesa_fisica.json")

gen = {"__name__": "generador", "__file__": os.path.join(AQUI, "generar_mapa_pinball.py")}
with open(gen["__file__"], encoding="utf-8") as f:
    exec(compile(f.read(), gen["__file__"], "exec"), gen)

piezas = []
curvas = {}


def r(v, n=2):
    return round(float(v), n)


def pts2(pts):
    return [[r(p[0]), r(p[1])] for p in pts]


def pts3(pts):
    return [[r(p[0]), r(p[1]), r(p[2])] for p in pts]


def anota(tipo, nombre, **datos):
    piezas.append({"tipo": tipo, "nombre": nombre, **datos})


def add_box(name, x0, x1, y0, y1, z0, z1, mat, col, bevel=0.0):
    anota("caja", name, x0=r(x0), x1=r(x1), y0=r(y0), y1=r(y1), z0=r(z0), z1=r(z1))


def add_cylinder(name, cx, cy, z0, z1, radius, mat, col, segments=24, smooth=True):
    anota("cilindro", name, x=r(cx), y=r(cy), z0=r(z0), z1=r(z1), r=r(radius))


def add_cone_frustum(name, cx, cy, z0, z1, r0, r1, mat, col, segments=28, smooth=True):
    anota("cono", name, x=r(cx), y=r(cy), z0=r(z0), z1=r(z1), r0=r(r0), r1=r(r1))


def add_sphere(name, cx, cy, cz, radius, mat, col, segments=32, rings=16):
    anota("esfera", name, x=r(cx), y=r(cy), z=r(cz), r=r(radius))


def add_wall_segment(name, x1, y1, x2, y2, z0, z1, thickness, mat, col, cap_posts=False, cap_mat=None):
    anota("muro", name, a=[r(x1), r(y1)], b=[r(x2), r(y2)], z0=r(z0), z1=r(z1), grosor=r(thickness))
    if cap_posts:
        add_cylinder(f"{name}_PostA", x1, y1, z0, z1 + 1.4, thickness * 0.65, cap_mat or mat, col)
        add_cylinder(f"{name}_PostB", x2, y2, z0, z1 + 1.4, thickness * 0.65, cap_mat or mat, col)


def add_polyline_wall(name, pts_2d, z0, z1, thickness, mat, col):
    anota("polilinea", name, puntos=pts2(pts_2d), z0=r(z0), z1=r(z1), grosor=r(thickness))


def add_extruded_polygon(name, pts_2d, z0, z1, mat, col, bevel=0.0):
    anota("poligono", name, puntos=pts2(pts_2d), z0=r(z0), z1=r(z1))


def add_tube_along_points(name, pts_3d, radius, mat, col, sides=10):
    anota("tubo", name, puntos=pts3(pts_3d), r=r(radius))


def add_ribbon_track(name, pts_3d, half_width, thickness, mat, col):
    anota("cinta", name, puntos=pts3(pts_3d), medio_ancho=r(half_width), grosor=r(thickness))


catmull_original = gen["catmull_rom_3d"]


def catmull_rom_3d(pts, samples_per_seg=10):
    # records the control points of each curve with the name of the variable that holds them in the generator
    # (ramp1_ctrl, crypt_ramp_ctrl...) or, inside a wire rail, with the rail's name
    quien = inspect.currentframe().f_back
    nombre = None
    if quien.f_code.co_name == "build_wireform_habitrail":
        nombre = quien.f_locals["name"]
    else:
        for k, v in quien.f_locals.items():
            if v is pts:
                nombre = k
        if nombre is None:
            nombre = f"curva_{len(curvas) + 1}"
            if quien.f_code.co_name == "build_multi_level_and_rails" and "express" not in curvas:
                nombre = "express_pts"
    curvas[nombre] = pts3(pts)
    return catmull_original(pts, samples_per_seg)


for k, v in list(globals().items()):
    if k.startswith("add_") or k == "catmull_rom_3d":
        gen[k] = v
# decorative pieces the generator builds straight with bmesh (slabs, cabinet buttons...): not physics
gen["create_mesh_obj"] = lambda name, bm, *a, **kw: bm.free()
gen["add_arrow_insert"] = lambda *a, **kw: None
gen["add_torch_brazier"] = lambda *a, **kw: None
gen["add_mechanical_spinner"] = lambda name, cx, cy, z_axle, width, angle_2d, mats, col: anota(
    "spinner", name, x=r(cx), y=r(cy), z=r(z_axle), ancho=r(width), angulo=r(angle_2d, 4)
)

# materials do not matter for physics (and build_materials depends on the Blender version)
mats = collections.defaultdict(lambda: None)
gen["build_cabinet_and_architecture"](mats, None)
gen["build_walls_and_lanes"](mats, None)
gen["build_bumpers_and_targets"](mats, None)
gen["build_multi_level_and_rails"](mats, None, None)
gen["build_flippers_and_balls"](mats, None)

datos = {
    "fuente": "Mapa3D/generar_mapa_pinball.py (exported by Mapa3D/exportar_fisica.py)",
    "mesa": {"ancho": 400, "alto": 760},
    "niveles": {"balcon": gen["Z_BALC"], "cripta": gen["Z_CRYPT"]},
    "curvas": curvas,
    "piezas": piezas,
}
with open(salida, "w", encoding="utf-8", newline="\n") as f:
    json.dump(datos, f, ensure_ascii=False, indent=1)
print(f"FISICA: {len(piezas)} piezas, {len(curvas)} curves -> {salida}")
