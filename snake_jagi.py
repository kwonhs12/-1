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

fps_controller = pygame.time.Clock()

snake_pos = [100, 50]
snake_body = [[100, 50], [100-10, 50], [100-(2*10), 50],[100-(3*10), 50],[100-(4*10), 50],[100-(5*10), 50],[100-(6*10), 50]]

snake2_pos = [500,200]
snake2_body = [[500,200], [500,190], [500,180], [500,170]]

food_pos = [random.randrange(1, (frame[0]//10)) * 10,
            random.randrange(1, (frame[1]//10)) * 10]
food_spawn = True

direction1 = 'RIGHT'
direction2 = "DOWN"

score1 = 0
score2=0

# 전체 맵의 10단위 좌표 생성
all_coords = [[x, y] for x in range(0, frame[0], 10) for y in range(0, frame[1], 10)]

# 장애물(기둥) 좌표 정의 (예: 중앙 60x60 구역)
#obstacle_coords = [[x, y] for x in range(330, 390, 10) for y in range(210, 270, 10)]
# 가로로 긴 벽과 세로로 긴 벽을 합쳐 '십자 통로'를 만듭니다. (중앙 100px은 통로로 비워둠)
obstacle_coords = []

# [핵심] 허용된 좌표 목록 (전체 - 장애물)
allowed_coords = [pos for pos in all_coords if pos not in obstacle_coords]




def Init(size):
    # 초기화 후 error가 일어났는지 알아봅니다.
    # Checks for errors encountered
    check_errors = pygame.init()

    # pygame.init() example output -> (6, 0)
    # 두번째 항목이 error의 수를 알려줍니다.
    # second number in tuple gives number of errors
    if check_errors[1] > 0:
        print(
            f'[!] Had {check_errors[1]} errors when initialising game, exiting...')
        sys.exit(-1)
    else:
        print('[+] Game successfully initialised')

    # pygame.display를 통해 제목, window size를 설정하고 초기화합니다.
    # Initialise game window using pygame.display
    pygame.display.set_caption('Snake Example with PyGame')
    game_window = pygame.display.set_mode(size)
    return game_window



def show_score(window, size, choice, color, font, fontsize):
    # Score를 띄우기 위한 설정입니다.
    # Settings for showing score on screen
    score_font = pygame.font.SysFont(font, fontsize)
    score_surface = score_font.render('player1 : ' + str(score1) + "  /  player2 : "+str(score2), True, color)
    score_rect = score_surface.get_rect()

    # Game over 상황인지 게임중 상황인지에 따라 다른 위치를 선정합니다.
    # Select different location depending on the situation.
    if choice == 1:
        score_rect.midtop = (size[0]/2, 15) # 화면 정중앙 상단
    else:
        score_rect.midtop = (size[0]/2, size[1]/1.25)

    # 설정한 글자를 window에 복사합니다.
    # Copy the string to windows
    window.blit(score_surface, score_rect)


def game_over(window, size,text):
    # 'Game Over'문구를 띄우기 위한 설정입니다.
    # Settings of the 'Game Over' string to show on the screen
    my_font = pygame.font.SysFont('times new roman', 90)
    game_over_surface = my_font.render(text, True, red)
    game_over_rect = game_over_surface.get_rect()
    game_over_rect.midtop = (size[0]/2, size[1]/4)

    # window를 검은색으로 칠하고 설정했던 글자를 window에 복사합니다.
    # Fill window as black and copy 'Game Over' strings to main window.
    window.fill(black)
    window.blit(game_over_surface, game_over_rect)

    # 'show_score' 함수를 부릅니다.
    # Call 'show_score' function.
    show_score(window, size, 0, green, 'times', 20)

    # 그려진 화면을 실제로 띄워줍니다.
    # Show drawn windows to screen
    pygame.display.flip()

    # 3초 기다린 후 게임을 종료합니다.
    # exit program after 3 seconds.
    time.sleep(2)
    pygame.quit()
    sys.exit()


def get_keyboard1(key, cur_dir):
    # WASD, 방향키를 입력 받으면 해당 방향으로 이동합니다.
    # 방향이 반대방향이면 무시합니다.
    # Chnage direction using WASD or arrow key
    # Ignore keyboard input if input key has opposite direction
    if direction1 != 'DOWN' and  key == ord('w'):
        return 'UP'
    if direction1 != 'UP' and key == ord('s'):
        return 'DOWN'
    if direction1 != 'RIGHT' and  key == ord('a'):
        return 'LEFT'
    if direction1 != 'LEFT' and  key == ord('d'):
        return 'RIGHT'
    # 모두 해당하지 않다면 원래 방향을 돌려줍니다.
    # Return current direction if none of keyboard input occured
    return cur_dir

def get_keyboard2(key, cur_dir):
    # WASD, 방향키를 입력 받으면 해당 방향으로 이동합니다.
    # 방향이 반대방향이면 무시합니다.
    # Chnage direction using WASD or arrow key
    # Ignore keyboard input if input key has opposite direction
    if direction2 != 'DOWN' and key == pygame.K_UP :
        return 'UP'
    if direction2 != 'UP' and key == pygame.K_DOWN :
        return 'DOWN'
    if direction2 != 'RIGHT' and key == pygame.K_LEFT :
        return 'LEFT'
    if direction2 != 'LEFT' and key == pygame.K_RIGHT :
        return 'RIGHT'
    # 모두 해당하지 않다면 원래 방향을 돌려줍니다.
    # Return current direction if none of keyboard input occured
    return cur_dir

def get_keyboard1_reverse(key, cur_dir):
    # WASD, 방향키를 입력 받으면 해당 방향으로 이동합니다.
    # 방향이 반대방향이면 무시합니다.
    # Chnage direction using WASD or arrow key
    # Ignore keyboard input if input key has opposite direction
    if direction1 != 'DOWN' and  key == ord('s'):
        return 'UP'
    if direction1 != 'UP' and key == ord('w'):
        return 'DOWN'
    if direction1 != 'RIGHT' and  key == ord('d'):
        return 'LEFT'
    if direction1 != 'LEFT' and  key == ord('a'):
        return 'RIGHT'
    # 모두 해당하지 않다면 원래 방향을 돌려줍니다.
    # Return current direction if none of keyboard input occured
    return cur_dir

def get_keyboard2_reverse(key, cur_dir):
    # WASD, 방향키를 입력 받으면 해당 방향으로 이동합니다.
    # 방향이 반대방향이면 무시합니다.
    # Chnage direction using WASD or arrow key
    # Ignore keyboard input if input key has opposite direction
    if direction2 != 'DOWN' and key == pygame.K_DOWN :
        return 'UP'
    if direction2 != 'UP' and key == pygame.K_UP :
        return 'DOWN'
    if direction2 != 'RIGHT' and key == pygame.K_RIGHT :
        return 'LEFT'
    if direction2 != 'LEFT' and key == pygame.K_LEFT :
        return 'RIGHT'
    # 모두 해당하지 않다면 원래 방향을 돌려줍니다.
    # Return current direction if none of keyboard input occured
    return cur_dir




def play_pvp():
    global direction1, direction2, score1, score2, food_spawn, food_pos
    main_window = Init(frame)
    frame_count = 0
    
    while True:
        frame_count+=1

        if frame_count%41==0:
            for i in range(48):
                obstacle_coords.append(allowed_coords.pop())
                
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.event.post(pygame.event.Event(pygame.QUIT))
                else:
                    direction1 = get_keyboard1(event.key, direction1)
                    direction2 = get_keyboard2(event.key, direction2)
        
        if frame_count % 2 == 0:
            # 이동 전 위치 저장
            old_snake_pos = list(snake_pos)
            old_snake2_pos = list(snake2_pos)
            
            # 새로운 머리 위치 계산
            new_snake_pos = list(snake_pos)
            new_snake2_pos = list(snake2_pos)
            
            if direction1 == 'UP':
                new_snake_pos[1] -= 10
            elif direction1 == 'DOWN':
                new_snake_pos[1] += 10
            elif direction1 == 'LEFT':
                new_snake_pos[0] -= 10
            elif direction1 == 'RIGHT':
                new_snake_pos[0] += 10
            
            if direction2 == 'UP':
                new_snake2_pos[1] -= 10
            elif direction2 == 'DOWN':
                new_snake2_pos[1] += 10
            elif direction2 == 'LEFT':
                new_snake2_pos[0] -= 10
            elif direction2 == 'RIGHT':
                new_snake2_pos[0] += 10
            
            # ===== 머리 충돌 체크 =====
            # 1. 같은 칸으로 이동 (무승부)
            if new_snake_pos == new_snake2_pos:
                game_over(main_window, frame, "draw")
            
            # 2. 위치 교환 (정면충돌 - 무승부)
            if new_snake_pos == old_snake2_pos and new_snake2_pos == old_snake_pos:
                game_over(main_window, frame, "draw")
            
            # 실제 위치 업데이트
            snake_pos[0] = new_snake_pos[0]
            snake_pos[1] = new_snake_pos[1]
            snake2_pos[0] = new_snake2_pos[0]
            snake2_pos[1] = new_snake2_pos[1]
            
            # 뱀 몸 업데이트
            snake_body.insert(0, list(snake_pos))
            if snake_pos[0] == food_pos[0] and snake_pos[1] == food_pos[1]:
                score1 += 1
                food_spawn = False
            else:
                snake_body.pop()
            
            snake2_body.insert(0, list(snake2_pos))
            if snake2_pos[0] == food_pos[0] and snake2_pos[1] == food_pos[1]:
                score2 += 1
                food_spawn = False
            else:
                snake2_body.pop()

        # 음식 생성
        if not food_spawn:
            food_pos = allowed_coords[random.randint(0,len(allowed_coords)-1)]
        food_spawn = True

        # 화면 그리기
        main_window.fill(nice)
        for pos in snake_body:
            if pos == snake_body[0]:
                pygame.draw.rect(main_window, red,
                            pygame.Rect(pos[0], pos[1], 10, 10))
            else:
                pygame.draw.rect(main_window, green,
                            pygame.Rect(pos[0], pos[1], 10, 10))
                
        for wall in obstacle_coords:
            pygame.draw.rect(main_window,black,pygame.Rect(wall[0],wall[1],10,10))
                
        for pos in snake2_body:
            if pos == snake2_body[0]:
                pygame.draw.rect(main_window, pygame.Color(116, 0, 255),
                            pygame.Rect(pos[0], pos[1], 10, 10))
            else:
                pygame.draw.rect(main_window, pygame.Color(255, 215, 0),
                            pygame.Rect(pos[0], pos[1], 10, 10))
        
        pygame.draw.rect(main_window, white,
                        pygame.Rect(food_pos[0], food_pos[1], 10, 10))

        # 충돌 체크
        # 벽 충돌
        if snake_pos[0] < 0 or snake_pos[0] > frame[0] - 10 or \
           snake_pos[1] < 0 or snake_pos[1] > frame[1] - 10:
            game_over(main_window, frame, "player2 win")
            
        if snake2_pos[0] < 0 or snake2_pos[0] > frame[0] - 10 or \
           snake2_pos[1] < 0 or snake2_pos[1] > frame[1] - 10:
            game_over(main_window, frame, "player1 win")

        if snake_pos in obstacle_coords:
            game_over(main_window,frame,"player2 win")

        if snake2_pos in obstacle_coords:
            game_over(main_window,frame,"player1 win")

        
        # 자기 몸 충돌
        if snake_pos in snake_body[1:]:
            game_over(main_window, frame, "player2 win")
            
        if snake2_pos in snake2_body[1:]:
            game_over(main_window, frame, "player1 win")
        
        # 상대 몸 충돌
        if snake_pos in snake2_body:
            game_over(main_window, frame, "player2 win")
            
        if snake2_pos in snake_body:
            game_over(main_window, frame, "player1 win")

        show_score(main_window, frame, 1, white, 'consolas', 20)
        pygame.display.update()
        fps_controller.tick(fps)


