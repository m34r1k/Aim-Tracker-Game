#필요한 기능
#마우스포인터 따라다니는 에임
#좌클릭 시 마우스포인터와 과녁이 충돌했는지 감지하기
#제한기간 안에 몇개의 과녁을 맞혔는가 
#과녁은 마우스포인터와 충돌했고 클릭이 되었을 때 없어져야 한다.
#과녁은 랜덤한 위치에 생성되어야 한다.
import pygame
import random
import time
import os

pygame.init()
screen_width = 800
screen_height = 600

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Aim Tracker Game")

#FPS 조절용 (Clock)
clock = pygame.time.Clock()

#이미지 불러오기
current_path = os.path.dirname(__file__) # 현재 파일의 위치 반환
image_path = os.path.join(current_path, "images") # images 폴더 위치 반환

#색상 정의
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GRAY = (100, 100, 100)
LIGHT_BLUE = (173, 216, 230)

#폰트
button_font = pygame.font.SysFont("malgungothic", 40)
font = pygame.font.SysFont("malgungothic", 32)
title_font = pygame.font.SysFont("malgungothic", 48, bold=True)
countdown_font = pygame.font.SysFont("malgungothic", 150, bold=True)
ranking_font = pygame.font.SysFont("malgungothic", 40, bold=True)

#게임상태 초기화 함수
def user_game_reset(): #유저네임을 포함한 게임데이터 초기화
    global score, start_time, gameover, username
    score = 0 #점수 초기화
    start_time = pygame.time.get_ticks() #시작 시간 업데이트
    gameover = False #게임오버 여부 고치기
    username = "" #유저네임 초기화
    pygame.mouse.set_visible(False) #마우스포인터 없애기
    
def game_reset():#유저네임을 비포함한 게임데이터 초기화
    global score, start_time, gameover
    score = 0
    start_time = pygame.time.get_ticks()
    gameover = False
    pygame.mouse.set_visible(False)

#점수 저장 함수
def save_score(name, score_val):
    """
    기존 점수 파일을 읽어서, 
    1. 유저가 없으면 새로 저장하고
    2. 유저가 있으면 더 높은 점수일 때만 업데이트하여
    파일을 새로 씁니다.
    """
    scores_dict = {}

    # 1. 기존 파일의 내용을 모두 읽어와 딕셔너리에 저장
    try:
        with open("score.txt", "r", encoding="utf-8") as f:
            for line in f:
                try:
                    line = line.strip()
                    if not line: continue # 빈 줄은 무시
                    
                    saved_name, saved_score = line.split(',')
                    scores_dict[saved_name] = int(saved_score)
                except ValueError:
                    continue # 형식이 잘못된 줄 무시
    except FileNotFoundError:
        pass # 파일이 아직 없으면 그냥 넘어감 (빈 딕셔너리 상태)

    # 2. 현재 게임 결과와 비교하여 데이터 업데이트
    if name in scores_dict:
        # 이미 기록이 있는 경우: 새 점수가 더 높을 때만 교체
        if score_val > scores_dict[name]:
            scores_dict[name] = score_val
            print(f"{name}님의 최고 기록 갱신! ({score_val}점)")
    else:
        # 기록이 없는 경우: 새로 추가
        scores_dict[name] = score_val

    # 3. 업데이트된 딕셔너리 내용을 파일에 다시 쓰기 (덮어쓰기 모드 'w')
    try:
        with open("score.txt", "w", encoding="utf-8") as f:
            for n, s in scores_dict.items():
                f.write(f"{n},{s}\n")
    except Exception as e:
        print(f"점수 저장 중 오류 발생: {e}")
        
#랭킹 로드 함수
def load_score(): #스코어 로딩하기
    score_list = []
    try:
        with open("score.txt", "r", encoding="utf-8") as f: #읽기 모드
            for line in f:
                try:
                    name, score_str = line.strip().split(",") #","를 기준으로 문자열 나누기
                    score_list.append({"name":name, "score":int(score_str)})
                except ValueError: #ValueError가 났어도 넘어가기
                    continue
    except FileNotFoundError: #FileNotFoundError 났을 시 빈 리스트 리턴
        return []
    return sorted(score_list, key=lambda x: x['score'], reverse=True)
    
#게임 변수 설정 #위에 설명 있음
score = 0 
username = ""
game_time_lim = 30
start_time = 0
countdown_start_time = 3

#버튼들의 rect 설정
start_button_rect = pygame.Rect(screen_width//2 - 100, screen_height//2, 200, 50)
restart_button_rect = pygame.Rect(screen_width//2 - 100, screen_height//2 + 60, 200, 50)
input_box_rect = pygame.Rect(screen_width//2 - 150, screen_height//2 - 25, 300, 50)
home_button_rect = pygame.Rect(screen_width//2-100, screen_height//2 + 140, 200, 50)
ranking_button_rect = pygame.Rect(screen_width//2 - 100, screen_height//2 + 70, 200, 50)

#랭킹 팝업 (80% 크기)
popup_width = int(screen_width * 0.8)
popup_height = int(screen_height * 0.8)
popup_x = (screen_width - popup_width)//2
popup_y = (screen_height - popup_height)//2
popup_rect = pygame.Rect(popup_x, popup_y, popup_width, popup_height)

#팝업 닫기 버튼 (팝업 우측 상단) x좌표: 팝업의 오른쪽 위 x좌표에서 10만큼의 여백을 두고 rect만들기, y도 비슷하게 10의 여백 남기고 만들기
close_button_rect = pygame.Rect(popup_x + popup_width-60, popup_y + 10, 50, 40)

#타겟 관련 변수 설정
targets = []
max_targets = 3
spawn_interval = 1.0
last_spawn_time = pygame.time.get_ticks()

#타겟 설정 함수
target_radius = 20 #타겟의 반지름
def create_new_target():
    #x, y 좌표의 랜덤위치
    x = random.randint(target_radius, screen_width - target_radius)
    y = random.randint(target_radius + 50, screen_height - target_radius)
    #rect 객체 만들기 (충돌 감지용)
    rect = pygame.Rect(x - target_radius, y - target_radius, target_radius * 2, target_radius * 2)
    return {"x":x,"y":y,"rect":rect}

#첫번째 타겟 생성
target = create_new_target()

#조준점 이미지 불러오기
crosshair_img = pygame.image.load(os.path.join(image_path, "aim.png"))
crosshair_img = pygame.transform.scale(crosshair_img, (32, 32))
pygame.mouse.set_visible(False) #마우스포인터 없애기

#x버튼 이미지 불러오기
close_button_img = pygame.image.load(os.path.join(image_path, "x_button-Photoroom.png"))
close_button_img = pygame.transform.scale(close_button_img, (64, 40))

user_game_reset() #유저네임을 포함한 게임 변수 리셋
running = True
game_state = "waiting" # "waiting", "game_over", "playing", "countdown", "inputting", "ranking"

while running:
    current_time = pygame.time.get_ticks() #현재 시간 업데이트
    for event in pygame.event.get():
        if event.type == pygame.QUIT: #만약 X버튼이 눌렸다면 게임 끝내기
            running = False
            
        if game_state == "inputting": #유저네임 넣는 때
            # 키보드 입력 관련 코드
            if event.type == pygame.KEYDOWN:
                # 백스페이스가 우선이어야 함.
                if event.key == pygame.K_BACKSPACE:
                    username = username[0:-1]
                #엔터가 눌렸다면:
                elif event.key == pygame.K_KP_ENTER or event.key == pygame.K_RETURN:
                    #만약 유저네임의 길이가 0자보다 길고 10자보다 적다면 게임 시작 (카운트다운)
                    if len(username) > 0:
                        game_state = "countdown"
                        countdown_start_time = current_time #카운트다운 시작 시간 업데이트
                else:
                    if len(username) < 10:
                        username += event.unicode #유저네임 저장
                    
        #만약 마우스버튼이 클릭되었다면
        if event.type == pygame.MOUSEBUTTONDOWN:
            if game_state == "waiting": #대기화면에서
                if start_button_rect.collidepoint(event.pos): #시작버튼 눌리면
                    game_state = "inputting" #유저네임 넣는 창으로 가기
                elif ranking_button_rect.collidepoint(event.pos):
                    game_state = "ranking"
            elif game_state == "ranking":
                if close_button_rect.collidepoint(event.pos):
                    game_state = "waiting"
            elif game_state == "playing": #게임중일때
                #타겟이 클릭되면 타겟 없애고 다시 만들기
                for target in targets:
                    if target["rect"].collidepoint(event.pos):
                        score += 1
                        targets.remove(target)
                        targets.append(create_new_target())

            elif game_state == "game_over": #만약 게임이 끝났다면
                if restart_button_rect.collidepoint(event.pos): #다시 시작 버튼이 눌렸다면
                    game_reset() #유저네임은 그대로!
                    game_state = "countdown" #다시 카운트다운 시작
                    countdown_start_time = current_time
                if home_button_rect.collidepoint(event.pos): #대기화면으로 가는 버튼 클릭시
                    user_game_reset() #모든 데이터 없애기
                    game_state = "waiting"
                
    screen.fill(BLACK) #배경을 깔고 시작
    
    if game_state == "waiting" or game_state == "ranking":
        #대기화면 디자인
        title_text = title_font.render("Aim Trainer", True, WHITE)
        title_text_rect = title_text.get_rect(center = (screen_width // 2, screen_height //2 - 100))
        screen.blit(title_text, title_text_rect)
        pygame.mouse.set_visible(True)
        
        #시작 버튼 그리기
        pygame.draw.rect(screen, GRAY, start_button_rect)
        start_text = button_font.render("Start", True, WHITE)
        start_text_rect = start_text.get_rect(center = start_button_rect.center)
        screen.blit(start_text, start_text_rect)
        
        #랭킹 버튼 그리기
        pygame.draw.rect(screen, GRAY, ranking_button_rect)
        ranking_text = button_font.render("Rank", True, WHITE)
        ranking_text_rect = ranking_text.get_rect(center = ranking_button_rect.center)
        screen.blit(ranking_text, ranking_text_rect)
    
        if game_state == "ranking":
            overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            
            pygame.draw.rect(screen, WHITE, popup_rect, border_radius=10)
            
            screen.blit(close_button_img, close_button_rect)
            # pygame.draw.rect(screen, RED, close_button_rect)
            # close_text = button_font.render("X", True, WHITE)
            # close_text_rect = close_text.get_rect(center = close_button_rect.center)
            # screen.blit(close_text, close_text_rect)
            
            rank_text = ranking_font.render("Ranking", True, BLACK) #랭킹 텍스트
            rank_text_rect = rank_text.get_rect(center = (popup_x + popup_width//2, popup_y + 30)) #랭킹텍스트 rect
            screen.blit(rank_text, rank_text_rect)

            sorted_score = load_score()
            if not sorted_score:
                #아직 스코어 없음
                no_score_text = font.render("No Score Yet!", True, BLACK)
                no_score_rect = no_score_text.get_rect(center = popup_rect.center)
                screen.blit(no_score_text, no_score_rect)
            else:
                y_offset = popup_rect.y + 100
                for idx, score_dict in enumerate(sorted_score[:5]):
                    rank_entry_text = f"{idx + 1}. {score_dict["name"]} : {score_dict["score"]}"
                    score_surf = font.render(rank_entry_text, True, BLACK)
                    score_rect = score_surf.get_rect(centerx = popup_rect.centerx, y = y_offset)
                    screen.blit(score_surf, score_rect)
                    y_offset += 40
                
    #유저네임 넣는 화면 디자인
    elif game_state == "inputting":
        prompt_text = font.render("Enter your name", True, WHITE)
        prompt_text_rect = prompt_text.get_rect(center = (screen_width//2, screen_height//2 - 100))
        screen.blit(prompt_text, prompt_text_rect)
        
        pygame.draw.rect(screen, LIGHT_BLUE, input_box_rect)
        
        #유저네임 띄우기
        input_text_surface = font.render(username, True, BLACK)
        input_text_rect = input_text_surface.get_rect(center = input_box_rect.center)
        screen.blit(input_text_surface, input_text_rect)

    #게임이 시작하면
    elif game_state == "countdown":
        elapsed_time = (current_time - countdown_start_time) // 1000 #게임 시간은 전체 시간에서 카운트다운한 시간을 뺀 것!
        countdown_num = 0
        if elapsed_time <1:
            countdown_num = 3
        elif elapsed_time <2:
            countdown_num = 2
        elif elapsed_time <3:
            countdown_num = 1
        elif elapsed_time < 4:
            countdown_text = countdown_font.render("Start!", True, RED) #시작!
            countdown_text_rect = countdown_text.get_rect(center = (screen_width // 2, screen_height // 2))
            screen.blit(countdown_text, countdown_text_rect)
        else:
            game_reset()
            game_state = "playing"
        
        #만약 카운트다운이 끝나지 않았다면
        if countdown_num > 0:
            countdown_text = countdown_font.render(str(countdown_num), True, RED)
            countdown_text_rect = countdown_text.get_rect(center = (screen_width // 2, screen_height // 2))
            screen.blit(countdown_text, countdown_text_rect)
        
    #게임을 하는 중일때
    elif game_state == "playing":
        elapsed_time = (current_time - start_time) // 1000
        remaining_time = game_time_lim - elapsed_time
        
        if current_time - last_spawn_time >= spawn_interval and max_targets > len(targets):  #만약 스폰 딜레이 시간이 지나고 타겟의 개수가 더 적다면 타겟 새로 만들기
            targets.append(create_new_target())
            last_spawn_time = current_time
        if remaining_time <= 0: # 시간이 다 돼면 게임오버라고 띄우고 게임 멈추기 (끝내기 X)
            # for i in sorted_score:
            #     if username == i["name"]:
            #         if user_score > i["score"]:
            #             i["score"] = user_score
            save_score(username, score) #저장
            game_state = "game_over"
            remaining_time = 0
            pygame.mouse.set_visible(True)
            
        #플레이 창에 있는 글자들 띄우기
        remaining_text = font.render(f"남은 시간:{remaining_time}", True, WHITE)
        screen.blit(remaining_text, (10, 10))

        #점수 띄우기
        score_text = font.render(f"점수:{score}", True, WHITE)
        screen.blit(score_text, (screen_width - score_text.get_width() - 10, 10))
    
        #타겟 그리기
        for target in targets:
            pygame.draw.circle(screen, RED, (target["x"], target["y"]), target_radius)
        
        mouse_x, mouse_y = pygame.mouse.get_pos()
        screen.blit(crosshair_img, (mouse_x - crosshair_img.get_width()//2, mouse_y - crosshair_img.get_height()//2))
        
    # 게임 오버 화면
    elif game_state == "game_over":
        gameover_text = font.render ("게임오버!", True, RED)
        text_rect = gameover_text.get_rect(center = (screen_width / 2, screen_height/2 - 50))
        screen.blit(gameover_text, text_rect)
        
        #최종 점수
        final_score_text = font.render (f"Final Score:{score}", True, RED)
        final_score_rect = final_score_text.get_rect(center = (screen_width / 2, screen_height/2))
        screen.blit(final_score_text, final_score_rect)
        
        #다시 시작 버튼 바탕
        restart_button_rect = pygame.Rect(screen_width // 2 - 100, screen_height // 2 + 60, 200, 50)
        pygame.draw.rect(screen, GRAY, restart_button_rect)
        
        #다시 시작 버튼 글자
        restart_text = button_font.render("Restart", True, WHITE)
        restart_text_rect = restart_text.get_rect(center = restart_button_rect.center)
        screen.blit(restart_text, restart_text_rect)
        
        #플레이어 이름
        user_text = font.render(f"플레이어:{username}", True, WHITE)
        user_rect = user_text.get_rect(center = (screen_width // 2, screen_height//2 - 150))
        screen.blit(user_text, user_rect)
        
        #홈버튼 텍스트
        home_text = button_font.render("Home", True, WHITE)
        home_rect = home_text.get_rect(center = home_button_rect.center)
        pygame.draw.rect(screen, GRAY, home_button_rect)
        screen.blit(home_text, home_rect)
        
    pygame.display.update()
    clock.tick(60)
pygame.quit()