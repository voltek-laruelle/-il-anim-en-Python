#!/usr/bin/env python3
"""Œil animé dans le terminal. Lancer : python oeil.py   (Ctrl+C pour quitter)"""
import math
import os
import random
import shutil
import sys
import time

LETTRES = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789"
FPS = 30


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def doux(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def bruit(x, y):
    """Valeur pseudo-aléatoire stable pour une case donnée."""
    return (math.sin(x * 12.9898 + y * 78.233) * 43758.5453) % 1.0


def pixel(x, y, ouverture, rx, ry, pupille, t):
    """x, y : coordonnées normalisées (-1..1). Renvoie (caractère, couleur)."""
    if abs(x) >= 1.08:
        return " ", None
    arc = max(0.0, 1 - min(1.0, abs(x)) ** 2)
    haut_max = -0.92 * arc ** 0.85
    bas_max = 0.82 * arc ** 0.95
    ligne_fermee = 0.22 * arc
    haut = ligne_fermee + (haut_max - ligne_fermee) * ouverture
    bas = ligne_fermee + (bas_max - ligne_fermee) * ouverture

    grain = bruit(round(x * 97), round(y * 53))
    lettre = LETTRES[int(grain * 997 + t * 2 * (grain > 0.8)) % len(LETTRES)]
    ep = 1.6 / ry  # épaisseur d'environ une ligne

    # bord des paupières
    if abs(x) <= 1 and (abs(y - haut) < ep * 0.75 or abs(y - bas) < ep * 0.55):
        return "@" if y < ligne_fermee else "#", (235, 190, 170)

    # cils
    if haut - ep * 2.6 < y < haut and abs(x) < 0.9:
        pos = (x + (haut - y) * x * 0.55) * 11
        if abs(pos - round(pos)) < 0.17:
            c = "\\" if x < -0.2 else "/" if x > 0.2 else "|"
            return c, (170, 130, 125)

    # pli de la paupière
    if abs(y - (haut_max - ep * 4)) < ep * 0.5 and abs(x) < 0.78:
        return "~", (120, 75, 75)

    if abs(x) > 1 or y < haut or y > bas:
        # peau / contour, de plus en plus discret
        d = math.hypot(x * 0.85, y)
        if d < 1.15 and grain > 0.45 + d * 0.35:
            return "·" if grain < 0.8 else ":", mix((130, 75, 70), (35, 18, 20), d - 0.2)
        return " ", None

    # --- intérieur de l'œil ---
    ix, iy, rayon = pixel.regard_x, pixel.regard_y, 0.66
    dx = (x - ix) * rx / ry / rayon
    dy = (y - iy) / rayon
    r = math.hypot(dx, dy)
    ombre = doux((y - haut) / 0.35)  # ombre de la paupière supérieure

    # reflets
    if math.hypot(dx + 0.34, dy + 0.34) < 0.17:
        return "O", (255, 255, 255)
    if math.hypot(dx - 0.33, dy - 0.3) < 0.08:
        return "o", (255, 200, 200)

    if r < 1.0:
        angle = math.atan2(dy, dx)
        # pupille en fente, comme un reptile
        fente = math.hypot(dx / pupille, dy / 0.82)
        if fente < 1.0:
            couleur = mix((12, 0, 0), (60, 0, 0), fente ** 3)
            car = "M" if fente < 0.8 else "W"
        elif fente < 1.3:
            couleur = mix((255, 190, 40), (255, 50, 0), (fente - 1) / 0.3)
            car = lettre
        else:
            fibre = 0.5 + 0.5 * math.sin(angle * 23 + math.sin(r * 9 - t * 2) * 2)
            couleur = mix((110, 0, 0), (255, 35, 20), fibre * (1.15 - r * 0.5))
            car = lettre
        if r > 0.86:
            couleur = mix(couleur, (50, 0, 0), (r - 0.86) / 0.14)
            car = "B"
        return car, mix((20, 0, 0), couleur, 0.35 + 0.65 * ombre)

    # halo autour de l'iris
    if r < 1.12:
        return "=", mix((90, 20, 20), (200, 130, 125), (r - 1) / 0.12)

    # blanc de l'œil avec veines
    bord = abs(x) ** 2
    a = math.atan2(y, x)
    veine = abs(math.sin(a * 17 + math.sin(r * 6) * 1.8 + math.sin(r * 15) * 0.6))
    if veine < 0.11 and bord > 0.2 and grain > 0.25:
        return "~", mix((230, 90, 90), (140, 20, 20), bord)
    couleur = mix((240, 230, 225), (165, 105, 105), bord)
    couleur = mix((70, 35, 40), couleur, 0.25 + 0.75 * ombre)
    return lettre.lower() if grain > 0.5 else ".", couleur


def image(largeur, hauteur, ouverture, pupille, t):
    cols = max(20, min(largeur - 2, 120, int((hauteur - 2) * 3.4)))
    lignes = max(10, min(hauteur - 2, int(cols / 3.1)))
    rx, ry = cols / 2.2, lignes / 2.3
    marge_g = " " * max(0, (largeur - cols) // 2)
    sortie = ["\033[H"]
    sortie += ["\033[2K\n"] * max(0, (hauteur - lignes) // 2)
    for j in range(lignes):
        y = (j - lignes / 2) / ry
        morceaux, derniere = [marge_g], None
        for i in range(cols):
            x = (i - cols / 2) / rx
            car, c = pixel(x, y, ouverture, rx / 2, ry, pupille, t)
            if c and c != derniere:
                morceaux.append("\033[38;2;%d;%d;%dm" % c)
                derniere = c
            morceaux.append(car)
        sortie.append("\033[2K" + "".join(morceaux) + "\033[0m\n")
    sortie.append("\033[J")
    return "".join(sortie)


def main():
    os.system("")  # active les codes ANSI sous Windows
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write("\033[?1049h\033[?25l\033[2J")

    debut = time.time()
    prochain_clin, clin = 2.5, None
    prochain_regard = 1.5
    rx = ry = cible_x = cible_y = 0.0
    taille = None
    try:
        while True:
            t = time.time() - debut

            if t > prochain_regard:
                cible_x = random.uniform(-0.28, 0.28)
                cible_y = random.uniform(-0.12, 0.18)
                prochain_regard = t + random.uniform(0.8, 2.5)
            rx += (cible_x - rx) * 0.22
            ry += (cible_y - ry) * 0.22
            pixel.regard_x, pixel.regard_y = rx, ry

            # ouverture au démarrage puis clignements
            ouverture = doux((t - 0.4) / 1.2)
            if clin is None and t > prochain_clin:
                lent = random.random() < 0.25
                clin = (t, 1.4 if lent else 0.35)
            if clin:
                p = (t - clin[0]) / clin[1]
                if p >= 1:
                    clin, prochain_clin = None, t + random.uniform(2, 4.5)
                else:
                    ouverture *= 1 - doux(min(1.0, (1 - abs(2 * p - 1)) * 1.35))

            # la pupille se contracte et se dilate
            pupille = 0.2 + 0.09 * math.sin(t * 1.3) + 0.03 * math.sin(t * 4.1)

            actuelle = shutil.get_terminal_size((100, 34))
            if actuelle != taille:
                taille = actuelle
                sys.stdout.write("\033[2J")
            sys.stdout.write(image(taille.columns, taille.lines, ouverture, pupille, t))
            sys.stdout.flush()
            time.sleep(1 / FPS)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[0m\033[?25h\033[?1049l")


pixel.regard_x = pixel.regard_y = 0.0

if __name__ == "__main__":
    main()