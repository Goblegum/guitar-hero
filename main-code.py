import pygame
import sqlite3
import time
import sys
#import RPI.GPIO as GPIO
#from grove.grove_button import GroveButton

# Initialisation de Pygame
pygame.init()
info = pygame.display.Info()

# Création de la fenêtre de jeu (largeur, hauteur)

screen_w = info.current_w
screen_h = info.current_h

screen = pygame.display.set_mode((screen_w, screen_h))
pygame.display.set_caption("Guitar Hero")

# Horloge pour contrôler les FPS (images par seconde)
clock = pygame.time.Clock()


#Classe pour les touches
class Touche:
    def __init__(self, etat, position,pin):
        self.etat = etat
        self.position = position
        self.rect = pygame.Rect(position[0], position[1], 80, 80)
        self.pin = pin

    def dessiner(self, surface):
        if self.etat == "repo":
            pygame.draw.rect(surface, "grey", self.rect)
        elif self.etat == "presque":
            pygame.draw.rect(surface, "yellow", self.rect)
        elif self.etat == "perfect":
            pygame.draw.rect(surface, "green", self.rect)

# Initialisation des variables
touches1=Touche("repo", (80, 110), 22)
touches2=Touche("repo", (260, 110), 23)
touches3=Touche("repo", (440, 110), 24)


# Global
play = True

# Formulaire
font = pygame.font.Font(None, 32)
champ_id_actif = False
champ_pw_actif = False
id_input = ""
pw_input = ""
form = False
guitar = False

# Menu
menu = True
largeur_bouton = 280
hauteur_bouton = 60
espacement = 16
y = 0

hauteur_menu = 3 * hauteur_bouton + 2 * espacement
x_menu = (screen_w - largeur_bouton) // 2
y_menu = (screen_h - hauteur_menu) // 2
y1 = y_menu + 0 * (hauteur_bouton + espacement)
y2 = y_menu + 1 * (hauteur_bouton + espacement)
y3 = y_menu + 2 * (hauteur_bouton + espacement)

# Boucle principale du jeu
while play:
    # Variables
    position_souris = pygame.mouse.get_pos()
    survole_bouton = False
    # Gestion des événements (clavier, souris, fermeture, ...)
    for event in pygame.event.get():
        # Quitter le jeu
        if event.type == pygame.QUIT:
            play = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                play = False

    # Affichage
    screen.fill("white")

    # Menu
    while menu:

        # Variables
        position_souris = pygame.mouse.get_pos()

        # Evenements
        for event in pygame.event.get():
            # Quitter le jeu
            if event.type == pygame.QUIT:
                menu = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    menu = False
            if pygame.Rect(x_menu, y1, largeur_bouton, hauteur_bouton).collidepoint(position_souris):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                    menu = False
                    guitar = True
            elif pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton).collidepoint(position_souris):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
            elif pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton).collidepoint(position_souris):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                    menu = False
                    form = True
            else:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

        # Affichage
        screen.fill("white")

        pygame.draw.rect(screen, ("blue"), pygame.Rect(x_menu, y1, largeur_bouton, hauteur_bouton), border_radius=12)
        texte = font.render("Jouer", True, (255, 255, 255))
        screen.blit(texte, texte.get_rect(center=pygame.Rect(x_menu, y1, largeur_bouton, hauteur_bouton).center))

        pygame.draw.rect(screen, ("grey"), pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton), border_radius=12)
        texte = font.render("Voir les scores", True, (255, 255, 255))
        screen.blit(texte, texte.get_rect(center=pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton).center))
        
        pygame.draw.rect(screen, ("grey"), pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton), border_radius=12)
        texte = font.render("S'identifier", True, (255, 255, 255))
        screen.blit(texte, texte.get_rect(center=pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton).center))

        # Mise à jour de l'affichage
        pygame.display.flip()
            
        # Limite à 60 images par seconde
        clock.tick(60)

    # Formulaire
    while form:
        # Variables
        position_souris = pygame.mouse.get_pos()

        # Evenements
        for event in pygame.event.get():
            # Quitter le jeu
            if event.type == pygame.QUIT:
                form = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    form = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                champ_id_actif = pygame.Rect(x_menu, y1, largeur_bouton, hauteur_bouton).collidepoint(event.pos)
                champ_pw_actif = pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton).collidepoint(event.pos)
            if event.type == pygame.KEYDOWN and champ_id_actif:
                if event.key == (pygame.K_RETURN or pygame.K_KP_ENTER):
                    champ_id_actif = False
                elif event.key == pygame.K_BACKSPACE:
                    id_input = id_input[:-1]
                else:
                    if event.unicode.isprintable():
                        id_input += event.unicode
            if event.type == pygame.KEYDOWN and champ_pw_actif:
                if event.key == (pygame.K_RETURN or pygame.K_KP_ENTER):
                    champ_pw_actif = False
                elif event.key == pygame.K_BACKSPACE:
                    pw_input = pw_input[:-1]
                else:
                    if event.unicode.isprintable():
                        pw_input += event.unicode
            if pygame.Rect(x_menu, y1, largeur_bouton, hauteur_bouton).collidepoint(position_souris):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
            elif pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton).collidepoint(position_souris):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
            elif pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton).collidepoint(position_souris):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
            else:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

        # Affichage
        screen.fill("white")

        if champ_id_actif == False and id_input == "":
            txt_id = font.render("Identifiant", True, "black")
        else:
            txt_id = font.render(id_input, True, "black")

        if champ_pw_actif == False and pw_input == "":
            txt_pw = font.render("Mot de Passe", True, "black")
        else:
            txt_pw = font.render(pw_input, True, "black")

        pygame.draw.rect(screen, "blue" if champ_id_actif else "gray", pygame.Rect(x_menu, y1, largeur_bouton, hauteur_bouton), 2, border_radius=12)
        screen.blit(txt_id, txt_id.get_rect(center=pygame.Rect(x_menu, y1, largeur_bouton, hauteur_bouton).center))

        pygame.draw.rect(screen, "blue" if champ_pw_actif else "gray", pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton), 2, border_radius=12)
        screen.blit(txt_pw, txt_pw.get_rect(center=pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton).center))

        pygame.draw.rect(screen, "green", pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton), border_radius=12)
        texte = font.render("Envoyer", True, "white")
        screen.blit(texte, texte.get_rect(center=pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton).center))

        # Mise à jour de l'affichage
        pygame.display.flip()
            
        # Limite à 60 images par seconde
        clock.tick(60)

    while guitar:
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                ecran.fill("black")

        for touche in [touches1, touches2, touches3]:
            touche.dessiner(ecran)

        pygame.display.flip() 
        clock.tick(60)

    # Mise à jour de l'affichage
    pygame.display.flip()
    
    # Limite à 60 images par seconde
    clock.tick(60)

# Fermeture propre
pygame.quit()

















#partie de Bilal

"""GPIO.setmode(GPIO.BCM)

GPIO.setup(num_pin, GPIO.IN)


button = GroveButton(22)

def on_press(t):


def on_release(t):


button.on_press = on_press
button.on_release = on_release




pygame.mixer.init()
pygame.mixer.music.load("ACDC - Highway to Hell (Official Video).mp3")  # Fonctionne aussi avec un fichier .wav
pygame.mixer.music.play()

while pygame.mixer.music.get_busy():
    time.sleep(0.5)"""










while guitar:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    ecran.fill("black")

    for touche in [touches1, touches2, touches3]:
        touche.dessiner(ecran)

    pygame.display.flip()
    clock.tick(60)