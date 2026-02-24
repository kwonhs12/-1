import pygame
import random
import time
import sys

fps = 15
frame = (720, 480)

black = pygame.Color(0, 0, 0)
white = pygame.Color(255, 255, 255)
red = pygame.Color(255, 0, 0)
green = pygame.Color(0, 255, 0)
blue = pygame.Color(0, 0, 255)
nice = pygame.Color(204, 213, 216)
yellow = pygame.Color(255,255,0)

fps_controller = pygame.time.Clock()

snake_pos = [100, 50]
snake_body = [[100, 50], [100-10, 50], [100-(2*10), 50],[100-(3*10), 50],[100-(4*10), 50],[100-(5*10), 50],[100-(6*10), 50]]

monster_pos = [500,200]
monster_body = [[500,200], [500,190], [500,180], [500,170]]

food_pos = [random.randrange(1, (frame[0]//10)) * 10,
            random.randrange(1, (frame[1]//10)) * 10]
food_spawn = True

direction = 'RIGHT'
monster_direction = "DOWN"

score = 0

walls = []

wall_pos = [random.randrange(1, (frame[0]//10)) * 10,
            random.randrange(1, (frame[1]//10)) * 10]

wall_size = [random.randrange(10,100), random.randrange(10,100)]

wall_spawn = 0

item_pos = [random.randrange(1, (frame[0]//10)) * 10,
            random.randrange(1, (frame[1]//10)) * 10]
item_spawn = True

# 아이템 효과 지속 시간을 위한 변수 추가
item_effect_timer = 0


def Init(size):
    check_errors = pygame.init()
    if check_errors[1] > 0:
        print(f'[!] Had {check_errors[1]} errors when initialising game, exiting...')
        sys.exit(-1)
    else:
        print('[+] Game successfully initialised')
    pygame.display.set_caption('Snake Example with PyGame')
    game_window = pygame.display.set_mode(size)
    return game_window

def show_score(window, size, choice, color, font, fontsize):
    score_font = pygame.font.SysFont(font, fontsize)
    score_surface = score_font.render('Score : ' + str(score), True, color)
    score_rect = score_surface.get_rect()
    if choice == 1:
        score_rect.midtop = (size[0]/10, 15)
    else:
        score_rect.midtop = (size[0]/2, size[1]/1.25)
    window.blit(score_surface, score_rect)

def game_over(window, size):
    my_font = pygame.font.SysFont('times new roman', 90)
    game_over_surface = my_font.render('Game Over', True, red)
    game_over_rect = game_over_surface.get_rect()
    game_over_rect.midtop = (size[0]/2, size[1]/4)
    window.fill(black)
    window.blit(game_over_surface, game_over_rect)
    show_score(window, size, 0, green, 'times', 20)
    pygame.display.flip()
    time.sleep(3)
    pygame.quit()
    sys.exit()

def game_clear(window, size):
    my_font = pygame.font.SysFont('times new roman', 90)
    game_over_surface = my_font.render('Game Clear', True, green)
    game_over_rect = game_over_surface.get_rect()
    game_over_rect.midtop = (size[0]/2, size[1]/4)
    window.fill(black)
    window.blit(game_over_surface, game_over_rect)
    show_score(window, size, 0, green, 'times', 20)
    pygame.display.flip()
    time.sleep(3)
    pygame.quit()
    sys.exit()

# [수정됨] WASD 우선순위 버그 해결을 위한 괄호 추가
def get_keyboard(key, cur_dir):
    if cur_dir != 'DOWN' and (key == pygame.K_UP or key == ord('w')):
        return 'UP'
    if cur_dir != 'UP' and (key == pygame.K_DOWN or key == ord('s')):
        return 'DOWN'
    if cur_dir != 'RIGHT' and (key == pygame.K_LEFT or key == ord('a')):
        return 'LEFT'
    if cur_dir != 'LEFT' and (key == pygame.K_RIGHT or key == ord('d')):
        return 'RIGHT'
    return cur_dir

def choose_direction(pos, dir):
    dirlist = ["UP", "DOWN", "RIGHT", "LEFT"]
    opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
    rev_dir = opposites.get(dir)
    if rev_dir in dirlist:
        dirlist.remove(rev_dir) 

    if pos[1] - 40 < 0 and "UP" in dirlist: dirlist.remove("UP")
    if pos[1] + 40 > frame[1] - 10 and "DOWN" in dirlist: dirlist.remove("DOWN")
    if pos[0] - 40 < 0 and "LEFT" in dirlist: dirlist.remove("LEFT")
    if pos[0] + 40 > frame[0] - 10 and "RIGHT" in dirlist: dirlist.remove("RIGHT")

    if dir not in dirlist:
        return random.choice(dirlist) if dirlist else dir
    
    if random.random() > 0.93:
        temp_list = [d for d in dirlist if d != dir]
        return random.choice(temp_list) if temp_list else dir
    else:
        return dir
    
def reset_monster():
    global monster_body
    global monster_direction
    global monster_pos

    monster_pos = [random.randrange(1, (frame[0]//10)) * 10, random.randrange(1, (frame[1]//10)) * 10]
    monster_body = [[monster_pos[0],monster_pos[1]], [monster_pos[0],monster_pos[1]-10], [monster_pos[0],monster_pos[1]-20], [monster_pos[0],monster_pos[1]-30]]
    monster_direction = "DOWN"

def play_game():
    global direction, score, food_spawn, food_pos, monster_direction, wall_spawn, walls, item_spawn, item_pos, item_effect_timer
    main_window = Init(frame)
    frame_count = 0
    msg_text = ""
    msg_timer = 0
    msg_duration = 15 
    
    # [수정됨] 입력 잠금 변수 추가 (U턴 버그 방지)
    input_locked = False

    while True:
        frame_count+=1
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.event.post(pygame.event.Event(pygame.QUIT))
                else:
                    # [수정됨] 뱀이 이동하기 전까지 추가 방향 전환 금지
                    if not input_locked:
                        new_direction = get_keyboard(event.key, direction)
                        if new_direction != direction:
                            direction = new_direction
                            input_locked = True # 방향이 바뀌면 이동할 때까지 잠금

        # 벽 기믹 (안전한 스폰 적용)
        if score // 100 > wall_spawn:
            while True: 
                new_wall = pygame.Rect(
                    random.randrange(1, (frame[0]//10)) * 10,
                    random.randrange(1, (frame[1]//10)) * 10,
                    random.randrange(10, 100), 
                    random.randrange(10, 100)
                )
                
                is_safe = True 
                
                food_rect = pygame.Rect(food_pos[0], food_pos[1], 10, 10)
                if new_wall.colliderect(food_rect):
                    is_safe = False
                    
                for pos in snake_body:
                    snake_rect = pygame.Rect(pos[0], pos[1], 10, 10)
                    if new_wall.colliderect(snake_rect):
                        is_safe = False
                        break 
                
                if is_safe:
                    wall = [new_wall.x, new_wall.y, new_wall.width, new_wall.height]
                    walls.append(wall)
                    wall_spawn += 1
                    break
        
        # 실제로 뱀의 위치를 옮깁니다.
        if frame_count%2==0:
            # [수정됨] 뱀이 실제로 이동하는 타이밍에 키보드 입력 잠금 해제
            input_locked = False
            
            if direction == 'UP':
                snake_pos[1] -= 10
            if direction == 'DOWN':
                snake_pos[1] += 10
            if direction == 'LEFT':
                snake_pos[0] -= 10
            if direction == 'RIGHT':
                snake_pos[0] += 10

            snake_body.insert(0, list(snake_pos))
            
            if snake_pos[0] == food_pos[0] and snake_pos[1] == food_pos[1]:
                score += 1
                food_spawn = False
            else:
                snake_body.pop()
            
            if snake_pos[0] == item_pos[0] and snake_pos[1] == item_pos[1]:
                item_spawn = False
                item_effect_timer = 75 
                msg_text = "POWER UP!"
                msg_timer = frame_count
            
            for block in snake_body[1:]:
                if snake_pos[0] == block[0] and snake_pos[1] == block[1]:
                    game_over(main_window, frame)

        if frame_count%4==0:
            monster_direction = choose_direction(monster_pos, monster_direction)
            if monster_direction == 'UP':
                monster_pos[1] -= 10
            if monster_direction == 'DOWN':
                monster_pos[1] += 10
            if monster_direction == 'LEFT':
                monster_pos[0] -= 10
            if monster_direction == 'RIGHT':
                monster_pos[0] += 10

            monster_body.insert(0, list(monster_pos))
            if frame_count%41 !=0:
                monster_body.pop()

        if not food_spawn:
            food_pos = [
                random.randrange(1, (frame[0]//10)) * 10,
                random.randrange(1, (frame[1]//10)) * 10
            ]
            food_spawn = True
            
        if not item_spawn:
            item_pos = [
                random.randrange(1, (frame[0]//10)) * 10,
                random.randrange(1, (frame[1]//10)) * 10
            ]
            item_spawn = True

        main_window.fill(nice)
        
        current_snake_color = blue if item_effect_timer > 0 else green
        
        for pos in snake_body:
            if pos == snake_body[0]:
                pygame.draw.rect(main_window, red,
                            pygame.Rect(pos[0], pos[1], 10, 10))
            else:
                pygame.draw.rect(main_window, current_snake_color,
                            pygame.Rect(pos[0], pos[1], 10, 10))
                
        for pos in monster_body:
            if pos == monster_body[0]:
                pygame.draw.rect(main_window, pygame.Color(116, 0, 255),
                            pygame.Rect(pos[0], pos[1], 10, 10))
            else:
                pygame.draw.rect(main_window, pygame.Color(255, 215, 0),
                            pygame.Rect(pos[0], pos[1], 10, 10))
            
        pygame.draw.rect(main_window, white,
                        pygame.Rect(food_pos[0], food_pos[1], 10, 10))
        
        pygame.draw.rect(main_window, yellow,
                        pygame.Rect(item_pos[0], item_pos[1], 10, 10))
        
        if snake_pos[0] < 0 or snake_pos[0] > frame[0] - 10:
            game_over(main_window, frame)
        if snake_pos[1] < 0 or snake_pos[1] > frame[1] - 10:
            game_over(main_window, frame)

        if item_effect_timer > 0:
            item_effect_timer -= 1
            for m_part in monster_body:
                if snake_pos[0] == m_part[0] and snake_pos[1] == m_part[1]:
                    reset_monster()
                    score += 100
                    msg_text = "DESTROYED!"
                    msg_timer = frame_count
                    break
        else:
            if snake_body[0] in monster_body:
                game_over(main_window,frame)

        if monster_body[0] in snake_body:
            reset_monster()
            score += 100
            msg_text = "NICE!"
            msg_timer = frame_count
        
        for i in range(len(walls)):
            pygame.draw.rect(main_window, red,
                            pygame.Rect(walls[i][0], walls[i][1], walls[i][2], walls[i][3]))

        snake_head_rect = pygame.Rect(snake_pos[0], snake_pos[1], 10, 10) 
        
        for wall in walls:
            wall_rect = pygame.Rect(wall[0], wall[1], wall[2], wall[3]) 
            if snake_head_rect.colliderect(wall_rect):
                game_over(main_window, frame)

        show_score(main_window, frame, 1, white, 'consolas', 20)
        
        if item_effect_timer > 0:
            timer_font = pygame.font.SysFont('consolas', 20)
            timer_surface = timer_font.render(f'POWER: {item_effect_timer//15 + 1}', True, yellow)
            main_window.blit(timer_surface, (frame[0]-120, 15))

        if frame_count - msg_timer < msg_duration and msg_text != "":
            msg_font = pygame.font.SysFont('malgungothic', 40)
            msg_surface = msg_font.render(msg_text, True, blue)
            msg_rect = msg_surface.get_rect()
            msg_rect.midtop = (frame[0]/2, frame[1]/2)
            main_window.blit(msg_surface, msg_rect)

        pygame.display.update()
        fps_controller.tick(fps)

play_game()