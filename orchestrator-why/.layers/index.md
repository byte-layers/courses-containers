---
title: "Des conteneurs à l'orchestrateur"
description: "Compose fait tourner une application sur une machine. Que se passe-t-il avec plusieurs copies, puis plusieurs machines ? À partir de quand Compose ne suffit plus, et ce qu'un orchestrateur comme Docker Swarm ou Kubernetes prend en charge."
tags:
  - bit
  - docker
  - containers
difficulty: beginner
duration: 10
requires: "0.8.0"
contract:
  goal: "Expliquer à partir de quand Compose ne suffit plus, et ce qu'un orchestrateur prend en charge à sa place."
  level: beginner
  profile: [learner, professional]
  knows: ["image et conteneur", "lancer une application avec Compose"]
  subject: ["orchestrateur", "cluster", "copie d'un service", "état voulu"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-19
---

Compose lance une application en conteneurs sur **une machine**. Pour beaucoup de projets, cela suffit. Vous verrez à partir de quand cela ne suffit plus, et ce que fait alors un **orchestrateur de conteneurs** : un logiciel qui fait tourner des conteneurs sur plusieurs machines. Il n'y a rien à installer ni à lancer.

**Prérequis** : savoir ce que sont une image et un conteneur, et avoir déjà lancé une application avec Compose ([Décrire une application avec Compose](https://byte-layers.com/fr/skills/docker-compose)).

# Des conteneurs à l'orchestrateur

## Une application en plusieurs conteneurs

Voici une application classique : **deux services**, un **worker**, un **Redis** et une **base de données**. Chacun tourne dans son conteneur.

```scene
lesson: assets/orchestrateur.scene.json
step: application
```

`service-1` reçoit les demandes et les dépose dans `redis`. Le `worker`, un programme qui travaille en arrière-plan, les traite une par une et enregistre le résultat dans `db`. `service-2` affiche les résultats. `service-1` et `service-2` sont des noms neutres exprès : mettez à la place les services de votre application. La question est toujours la même : **où et comment faire tourner ces cinq conteneurs ?**

## Compose : tout sur une machine

Sur une machine, un fichier Compose décrit toute l'application, et une commande la lance.

```scene
lesson: assets/orchestrateur.scene.json
step: compose
```

`compose.yaml` décrit les cinq conteneurs, et `docker compose up -d` les lance. Compose les met aussi sur un **réseau commun**, où chacun appelle les autres par leur nom : pour appeler Redis, `service-1` utilise simplement le nom `redis`. Pour développer, ou pour une application qui tient sur un serveur, Compose est simple et efficace.

## Plusieurs copies, toujours une machine

Quand les demandes augmentent, on peut lancer **plusieurs copies** d'un service. Compose sait le faire, mais toutes les copies restent sur la même machine.

```scene
lesson: assets/orchestrateur.scene.json
step: copies
```

Une **copie** est un conteneur de plus, lancé à partir de la même image. Les copies ne peuvent pas toutes utiliser le même port de la machine : un **proxy**, un programme placé devant elles, reçoit les demandes et les répartit. Si une copie s'arrête, les autres répondent, et Docker peut la relancer grâce à l'option `restart`. Mais si la **machine** tombe, toutes les copies tombent avec elle.

## Deux machines, deux fichiers Compose

Pour ne plus dépendre d'une seule machine, on en ajoute une deuxième. Compose, lui, ne s'occupe que d'**une machine** : il faut donc deux fichiers Compose, relier les réseaux des deux machines, et choisir soi-même ce qui tourne où.

```scene
lesson: assets/orchestrateur.scene.json
step: deux-machines
```

Une application répartie ainsi peut marcher, mais **c'est vous qui tenez tout à jour** : les deux fichiers, les adresses, les ports ouverts entre les machines. Et quand une machine tombe, rien ne repart sur l'autre sans votre intervention. À deux machines, c'est pénible. À dix, ce n'est plus tenable à la main.

## L'orchestrateur : un état voulu

Avec un **orchestrateur**, on dit ce qu'on veut, par exemple trois copies de `service-1`. Il choisit sur quelles machines les lancer, et il relance ailleurs ce qui tombe.

```scene
lesson: assets/orchestrateur.scene.json
step: orchestrateur
```

Les machines qu'il pilote forment un **cluster**. La description qu'on lui donne est l'**état voulu**. Il le compare sans arrêt à ce qui tourne : s'il manque une copie, il en lance une. Il met aussi les conteneurs de toutes les machines sur un réseau commun. Et pour installer une nouvelle version, il peut remplacer les copies **une par une**, sans tout arrêter.

> ⚠️ **Par défaut, les données ne changent pas de machine avec le conteneur.** Si la machine de `db` tombe, l'orchestrateur peut relancer le conteneur ailleurs, mais les données restent sur le disque de la machine en panne. Il faut donc les protéger à part, par exemple avec un stockage réseau, une base copiée en continu sur une autre machine, ou une base hébergée hors du cluster.

## Swarm, Kubernetes, ou rester sur Compose

Deux orchestrateurs reviennent souvent : **Docker Swarm**, déjà dans Docker, et **Kubernetes**, le plus répandu. Et pour un seul serveur, Compose suffit souvent.

| | Compose | Docker Swarm | Kubernetes |
|---|---|---|---|
| **Machines** | une | une ou plusieurs | une ou plusieurs |
| **Installation** | avec Docker | déjà dans Docker, à activer | à installer, ou à louer chez un cloud |
| **Description** | le fichier Compose | un fichier au format Compose, à adapter | ses propres fichiers, plus nombreux |
| **Convient à** | un serveur, une courte coupure acceptable | une petite équipe, quelques machines | une plateforme, plusieurs équipes |

Un orchestrateur a un **coût** : plusieurs machines à entretenir, et de nouvelles notions à apprendre. On le choisit quand une panne de machine ou la charge le justifie.

```quiz
title: "Compose ou orchestrateur ?"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Un outil interne tourne sur un serveur. S'il s'arrête dix minutes, personne n'est bloqué."
    answers:
      - "Docker Swarm, sur trois machines"
      - "Compose, sur ce serveur"
      - "Kubernetes, loué chez un cloud"
    correct: 2
    explanation: "Une seule machine et une coupure acceptable : un orchestrateur ajouterait du travail sans répondre à un besoin."
  - prompt: "Une petite équipe connaît bien Compose. Sa boutique en ligne doit continuer de répondre quand un de ses trois serveurs tombe."
    answers:
      - "Docker Swarm, avec un fichier au format Compose"
      - "Compose, avec l'option restart"
      - "Compose, avec trois copies sur un serveur"
    correct: 1
    explanation: "Il faut relancer les conteneurs sur une autre machine, ce que Compose ne fait pas. Swarm le fait, et l'équipe garde un format qu'elle connaît."
```

> 📖 [Docker Compose](https://docs.docker.com/compose/) · [Les notions de Swarm](https://docs.docker.com/engine/swarm/key-concepts/) · [Kubernetes : vue d'ensemble](https://kubernetes.io/fr/docs/concepts/overview/)

## Qui relance quoi, et où ?

Trois questions pour vérifier ce que vous avez retenu.

```quiz
title: "Des conteneurs à l'orchestrateur"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Avec Compose, un service a trois copies sur un serveur. Le serveur tombe. Que reste-t-il ?"
    answers:
      - "Deux copies sur trois"
      - "Rien : les trois copies étaient sur la même machine"
      - "Les trois copies, relancées par l'option restart"
    correct: 2
    explanation: "Plusieurs copies protègent de l'arrêt d'une copie, pas de la panne de la machine qui les porte toutes."
  - prompt: "Un cluster doit garder trois copies d'un service. La machine qui en porte une tombe. Que se passe-t-il ?"
    answers:
      - "L'orchestrateur en relance une sur une autre machine"
      - "L'orchestrateur attend que la machine redémarre"
      - "Il faut modifier la description pour indiquer une autre machine"
    correct: 1
    explanation: "Trois copies voulues, deux en marche : il corrige l'écart, s'il reste une machine avec assez de place."
  - prompt: "Que contient l'état voulu ?"
    answers:
      - "La liste des commandes à lancer sur chaque machine"
      - "Les journaux des conteneurs arrêtés"
      - "Les services, leurs images et le nombre de copies"
    correct: 3
    explanation: "On décrit le résultat. Le choix des machines et les commandes sont le travail de l'orchestrateur."
```

## Récap

- **Compose** lance toute une application sur **une machine**. Plusieurs copies y sont possibles, mais elles tombent ensemble si la machine tombe.
- Avec **deux machines**, les fichiers, le réseau et la répartition des conteneurs se gèrent à la main.
- Un **orchestrateur** reçoit un **état voulu**. Il place les conteneurs sur les machines du **cluster**, et il corrige l'écart quand l'un d'eux manque.
- Les **données** demandent leur propre solution : par défaut, elles ne suivent pas un conteneur relancé ailleurs.
- Pour un seul serveur, **Compose suffit souvent**.

Pour pratiquer : [Déployer sur un cluster Swarm](https://byte-layers.com/fr/skills/docker-swarm). Pour comparer les orchestrateurs : [Pourquoi Kubernetes : face à Swarm, Mesos et Nomad](https://byte-layers.com/fr/bits/why-kubernetes).

```ack
J'ai compris
```
