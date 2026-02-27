
import pygame
import random
import json
import os

pygame.init()

# صفحه
WIDTH, HEIGHT = 1000, 600
TILE = 40
CHUNK_WIDTH = 16
WORLD_CHUNKS = 20
WORLD_WIDTH = CHUNK_WIDTH * WORLD_CHUNKS
WORLD_HEIGHT = 50

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("EclipseCraft v4")

clock = pygame.time.Clock()

# رنگ‌ها
SKY = (100, 180, 255)
DIRT = (139, 69, 19)
STONE = (100, 100, 100)
LAVA = (255, 80, 0)
WATER = (30, 144, 255)
GRASS = (50, 200, 50)
PLAYER_COLOR = (255, 50, 50)
ZOMBIE_COLOR = (100, 255, 100)
ARCHER_COLOR = (255, 150, 50)
BOSS_COLOR = (180, 0, 255)
ARROW_COLOR = (255, 255, 0)

# جهان
world = [[0 for _ in range(WORLD_WIDTH)] for _ in range(WORLD_HEIGHT)]
ground = WORLD_HEIGHT // 2

for y in range(WORLD_HEIGHT):
    for x in range(WORLD_WIDTH):
        if y > ground:
            world[y][x] = 1
        elif y == ground:
            world[y][x] = 2  # Grass

# آب و گدازه
for _ in range(30):
    wx = random.randint(0, WORLD_WIDTH-1)
    for y in range(ground, ground+3):
        world[y][wx] = 3  # Lava
for _ in range(20):
    wx = random.randint(0, WORLD_WIDTH-1)
    world[ground][wx] = 4  # Water

# بازیکن
player = {"x":10, "y":ground-1, "health":100, "dir":1}
inventory = {"blocks":0}
tool = {"durability":100}

# دشمن‌ها
zombies = [{"x":random.randint(20, WORLD_WIDTH-20),"y":ground-1} for _ in range(5)]
archers = [{"x":random.randint(30, WORLD_WIDTH-10),"y":ground-1} for _ in range(2)]
boss = {"x":WORLD_WIDTH-20,"y":ground-1,"health":200,"active":False}

arrows = []
enemy_arrows = []

camera_x = 0

def reset_player():
    player["x"] = 10
    player["y"] = ground-1
    player["health"] = 100

running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx,my = pygame.mouse.get_pos()
            gx = (mx + camera_x)//TILE
            gy = my//TILE
            if 0<=gx<WORLD_WIDTH and 0<=gy<WORLD_HEIGHT:
                if event.button == 1 and tool["durability"]>0:
                    if world[gy][gx]!=0:
                        world[gy][gx]=0
                        inventory["blocks"]+=1
                        tool["durability"]-=1
                elif event.button == 3 and inventory["blocks"]>0:
                    world[gy][gx]=1
                    inventory["blocks"]-=1

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                arrows.append({"x":player["x"],"y":player["y"],"dir":player["dir"]})

    keys = pygame.key.get_pressed()
    if keys[pygame.K_a]:
        player["x"] -= 0.2
        player["dir"]=-1
    if keys[pygame.K_d]:
        player["x"] += 0.2
        player["dir"]=1

    player["x"] = max(0,min(WORLD_WIDTH-1,player["x"]))
    camera_x = int(player["x"]*TILE - WIDTH//2)
    camera_x = max(0,min(WORLD_WIDTH*TILE - WIDTH, camera_x))

    # برخورد با Lava
    if world[int(player["y"])][int(player["x"])]==3:
        player["health"]-=0.5

    # دشمن‌ها
    for z in zombies:
        if z["x"]<player["x"]: z["x"]+=0.03
        elif z["x"]>player["x"]: z["x"]-=0.03
        if abs(z["x"]-player["x"])<1: player["health"]-=0.1

    for a in archers:
        if random.random()<0.01:
            direction = 1 if player["x"]>a["x"] else -1
            enemy_arrows.append({"x":a["x"],"y":a["y"],"dir":direction})

    # باس فعال
    if len(zombies)==0 and not boss["active"]:
        boss["active"]=True

    if boss["active"]:
        if boss["x"]<player["x"]: boss["x"]+=0.05
        elif boss["x"]>player["x"]: boss["x"]-=0.05
        if abs(boss["x"]-player["x"])<1: player["health"]-=0.3

    # تیرهای بازیکن
    for arrow in arrows[:]:
        arrow["x"] += 0.6*arrow["dir"]
        for z in zombies:
            if abs(z["x"]-arrow["x"])<1:
                zombies.remove(z)
                arrows.remove(arrow)
                break
        if boss["active"] and abs(boss["x"]-arrow["x"])<1:
            boss["health"] -=5
            arrows.remove(arrow)


# تیرهای دشمن
    for ea in enemy_arrows[:]:
        ea["x"]+=0.5*ea["dir"]
        if abs(ea["x"]-player["x"])<1:
            player["health"]-=5
            enemy_arrows.remove(ea)

    if player["health"]<=0: reset_player()

    # رسم
    screen.fill(SKY)
    for y in range(WORLD_HEIGHT):
        for x in range(WORLD_WIDTH):
            tile=world[y][x]
            if tile!=0:
                color=DIRT
                if tile==1: color=GRASS
                if tile==2: color=STONE
                if tile==3: color=LAVA
                if tile==4: color=WATER
                pygame.draw.rect(screen,color,(x*TILE-camera_x,y*TILE,TILE,TILE))

    pygame.draw.rect(screen,PLAYER_COLOR,(player["x"]*TILE-camera_x,player["y"]*TILE,TILE,TILE))
    for z in zombies: pygame.draw.rect(screen,ZOMBIE_COLOR,(z["x"]*TILE-camera_x,z["y"]*TILE,TILE,TILE))
    for a in archers: pygame.draw.rect(screen,ARCHER_COLOR,(a["x"]*TILE-camera_x,a["y"]*TILE,TILE,TILE))
    if boss["active"]: pygame.draw.rect(screen,BOSS_COLOR,(boss["x"]*TILE-camera_x,boss["y"]*TILE,TILE,TILE))
    for arrow in arrows: pygame.draw.rect(screen,ARROW_COLOR,(arrow["x"]*TILE-camera_x,arrow["y"]*TILE,10,5))
    for ea in enemy_arrows: pygame.draw.rect(screen,(255,0,0),(ea["x"]*TILE-camera_x,ea["y"]*TILE,10,5))

    font=pygame.font.SysFont(None,28)
    ui=font.render(f"HP:{int(player['health'])}  Blocks:{inventory['blocks']}  Tool:{tool['durability']}  BossHP:{boss['health'] if boss['active'] else 0}",True,(255,255,255))
    screen.blit(ui,(20,20))

    pygame.display.flip()

pygame.quit()
input("Press Enter to exit...")