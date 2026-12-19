"""Scènes 2D (kit plan) du bit « Des conteneurs à l'orchestrateur ».

Exemple propre au bit, volontairement abstrait : service-1 dépose des tâches dans redis, worker les traite et
écrit dans db, service-2 lit db. Les mêmes pièces d'une scène à l'autre ; seules les machines et les copies changent.

Dessin, une sorte = un dessin, une couleur = un sens (légende) :
- un conteneur de l'application (service, worker) = une boîte pervenche `v` ;
- un conteneur qui garde des données (redis, db) = un cylindre bleu `b` ;
- ce qui décrit ou pilote (fichier Compose, description, orchestrateur, agent) = jaune `y` ;
- le proxy = une boîte neutre `n` ;
- une machine = une zone verte `g` en pointillés (les liens restent visibles dedans), rose `r` quand elle est en panne.
Kit plan : x vers la droite, y vers le bas, unités de 28 px.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import L, scene, send, wait, write, hud


def ent(id, kind, at, size=None, tone=None, **kw):
    d = {"id": id, "kind": kind, "at": list(at)}
    if tone: d["tone"] = tone
    if size: d["size"] = list(size) if kind == "zone" else list(size) + [1]
    d.update({k: v for k, v in kw.items() if v is not None})
    return d


W, H = 6.4, 2.4


def app(id, name, at, **kw): return ent(id, "node", at, (W, H), "v", title=name, **kw)
def data(id, name, at, **kw): return ent(id, "store", at, (W, H + 0.4), "b", title=name, **kw)
def machine(id, at, size, label="une machine"): return ent(id, "zone", at, size, "g", label=label)
def drives(id, kind, name, at, size=(W, H), **kw): return ent(id, kind, at, size, "y", title=name, **kw)
def ids(ents): return [e["id"] for e in ents]


# ---------- 1. l'application
a = [
    ent("a-user", "actor", (0, -7.5), tone="n", label="utilisateur"),
    app("a-s1", "service-1", (-9, -2.5), detail="**service-1** reçoit les demandes et les dépose dans redis. Le nom est neutre exprès : mettez-y votre propre service."),
    app("a-s2", "service-2", (9, -2.5), detail="**service-2** lit la base et affiche les résultats."),
    data("a-redis", "redis", (-9, 4), detail="**redis** garde les tâches en attente."),
    app("a-w", "worker", (0, 4), detail="Le **worker** travaille en arrière-plan : il prend les tâches une par une et enregistre le résultat."),
    data("a-db", "db", (9, 4), detail="**db**, la base de données, garde les résultats."),
]
step_a = {
    "id": "application", "label": "L'application", "title": "Cinq pièces, cinq conteneurs",
    "body": ["Deux services, un worker, un Redis et une base : une application classique."],
    "show": ids(a),
    "links": [L("a-user", "a-s1"), L("a-user", "a-s2"), L("a-s1", "a-redis"), L("a-redis", "a-w"), L("a-w", "a-db"), L("a-db", "a-s2")],
    "script": [
        wait(900),
        send(["a-user", "a-s1", "a-redis"], label="demande",
             explain=["Une demande arrive sur **service-1**…", "…qui la dépose dans **redis**, sans attendre."]),
        send(["a-redis", "a-w", "a-db"], label="tâche",
             explain=["Le **worker** prend la tâche…", "…et enregistre le résultat dans **db**."]),
        send(["a-db", "a-s2", "a-user"], label="résultat",
             explain=["**service-2** lit le résultat dans la base…", "…et l'affiche."]),
        scene(say="Chaque pièce tourne dans **son conteneur** : il y en a cinq à lancer et à relier.",
              set=[{"id": i, "label": "conteneur"} for i in ("a-s1", "a-s2", "a-w")] + [{"id": i, "sub": "conteneur"} for i in ("a-redis", "a-db")],
              hud=[hud("conteneurs", 5)]),
        wait(2800),
    ],
}

# ---------- 2. Compose, une machine
b = [
    machine("b-m", (3, 0.5), (27, 15)),
    ent("b-user", "actor", (3, -10), tone="n", label="utilisateur"),
    drives("b-file", "file", "compose.yaml", (-16, 0.5), (6.6, 3.0), label="5 conteneurs",
           detail="Le fichier **compose.yaml** décrit les cinq conteneurs : leur image, leurs ports, leurs volumes."),
    app("b-s1", "service-1", (-5.5, -3)), app("b-s2", "service-2", (11.5, -3)),
    data("b-redis", "redis", (-5.5, 4)), app("b-w", "worker", (3, 4)), data("b-db", "db", (11.5, 4)),
]
B5 = ["b-s1", "b-s2", "b-redis", "b-w", "b-db"]
step_b = {
    "id": "compose", "label": "Compose", "title": "Un fichier, une commande, une machine",
    "body": ["Sur une machine, Compose lance toute l'application à partir d'un fichier."],
    "show": ["b-m", "b-user", "b-file"],
    "hud": [{"label": "machines", "value": 1}, {"label": "conteneurs", "value": 0}],
    "widgets": [{"kind": "terminal", "title": "terminal", "prompt": "vous@machine", "cwd": "~/app"}],
    "script": [
        wait(900),
        {"do": "type", "text": "docker compose up -d"},
        scene(say="Compose lit le fichier et lance les **cinq conteneurs**.", show=B5, hud=[hud("conteneurs", 5)], ms=900),
        wait(1000),
        scene(say="Il les met sur un même **réseau** : chacun appelle les autres par leur nom.",
              link=[L("b-s1", "b-redis"), L("b-redis", "b-w"), L("b-w", "b-db"), L("b-db", "b-s2")]),
        wait(1000),
        scene(say="L'application répond. Tout est sur **une seule machine**.", link=[L("b-user", "b-s1"), L("b-user", "b-s2")]),
        send(["b-user", "b-s1", "b-redis"], label="demande"),
        wait(2400),
    ],
}

# ---------- 3. plusieurs copies, toujours une machine
CX = [-9, -1.5, 6]
c = [
    machine("c-m", (2.2, 0.2), (31, 15.6)),
    ent("c-user", "actor", (-17.5, -5.2), tone="n", label="utilisateurs"),
    ent("c-px", "node", (-1.5, -5.2), (W, H), "n", title="proxy",
        detail="Un port de la machine n'a qu'un seul occupant : les trois copies ne peuvent pas toutes le prendre. Un **proxy** l'occupe et répartit les demandes entre elles."),
    app("c-s1b", "service-1", (CX[1], 0), detail="Une **copie** : un conteneur de plus, lancé à partir de la même image."),
    app("c-s1a", "service-1", (CX[0], 0)), app("c-s1c", "service-1", (CX[2], 0)),
    app("c-s2", "service-2", (13.5, 0)),
    data("c-redis", "redis", (-1.5, 5.3)), app("c-w", "worker", (6, 5.3)), data("c-db", "db", (13.5, 5.3)),
]
ALL_C = ["c-px", "c-s1a", "c-s1b", "c-s1c", "c-s2", "c-redis", "c-w", "c-db"]
step_c = {
    "id": "copies", "label": "Des copies", "title": "Trois copies, une seule machine",
    "body": ["Compose sait lancer plusieurs copies d'un service, sur la même machine."],
    "show": ["c-m", "c-user", "c-px", "c-s1b", "c-s2", "c-redis", "c-w", "c-db"],
    "links": [L("c-user", "c-px"), L("c-px", "c-s1b"), L("c-px", "c-s2"), L("c-s1b", "c-redis"), L("c-redis", "c-w"), L("c-w", "c-db"), L("c-db", "c-s2")],
    "flows": [{"path": ["c-user", "c-px"], "spread": True, "gap": 420, "fallback": "erreur"}],
    "hud": [{"label": "service-1", "value": "1 copie"}, {"label": "application", "value": "en service", "tone": "g"}],
    "script": [
        wait(1200),
        scene(say="Compose lance **deux copies** de plus de service-1. Un proxy répartit les demandes.",
              show=["c-s1a", "c-s1c"], link=[L("c-px", "c-s1a"), L("c-px", "c-s1c"), L("c-s1a", "c-redis"), L("c-s1c", "c-redis")],
              hud=[hud("service-1", "3 copies")], ms=900),
        wait(2400),
        scene(say="Une copie s'arrête ? Les deux autres continuent de répondre.",
              set=[{"id": "c-s1a", "dim": True, "label": "arrêtée"}], hud=[hud("service-1", "2 copies")]),
        wait(2200),
        scene(say="Docker peut la relancer sur place, avec l'option **restart**.",
              set=[{"id": "c-s1a", "dim": None, "label": None}], hud=[hud("service-1", "3 copies")]),
        wait(1800),
        scene(say="Mais si la **machine** tombe, les trois copies tombent avec elle, et toute l'application aussi.",
              set=[{"id": "c-m", "tone": "r", "label": "machine en panne"}] + [{"id": i, "dim": True} for i in ALL_C],
              hud=[hud("service-1", "0 copie", "r"), hud("application", "hors service", "r")], ms=900),
        wait(3200),
    ],
}

# ---------- 4. deux machines, deux Compose
d = [
    machine("d-m1", (-9.5, 2), (17, 18), "machine 1"), machine("d-m2", (9.5, 2), (17, 18), "machine 2"),
    drives("d-f1", "file", "compose.yaml", (-9.5, -3.6), (6.6, 2.6), label="machine 1",
           detail="Le fichier Compose de la machine 1 ne décrit que ses conteneurs. Celui de la machine 2 est un autre fichier."),
    drives("d-f2", "file", "compose.yaml", (9.5, -3.6), (6.6, 2.6), label="machine 2"),
    app("d-s1a", "service-1", (-13.5, 1.8)), app("d-s1b", "service-1", (-5.5, 1.8)), data("d-redis", "redis", (-5.5, 8)),
    app("d-w", "worker", (5.5, 8)), data("d-db", "db", (13.5, 8)), app("d-s2", "service-2", (13.5, 1.8)),
]
step_d = {
    "id": "deux-machines", "label": "Deux machines", "title": "Deux machines, deux fichiers Compose",
    "body": ["Compose ne s'occupe que d'une machine : avec deux, le reste se fait à la main."],
    "show": ["d-m1", "d-m2"],
    "hud": [{"label": "machines", "value": 2}, {"label": "fichiers Compose", "value": 0}],
    "script": [
        wait(900),
        scene(say="On décide soi-même ce qui tourne sur la machine 1, et on l'écrit dans **son** fichier.",
              show=["d-f1", "d-s1a", "d-s1b", "d-redis"], link=[L("d-s1a", "d-redis"), L("d-s1b", "d-redis")], hud=[hud("fichiers Compose", 1)], ms=900),
        wait(1200),
        scene(say="Le reste va sur la machine 2, dans un **deuxième fichier**.",
              show=["d-f2", "d-w", "d-db", "d-s2"], link=[L("d-w", "d-db"), L("d-db", "d-s2")], hud=[hud("fichiers Compose", 2)], ms=900),
        wait(1200),
        scene(say="Le réseau de Compose s'arrête à la machine : le worker **ne trouve plus redis**.",
              link=[L("d-redis", "d-w", dashed=True)], set=[{"id": "d-w", "tone": "r", "label": "redis introuvable"}]),
        wait(1600),
        scene(unlink=[L("d-redis", "d-w")], ms=300),
        scene(say="Il faut **relier les machines** à la main : ouvrir un port vers redis, donner son adresse au worker, protéger cet accès.",
              link=[L("d-redis", "d-w")], set=[{"id": "d-w", "tone": "v", "label": None}]),
        send(["d-redis", "d-w", "d-db"], label="tâche"),
        wait(1200),
        scene(say="Et si la machine 2 tombe, **personne** ne relance ses conteneurs sur la machine 1.",
              set=[{"id": "d-m2", "tone": "r", "label": "machine 2 en panne"}] + [{"id": i, "dim": True} for i in ("d-f2", "d-w", "d-db", "d-s2")],
              hud=[hud("machines", "1 sur 2", "r")], ms=900),
        wait(3200),
    ],
}

# ---------- 5. l'orchestrateur
MX = [-15.6, 0, 15.6]
def slot(m, col, row): return (MX[m] + (-3.3 if col == 0 else 3.3), [4.6, 8.0][row])
e = [
    ent("e-cl", "zone", (0, 1.3), (48.5, 20.4), "y", label="cluster"),
    machine("e-m1", (MX[0], 4.7), (14.2, 11.6), "machine 1"), machine("e-m2", (MX[1], 4.7), (14.2, 11.6), "machine 2"),
    machine("e-m3", (MX[2], 4.7), (14.2, 11.6), "machine 3"),
    drives("e-file", "file", "description", (-15.6, -5.4), (7.4, 2.8), label="service-1 : 3 copies",
           detail="L'**état voulu** : quels services, quelles images, combien de copies. Aucune machine n'y est nommée."),
    drives("e-orch", "node", "orchestrateur", (0, -5.4), (7.4, 2.8),
           detail="L'**orchestrateur** compare sans arrêt ce qui est voulu et ce qui tourne, et corrige l'écart. Il tourne lui-même sur une ou plusieurs machines du cluster."),
    drives("e-a1", "program", "agent", (MX[0], 1.2), (5.6, 1.9)),
    drives("e-a2", "program", "agent", (MX[1], 1.2), (5.6, 1.9),
           detail="Un **agent** par machine : il lance les conteneurs que l'orchestrateur lui confie, et lui dit ce qui tourne."),
    drives("e-a3", "program", "agent", (MX[2], 1.2), (5.6, 1.9)),
    app("e-s1a", "service-1", slot(0, 0, 0)), app("e-s2", "service-2", slot(0, 1, 0)), data("e-redis", "redis", slot(0, 0, 1)),
    app("e-s1b", "service-1", slot(1, 0, 0)), app("e-w", "worker", slot(1, 1, 0)),
    app("e-s1c", "service-1", slot(2, 0, 0)), data("e-db", "db", slot(2, 1, 0)),
    app("e-s1d", "service-1", slot(2, 0, 1), label="relancé"), app("e-w2", "worker", slot(0, 1, 1), label="relancé"),
]
step_e = {
    "id": "orchestrateur", "label": "L'orchestrateur", "title": "Décrire ce qu'on veut, pas où le lancer",
    "body": ["On décrit l'état voulu une fois ; l'orchestrateur le maintient sur plusieurs machines."],
    "show": ["e-cl", "e-m1", "e-m2", "e-m3", "e-orch", "e-a1", "e-a2", "e-a3"],
    "links": [L("e-orch", "e-a1"), L("e-orch", "e-a2"), L("e-orch", "e-a3")],
    "hud": [{"label": "copies voulues", "value": "—"}, {"label": "copies en marche", "value": 0}],
    "script": [
        wait(900),
        scene(say="On décrit toute l'application **une seule fois**, sans dire sur quelle machine.",
              show=["e-file"], link=[L("e-file", "e-orch")], hud=[hud("copies voulues", 3)]),
        wait(1400),
        scene(say="L'orchestrateur **choisit les machines**, y fait lancer les conteneurs et les relie par un réseau commun.",
              link=[L("e-s1b", "e-redis")],
              show=["e-s1a", "e-s1b", "e-s1c", "e-s2", "e-redis", "e-w", "e-db"], hud=[hud("copies en marche", 3)], ms=1000),
        wait(1800),
        scene(say="La machine 2 tombe. L'orchestrateur voit l'écart : **3 copies voulues, 2 en marche**.",
              set=[{"id": "e-m2", "tone": "r", "label": "machine 2 en panne"}] + [{"id": i, "dim": True} for i in ("e-a2", "e-s1b", "e-w")],
              unlink=[L("e-orch", "e-a2"), L("e-s1b", "e-redis")], hud=[hud("copies en marche", 2, "r")], ms=900),
        wait(2000),
        scene(say="Il relance **sur les autres machines** ce qui tournait sur la machine 2.",
              show=["e-s1d", "e-w2"], hud=[hud("copies en marche", 3, None)], ms=1000),
        wait(3200),
    ],
}

for x in e:
    if x["kind"] in ("node", "store") and x["id"] != "e-orch":
        x["size"][0] = 5.8

lesson = {
    "format": "bl-scenes/0.3", "id": "orchestrateur", "title": "Des conteneurs à l'orchestrateur", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "v", "label": "application"}, {"tone": "b", "label": "données"},
               {"tone": "y", "label": "décrit ou pilote"}, {"tone": "g", "label": "machine"}, {"tone": "r", "label": "en panne"}],
    "entities": a + b + c + d + e,
    "steps": [step_a, step_b, step_c, step_d, step_e],
}
write(lesson, *outputs(HERE, "orchestrateur.scene.json", "orchestrateur"))
