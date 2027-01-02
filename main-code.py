import pygame
import sqlite3
import time
import sys
#import RPi.GPIO as GPIO
#from grove.grove_button import GroveButton

"""
Compte test:
ID : Test
MDP : blabla
"""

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
    def __init__(self, etat, position, pin):
        self.etat = etat  # ("repo", "descente", "presque", "perfect" ou "appuyee")
        self.position_initiale = position  # (x, y_touches) = la ligne cible
        self.position = (position[0], -80)
        self.largeur = 100   
        self.hauteur = 180   
        self.rect = pygame.Rect(self.position[0], self.position[1], self.largeur, self.hauteur)
        self.pin = pin
        self.vitesse = 6

    def dessiner(self, surface):
        # Couleur différente pour chaque état actif
        if self.etat == "descente":
            pygame.draw.rect(surface, "red", self.rect, border_radius=10)
        elif self.etat == "presque":
            pygame.draw.rect(surface, "yellow", self.rect, border_radius=10)
        elif self.etat == "perfect":
            pygame.draw.rect(surface, "green", self.rect, border_radius=10)
        elif self.etat == "appuyee":
            pygame.draw.rect(surface, "grey", self.rect, border_radius=10)

    def descendre(self):
        if self.etat != "repo":
            y = self.position[1] + self.vitesse
            self.position = (self.position_initiale[0], y)
            self.rect = pygame.Rect(self.position[0], self.position[1], self.largeur, self.hauteur)

            # On se base sur le centre vertical du rectangle
            centre_y = self.position[1] + (self.hauteur // 2)
            # On remonte légèrement la cible de 35 px pour que le "perfect" arrive un peu plus tôt
            cible_y = self.position_initiale[1] - 35

            debut_presque = cible_y * (2 / 3)
            marge_perfect = cible_y / 14
            fin_presque = cible_y + (cible_y / 10)

            if self.etat == "appuyee":
                if centre_y > fin_presque:
                    self.changer_etat("repo")
            else:
                if (cible_y - marge_perfect) <= centre_y <= (cible_y + marge_perfect):
                    self.changer_etat("perfect")
                elif (debut_presque <= centre_y < (cible_y - marge_perfect)) or ((cible_y + marge_perfect) < centre_y <= fin_presque):
                    self.changer_etat("presque")
                elif centre_y < debut_presque:
                    self.changer_etat("descente")
                elif centre_y > fin_presque:
                    self.changer_etat("repo")

    def changer_etat(self, nouvel_etat):
        self.etat = nouvel_etat
        if nouvel_etat == "repo":
            self.position = (self.position_initiale[0], -self.hauteur)
            self.rect = pygame.Rect(self.position[0], self.position[1], self.largeur, self.hauteur)

    def lancer_note(self):
        # La note part en haut dans l'état "descente" (0 point)
        if self.etat == "repo":
            self.position = (self.position_initiale[0], 0)
            self.rect = pygame.Rect(self.position[0], self.position[1], self.largeur, self.hauteur)
            self.etat = "descente"

    def est_appuyee(self):
        # Version CLAVIER pour tester sur PC
        touches_clavier = pygame.key.get_pressed()
        return touches_clavier[self.pin]

        # Version RASPBERRY PI:
        # return GPIO.input(self.pin) == GPIO.HIGH

#fonction pour jouer la musique avec le speaker du raspberry pi
def jouer_musique():
    pygame.mixer.init()
    pygame.mixer.music.load("ACDC - Highway to Hell (Official Video).mp3")
    pygame.mixer.music.play()

# Initialisation des variables pour les touches
largeur_touche=80
longeur_touche=280
espacement_touche= (screen_w-(3*largeur_touche))/4

x_touches = (screen_w ) // 2
y_touches = int(screen_h * 2 / 3)

x1=x_touches -1 * (largeur_touche + espacement_touche)
x2=x_touches + 0 * (largeur_touche + espacement_touche)
x3=x_touches + 1 * (largeur_touche + espacement_touche)

"""
touches1=Touche("repo", (x1, y_touches), 22)
touches2=Touche("presque", (x2, y_touches), 23)
touches3=Touche("perfect", (x3, y_touches), 24)
"""

# Version CLAVIER (flèches directionnelles)
touches1 = Touche("repo", (x1, y_touches), pygame.K_LEFT)
touches2 = Touche("repo", (x2, y_touches), pygame.K_DOWN)
touches3 = Touche("repo", (x3, y_touches), pygame.K_RIGHT)



# Global
BDD = sqlite3.connect("BDD_GH.db")
cursor = BDD.cursor()
compte = {"id" : None, "pw" : None}
play = True
menu = True
form = False
scores = False
guitar = False
pour_temps = False
font = pygame.font.Font(None, 32)
titre = pygame.font.Font(None, 120)
fleche = pygame.image.load("fleche.png").convert_alpha()
fleche_redim = pygame.transform.scale(fleche, (100, 100))
fleche_rect = fleche_redim.get_rect(center=(100,100))

logo = pygame.image.load("logo.png")
logo_redim = pygame.transform.scale(logo, (screen_w/1.5, screen_h/4))

image_lvl1 = pygame.image.load("1er_image_de_fond.jpeg")
image_lvl1_redim = pygame.transform.scale(image_lvl1, (screen_w, screen_h))

image_conexion = pygame.image.load("img_fond_conex.jpeg")
image_conexion_redim = pygame.transform.scale(image_conexion, (screen_w, screen_h))

image_creation = pygame.image.load("img_fond_crea_compte.jpeg")
image_creation_redim = pygame.transform.scale(image_creation, (screen_w, screen_h))

image_menu = pygame.image.load("img_fond_menu.jpeg")
image_menu_redim = pygame.transform.scale(image_menu, (screen_w, screen_h))

# Formulaire
champ_id_actif = False
champ_pw_actif = False
id_input = ""
pw_input = ""
connexion = True
creation = False
erreur_id = [font.render("Cet identifiant existe deja.", True, "red"),False]
erreur_existe = [font.render("Cet identifiant n'existe pas.", True, "red"),False]
erreur_valide = [font.render("Veuillez entrer une valeur valide.", True, "red"),False]
erreur_pw = [font.render("Mot de passe incorrect.", True, "red"),False]

logo_connexion = pygame.image.load("connexion.png")
logo_connexion_redim = pygame.transform.scale(logo_connexion, (screen_w/2, screen_h/6))

logo_inscription = pygame.image.load("inscription.png")
logo_inscription_redim = pygame.transform.scale(logo_inscription, (screen_w/2, screen_h/6))

# Menu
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
y4 = y_menu + 4 * (hauteur_bouton + espacement)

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
                    pour_temps = True
            elif pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton).collidepoint(position_souris):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                    menu = False
                    scores = True
            elif pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton).collidepoint(position_souris):
                if compte["id"] == None:
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                        menu = False
                        form = True
                else:
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        compte["id"] = None
                        compte["pw"] = None
            else:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

        # Affichage
        screen.blit(image_menu_redim, (0, 0))

        screen.blit(logo_redim,logo_redim.get_rect(center=(screen_w/2,y1/2)))

        pygame.draw.rect(screen, ("black"), pygame.Rect(x_menu, y1, largeur_bouton, hauteur_bouton), border_radius=12)
        texte = font.render("Jouer", True, (255, 255, 255))
        screen.blit(texte, texte.get_rect(center=pygame.Rect(x_menu, y1, largeur_bouton, hauteur_bouton).center))

        pygame.draw.rect(screen, ("grey"), pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton), border_radius=12)
        texte = font.render("Voir les scores", True, (255, 255, 255))
        screen.blit(texte, texte.get_rect(center=pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton).center))

        if compte["id"] == None:
            pygame.draw.rect(screen, ("grey"), pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton), border_radius=12)
            texte = font.render("Se connecter", True, (255, 255, 255))
            screen.blit(texte, texte.get_rect(center=pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton).center))
        else:
            pygame.draw.rect(screen, ("red"), pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton), border_radius=12)
            texte = font.render("Se déconnecter", True, (255, 255, 255))
            screen.blit(texte, texte.get_rect(center=pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton).center))

        affichage_compte = font.render(compte["id"], True, "white")
        screen.blit(affichage_compte, affichage_compte.get_rect(center=(60, screen_h-60)))

        # Mise à jour de l'affichage
        pygame.display.flip()
            
        # Limite à 60 images par seconde
        clock.tick(60)

    while scores:
        # Variables
        position_souris = pygame.mouse.get_pos()

        #Evenements
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                scores = False
                play = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                scores = False
                menu = True
            if pygame.Rect(fleche_rect).collidepoint(position_souris):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    scores = False
                    menu = True
            #Souris normale
            else:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

        screen.fill((19, 22, 32))

        marge = screen_w // 16
        espace = screen_w // 40
        largeur_dispo = screen_w - 2 * marge - espace
        largeur_classement = largeur_dispo * 3 // 5
        haut = screen_h // 4
        hauteur = screen_h // 2

        classement = pygame.Rect(marge, haut, largeur_classement, hauteur)
        record = pygame.Rect(
            classement.right + espace, haut,
            largeur_dispo - largeur_classement, hauteur
        )

        texte = font.render("SCORES", True, "white")
        screen.blit(texte, texte.get_rect(center=(screen_w // 2, haut // 2)))

        for panneau, nom in (
            (classement, "Classement général"),
            (record, "Record personnel"),
        ):
            pygame.draw.rect(screen, (32, 38, 53), panneau, border_radius=14)
            texte = font.render(nom, True, "white")
            screen.blit(texte, texte.get_rect(midtop=(panneau.centerx, haut + 16)))

        for colonne, nom in enumerate(("Rang", "Joueur", "Score")):
            x = classement.left + classement.width * (2 * colonne + 1) // 6
            texte = font.render(nom, True, (104, 218, 166))
            screen.blit(texte, texte.get_rect(midtop=(x, haut + hauteur // 4)))

        screen.blit(fleche_redim, fleche_rect)
        pygame.display.flip()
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
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    form = False

            #Champ d'écriture
            if event.type == pygame.MOUSEBUTTONDOWN:
                champ_id_actif = pygame.Rect(x_menu, y1, largeur_bouton, hauteur_bouton).collidepoint(event.pos)
                champ_pw_actif = pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton).collidepoint(event.pos)

            #Ecriture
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

            #Survole de la souris
            if pygame.Rect(x_menu, y1, largeur_bouton, hauteur_bouton).collidepoint(position_souris):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
            elif pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton).collidepoint(position_souris):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
            #Clic sur le bouton de validation
            elif pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton).collidepoint(position_souris):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    erreur_id[1] = False
                    erreur_valide[1] = False
                    erreur_pw[1] = False
                    erreur_existe[1] = False
                    if creation:
                        liste_id = [elem[0] for elem in cursor.execute("SELECT ID FROM users").fetchall()]
                        if id_input != "" and pw_input != "":
                            if not(id_input in liste_id):
                                cursor.execute(
                                    "INSERT INTO users (ID, Password) VALUES (?, ?)",
                                    (id_input, pw_input)
                                )
                                BDD.commit()
                                compte["id"] = id_input
                                compte["pw"] = pw_input
                                form = False
                                menu = True
                            else:
                                erreur_id[1] = True
                        else:
                            erreur_valide[1] = True
                    if connexion:
                        if id_input != "" and pw_input != "":
                            liste_id = [elem[0] for elem in cursor.execute("SELECT ID FROM users").fetchall()]
                            if id_input in liste_id:
                                mdp = (cursor.execute("SELECT Password FROM users WHERE ID = ?", (id_input,)).fetchone())[0]
                                if mdp == pw_input:
                                    compte["id"] = id_input
                                    compte["pw"] = pw_input
                                    form = False
                                    menu = True
                                else:
                                    erreur_pw[1] = True
                            else:
                                erreur_existe[1] = True
                        else:
                            erreur_valide[1] = True
                    id_input = ""
                    pw_input = ""

            #Clic sur le bouton bascule connexion/création
            elif pygame.Rect(redirect.get_rect(center=(screen_w/2,y3 + hauteur_bouton + 2*espacement))).collidepoint(position_souris):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    erreur_id[1] = False
                    erreur_valide[1] = False
                    erreur_pw[1] = False
                    erreur_existe[1] = False
                    connexion = not(connexion)
                    creation = not(creation)
                    id_input = ""
                    pw_input = ""

            #Clic sur la fleche
            elif pygame.Rect(fleche_rect).collidepoint(position_souris):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    erreur_id[1] = False
                    erreur_valide[1] = False
                    erreur_pw[1] = False
                    erreur_existe[1] = False
                    form = False
                    menu = True
            #Souris normale
            else:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

        # Affichage
        if connexion:
            screen.blit(image_conexion_redim,(0,0))
            screen.blit(logo_connexion_redim,logo_connexion_redim.get_rect(center=(screen_w/2,y1/2)))
        else:
            screen.blit(image_creation_redim,(0,0))
            screen.blit(logo_inscription_redim,logo_inscription_redim.get_rect(center=(screen_w/2,y1/2)))

        #Bouton de bascule connexion/création
        if connexion:
            redirect = font.render("Créer un compte", True, "white")
        else:
            redirect = font.render("Se connecter", True, "white")
        screen.blit(redirect, redirect.get_rect(center=(screen_w/2,y3 + hauteur_bouton + 2*espacement)))

        #Affichage des textes
        if champ_id_actif == False and id_input == "":
            txt_id = font.render("Identifiant", True, "white")
        else:
            txt_id = font.render(id_input, True, "white")

        if champ_pw_actif == False and pw_input == "":
            txt_pw = font.render("Mot de Passe", True, "white")
        else:
            txt_pw = font.render(pw_input, True, "white")

        #Champ identifiant
        pygame.draw.rect(screen, "red" if champ_id_actif else "white", pygame.Rect(x_menu, y1, largeur_bouton, hauteur_bouton), 2, border_radius=12)
        screen.blit(txt_id, txt_id.get_rect(center=pygame.Rect(x_menu, y1, largeur_bouton, hauteur_bouton).center))

        #Champ mot de passe
        pygame.draw.rect(screen, "red" if champ_pw_actif else "white", pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton), 2, border_radius=12)
        screen.blit(txt_pw, txt_pw.get_rect(center=pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton).center))

        #Bouton de validation/envoi des donées
        if connexion:
            btn = font.render("Se connecter", True, "white")
        else:
            btn = font.render("Créer", True, "white")
        pygame.draw.rect(screen, "black", pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton), border_radius=12)
        screen.blit(btn, btn.get_rect(center=pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton).center))

        #Fleche pour revenir au menu
        screen.blit(fleche_redim, fleche_rect)

        #Affichage de l'erreur
        if erreur_pw[1]:
            screen.blit(erreur_pw[0],erreur_pw[0].get_rect(center=pygame.Rect(x_menu, y4, largeur_bouton, hauteur_bouton).center))
        elif erreur_valide[1]:
            screen.blit(erreur_valide[0],erreur_valide[0].get_rect(center=pygame.Rect(x_menu, y4, largeur_bouton, hauteur_bouton).center))
        elif erreur_id[1]:
            screen.blit(erreur_id[0],erreur_id[0].get_rect(center=pygame.Rect(x_menu, y4, largeur_bouton, hauteur_bouton).center))
        elif erreur_existe[1]:
            screen.blit(erreur_existe[0],erreur_existe[0].get_rect(center=pygame.Rect(x_menu, y4, largeur_bouton, hauteur_bouton).center))

        # Mise à jour de l'affichage
        pygame.display.flip()

        # Limite à 60 images par seconde
        clock.tick(60)
        
    while guitar:
        if pour_temps:
            start_time = pygame.time.get_ticks()
            pour_temps = False
            score = 0
            musique = False
            fin_partie = False
            nb_notes = 0
            prochaine_note = 0
            for t in [touches1, touches2, touches3]:
                t.changer_etat("repo")

        touches = [touches1, touches2, touches3]
        position_souris = pygame.mouse.get_pos()

        # Boutons de l'écran de fin
        btn_rejouer = pygame.Rect(x_menu, y2, largeur_bouton, hauteur_bouton)
        btn_menu = pygame.Rect(x_menu, y3, largeur_bouton, hauteur_bouton)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                guitar = False
                play = False
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.mixer.music.stop()
                    guitar = False
                    menu = True

                # Vérification des appuis clavier (1 seule fois par pression)
                if musique and not fin_partie:
                    for touche in touches:
                        if event.key == touche.pin:
                            if touche.etat == "perfect":
                                touche.changer_etat("repo")
                                score += 10
                            elif touche.etat == "presque":
                                touche.changer_etat("appuyee")  # Devient grise et continue de descendre
                                score += 5
                            elif touche.etat == "descente":
                                touche.changer_etat("appuyee")  # Devient grise, 0 point
                            elif touche.etat == "appuyee":
                                # Déjà appuyée : 0 point
                                pass
                            elif touche.etat == "repo":
                                score -= 2
                            if score < 0:
                                score = 0
            # Clics sur les boutons de l'écran de fin
            elif event.type == pygame.MOUSEBUTTONDOWN and fin_partie:
                if btn_rejouer.collidepoint(position_souris):
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                    pour_temps = True
                elif btn_menu.collidepoint(position_souris):
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
                    guitar = False
                    menu = True

        # Affichage du fond
        screen.blit(image_lvl1_redim, (0, 0))

        # ÉCRAN DE FIN DE PARTIE
        if fin_partie:
            if btn_rejouer.collidepoint(position_souris) or btn_menu.collidepoint(position_souris):
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
            else:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

            txt_fin = titre.render("Partie terminée !", True, "white")
            screen.blit(txt_fin, txt_fin.get_rect(center=(screen_w / 2, y1 - 80)))

            txt_score_final = titre.render(f"Score : {score}", True, (104, 218, 166))
            screen.blit(txt_score_final, txt_score_final.get_rect(center=(screen_w / 2, y1 + 10)))

            pygame.draw.rect(screen, "green", btn_rejouer, border_radius=12)
            texte_rejouer = font.render("Rejouer", True, (255, 255, 255))
            screen.blit(texte_rejouer, texte_rejouer.get_rect(center=btn_rejouer.center))

            pygame.draw.rect(screen, "grey", btn_menu, border_radius=12)
            texte_menu = font.render("Revenir au menu", True, (255, 255, 255))
            screen.blit(texte_menu, texte_menu.get_rect(center=btn_menu.center))

        #PARTIE EN COURS 
        else:
            pygame.draw.line(screen, (0, 0, 0), (0, y_touches), (screen_w, y_touches), 4)
            temps_ecoule = pygame.time.get_ticks() - start_time

            # Décompte 3, 2, 1
            if temps_ecoule < 3000:
                decompte = titre.render(str(3 - temps_ecoule // 1000), True, "black")
                screen.blit(decompte, decompte.get_rect(center=(screen_w / 2, screen_h / 2)))

            # Lancement de la musique une seule fois après le décompte
            elif not musique:
                jouer_musique()
                musique = True
                debut_musique = pygame.time.get_ticks()

            # Phase de jeu active
            if musique:
                temps_musique = pygame.time.get_ticks() - debut_musique

                # On lance les notes selon un rythme varié jusqu'à 71s (fin du 1er refrain)
                if temps_musique < 70000 and temps_musique >= prochaine_note:

                    # 1. INTRO (de 0 à 18 secondes)
                    if temps_musique < 18000:
                        if nb_notes % 3 == 0:
                            touches1.lancer_note()
                            prochaine_note += 520
                        elif nb_notes % 3 == 1:
                            touches2.lancer_note()
                            prochaine_note += 520
                        else:
                            touches3.lancer_note()
                            prochaine_note += 1040

                    # 2. COUPLET (de 18 à 48 secondes)
                    elif temps_musique < 48000:
                        if nb_notes % 3 != 0:
                            touches[temps_musique % 3].lancer_note()
                            prochaine_note += 520
                        else:
                            prochaine_note += 780

                    # 3. REFRAIN (de 48 à 70 secondes)
                    else:
                        touches[temps_musique % 3].lancer_note()
                        if nb_notes % 2 == 0:
                            touches[(temps_musique + 1) % 3].lancer_note()
                            prochaine_note += 520
                        else:
                            prochaine_note += 260

                    nb_notes += 1

                # Mise à jour et dessin de chaque touche
                for touche in touches:
                    touche.descendre()
                    touche.dessiner(screen)

                # Affichage du score pendant la partie
                score_screen = titre.render(str(score), True, "white")
                screen.blit(score_screen, score_screen.get_rect(center=(screen_w / 2, 80)))

                # Fin automatique après le premier refrain (71s) -> sauvegarde + écran de fin
                if temps_musique >= 71000:
                    pygame.mixer.music.stop()
                    fin_partie = True
                    if compte["id"] != None:
                        cursor.execute(
                            "INSERT INTO Scores (Name, Score) VALUES (?, ?)",
                            (compte["id"], score)
                        )
                        BDD.commit()

        # Mise à jour de l'affichage
        pygame.display.flip()
        clock.tick(60)

    # Mise à jour de l'affichage
    pygame.display.flip()
    
    # Limite à 60 images par seconde
    clock.tick(60)

# Fermeture propre
cursor.close()
BDD.close()
pygame.quit()
