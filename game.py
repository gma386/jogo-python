# -*- coding: utf-8 -*-

import pgzrun
import os

os.environ['SDL_VIDEO_CENTERED'] = '1'

WIDTH = 800
HEIGHT = 600

GRAVITY = 0.8
JUMP_STRENGTH = -18
GROUND_LEVEL = 480

game_state = 'menu'

walk_right_anim = ["walk1-right", "walk2-right", "walk3-right"]
walk_left_anim = ["walk1-left", "walk2-left", "walk3-left"]

player = Actor(walk_right_anim[0])
platforms = []
flag = Actor('bandeira')

def reset_game():
    global platforms
    player.pos = (WIDTH / 2, GROUND_LEVEL)
    player.y_velocity = 0
    player.is_moving = False
    player.direction = "right"
    player.image = walk_right_anim[0]
    player.anim_frame = 0
    player.anim_timer = 0
    player.anim_speed = 6

    # Plataformas
    p1 = Actor('plataforma', (150, 350))
    p1.speed = 1.5

    p2 = Actor('plataforma', (650, 350))
    p2.speed = -1.5

    p3 = Actor('plataforma', (WIDTH / 2, 200))  # plataforma fixa da bandeira

    platforms = [p1, p2, p3]
    
    # Bandeira um pouco mais alta
    flag.pos = (WIDTH / 2, 140)

def draw():
    screen.blit("cenario", (0, 0))

    if game_state == 'menu':
        screen.draw.text("JOGO DE PLATAFORMA", center=(WIDTH / 2, HEIGHT / 2 - 50), fontsize=60, color="white", owidth=1)
        screen.draw.text("Clique para iniciar", center=(WIDTH / 2, HEIGHT / 2 + 20), fontsize=40, color="yellow", owidth=1, fontname="dejavusans.ttf")
    
    elif game_state == 'playing':
        for platform in platforms:
            platform.draw()
        flag.draw()
        player.draw()

    elif game_state == 'win':
        screen.draw.text("GANHADOR!!", center=(WIDTH / 2, HEIGHT / 2 - 50), fontsize=80, color="green", owidth=1,fontname="dejavusans.ttf")
        screen.draw.text("Clique para voltar ao menu", center=(WIDTH / 2, HEIGHT / 2 + 40), fontsize=40, color="white", owidth=1, fontname="dejavusans.ttf")

def update():
    if game_state == 'playing':
        update_playing()

def update_playing():
    player.y_velocity += GRAVITY
    player.y += player.y_velocity
    
    player.is_moving = False
    if keyboard.left:
        player.x -= 5
        player.is_moving = True
        player.direction = 'left'
    if keyboard.right:
        player.x += 5
        player.is_moving = True
        player.direction = 'right'

    if player.left < 0:
        player.left = 0
    if player.right > WIDTH:
        player.right = WIDTH
    
    landed_on_platform = False
    for platform in platforms:
        # Movimento de plataformas móveis
        if hasattr(platform, 'speed'):
            platform.x += platform.speed
            if platform.left < 0 or platform.right > WIDTH:
                platform.speed *= -1

        # Colisão com plataformas
        if player.colliderect(platform):
            # Se caindo, pousa
            if player.y_velocity > 0 and player.bottom < platform.bottom + 10:
                player.bottom = platform.top
                player.y_velocity = 0
                landed_on_platform = True
                if hasattr(platform, 'speed'):
                    player.x += platform.speed
            # Se subindo, bate a cabeça
            elif player.y_velocity < 0 and player.top > platform.top - 10:
                player.top = platform.bottom
                player.y_velocity = 0
    
    # Chão
    if player.y >= GROUND_LEVEL:
        player.y = GROUND_LEVEL
        player.y_velocity = 0
        on_solid_ground = True
    else:
        on_solid_ground = False

    # Pulo
    if keyboard.space and (on_solid_ground or landed_on_platform):
        player.y_velocity = JUMP_STRENGTH
        sounds.jump.play()  # Som de pulo

    # Animação de caminhada
    if player.is_moving:
        player.anim_timer += 1
        if player.anim_timer >= player.anim_speed:
            player.anim_timer = 0
            player.anim_frame = (player.anim_frame + 1) % len(walk_right_anim)
            if player.direction == 'right':
                player.image = walk_right_anim[player.anim_frame]
            else:
                player.image = walk_left_anim[player.anim_frame]
    else:
        if player.direction == 'right':
            player.image = walk_right_anim[0]
        else:
            player.image = walk_left_anim[0]

    global game_state
    if player.colliderect(flag):
        game_state = 'win'
        sounds.win.play()  # Som de vitória

def on_mouse_down(pos):
    global game_state
    if game_state == 'menu':
        reset_game()
        game_state = 'playing'
    elif game_state == 'win':
        game_state = 'menu'
        

pgzrun.go()
