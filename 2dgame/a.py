import serial
import pygame
import threading
import time
import math

# ============================================================
# AYARLAR
# ============================================================

SERIAL_PORT = "/dev/ttyUSB0"
BAUDRATE = 9600

# Ekran
WIDTH = 1000
HEIGHT = 600
FPS = 60

# Joystick
ADC_MIN = 0
ADC_MAX = 4095

# Paddle
PADDLE_WIDTH = 18
PADDLE_HEIGHT = 110
PADDLE_MARGIN = 30

# Top
BALL_SIZE = 16
BALL_SPEED_X = 6
BALL_SPEED_Y = 4

# Paddle hareketi
MAX_PADDLE_SPEED = 14

# "Minik altın oran dokunuşu"
PHI = (1 + math.sqrt(5)) / 2
SMOOTH_GAIN = 1 / (PHI ** 3)   # yaklaşık 0.236

# Paket başlangıç byte'ı
HEADER = 0xAA


# ============================================================
# GLOBAL JOYSTICK DEĞERLERİ
# ============================================================

player1_adc = 2048
player2_adc = 2048

serial_running = True


# ============================================================
# UART OKUYUCU
# ============================================================

def serial_reader():
    global player1_adc, player2_adc
    global serial_running

    try:
        ser = serial.Serial(
            SERIAL_PORT,
            BAUDRATE,
            timeout=0.1
        )

        print(f"UART bağlandı: {SERIAL_PORT} @ {BAUDRATE}")

    except Exception as e:
        print("UART açılamadı:")
        print(e)
        serial_running = False
        return

    buffer = bytearray()

    while serial_running:

        data = ser.read(64)

        if data:
            buffer.extend(data)

        # Paket:
        #
        # AA
        # P1 LSB
        # P1 MSB
        # P2 LSB
        # P2 MSB

        while True:

            # Header bul
            try:
                index = buffer.index(HEADER)
            except ValueError:
                # Header yoksa eski verileri temizle
                buffer.clear()
                break

            # Header'dan önceki gereksiz byte'ları at
            if index > 0:
                del buffer[:index]

            # Henüz tam paket gelmediyse bekle
            if len(buffer) < 5:
                break

            # Paket hazır
            p1_lsb = buffer[1]
            p1_msb = buffer[2]

            p2_lsb = buffer[3]
            p2_msb = buffer[4]

            # 2 byte -> 12 bit ADC
            p1 = p1_lsb | (p1_msb << 8)
            p2 = p2_lsb | (p2_msb << 8)

            # Güvenlik için 0-4095 arasında tut
            p1 = max(0, min(4095, p1))
            p2 = max(0, min(4095, p2))

            player1_adc = p1
            player2_adc = p2

            # Paketi tüket
            del buffer[:5]

    ser.close()


# ============================================================
# ADC -> EKRAN KOORDİNATI
# ============================================================

def adc_to_screen_y(adc):
    """
    ADC:
        0    = ekranın altı
        4095 = ekranın üstü

    Pygame:
        0    = ekranın üstü
        HEIGHT = ekranın altı

    Bu yüzden ters çeviriyoruz.
    """

    adc = max(ADC_MIN, min(ADC_MAX, adc))

    normalized = adc / ADC_MAX

    return HEIGHT - normalized * HEIGHT


# ============================================================
# PADDLE HAREKETİ
# ============================================================

def move_paddle(current_y, target_y, dt):
    """
    Paddle hedefe olan mesafe büyüdükçe hızlı,
    küçüldükçe yavaş hareket eder.

    Ayrıca küçük bir smoothing uygulanır.
    """

    error = target_y - current_y

    # Çok küçük farkları yok say
    if abs(error) < 1:
        return current_y

    # Mesafeye bağlı hız
    speed = abs(error) * SMOOTH_GAIN

    # Minimum hareket
    speed = max(speed, 1.5)

    # Maximum hareket
    speed = min(speed, MAX_PADDLE_SPEED)

    if error > 0:
        current_y += speed
    else:
        current_y -= speed

    # Paddle'ın ekran dışına çıkmasını engelle
    half = PADDLE_HEIGHT / 2

    current_y = max(
        half,
        min(HEIGHT - half, current_y)
    )

    return current_y


# ============================================================
# OYUNU BAŞLAT
# ============================================================

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("UART Joystick Pong")

clock = pygame.time.Clock()

font = pygame.font.SysFont(None, 28)


# ============================================================
# BAŞLANGIÇ KONUMU
# ============================================================

paddle1_y = HEIGHT / 2
paddle2_y = HEIGHT / 2

ball_x = WIDTH / 2
ball_y = HEIGHT / 2

ball_vx = BALL_SPEED_X
ball_vy = BALL_SPEED_Y

score1 = 0
score2 = 0


# ============================================================
# UART THREAD
# ============================================================

uart_thread = threading.Thread(
    target=serial_reader,
    daemon=True
)

uart_thread.start()


# ============================================================
# ANA OYUN DÖNGÜSÜ
# ============================================================

running = True

while running:

    dt = clock.tick(FPS) / 1000.0

    # --------------------------------------------------------
    # EVENT
    # --------------------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False


    # --------------------------------------------------------
    # JOYSTICK HEDEFLERİ
    # --------------------------------------------------------

    target1_y = adc_to_screen_y(player1_adc)
    target2_y = adc_to_screen_y(player2_adc)

    # Paddle'ları joystick hedeflerine götür
    paddle1_y = move_paddle(
        paddle1_y,
        target1_y,
        dt
    )

    paddle2_y = move_paddle(
        paddle2_y,
        target2_y,
        dt
    )


    # --------------------------------------------------------
    # TOP HAREKETİ
    # --------------------------------------------------------

    ball_x += ball_vx
    ball_y += ball_vy


    # --------------------------------------------------------
    # ÜST / ALT DUVAR
    # --------------------------------------------------------

    if ball_y - BALL_SIZE / 2 <= 0:

        ball_y = BALL_SIZE / 2
        ball_vy *= -1


    if ball_y + BALL_SIZE / 2 >= HEIGHT:

        ball_y = HEIGHT - BALL_SIZE / 2
        ball_vy *= -1


    # --------------------------------------------------------
    # PADDLE RECT'LERİ
    # --------------------------------------------------------

    paddle1_rect = pygame.Rect(
        PADDLE_MARGIN,
        int(paddle1_y - PADDLE_HEIGHT / 2),
        PADDLE_WIDTH,
        PADDLE_HEIGHT
    )

    paddle2_rect = pygame.Rect(
        WIDTH - PADDLE_MARGIN - PADDLE_WIDTH,
        int(paddle2_y - PADDLE_HEIGHT / 2),
        PADDLE_WIDTH,
        PADDLE_HEIGHT
    )

    ball_rect = pygame.Rect(
        int(ball_x - BALL_SIZE / 2),
        int(ball_y - BALL_SIZE / 2),
        BALL_SIZE,
        BALL_SIZE
    )


    # --------------------------------------------------------
    # PADDLE 1 ÇARPIŞMA
    # --------------------------------------------------------

    if ball_rect.colliderect(paddle1_rect) and ball_vx < 0:

        ball_x = paddle1_rect.right + BALL_SIZE / 2

        ball_vx *= -1

        # Topa paddle'ın vurduğu yere göre açı ver
        offset = (
            ball_y - paddle1_y
        ) / (PADDLE_HEIGHT / 2)

        ball_vy = offset * 6


    # --------------------------------------------------------
    # PADDLE 2 ÇARPIŞMA
    # --------------------------------------------------------

    if ball_rect.colliderect(paddle2_rect) and ball_vx > 0:

        ball_x = paddle2_rect.left - BALL_SIZE / 2

        ball_vx *= -1

        offset = (
            ball_y - paddle2_y
        ) / (PADDLE_HEIGHT / 2)

        ball_vy = offset * 6


    # --------------------------------------------------------
    # SKOR
    # --------------------------------------------------------

    if ball_x < 0:

        score2 += 1

        ball_x = WIDTH / 2
        ball_y = HEIGHT / 2

        ball_vx = BALL_SPEED_X
        ball_vy = BALL_SPEED_Y


    if ball_x > WIDTH:

        score1 += 1

        ball_x = WIDTH / 2
        ball_y = HEIGHT / 2

        ball_vx = -BALL_SPEED_X
        ball_vy = BALL_SPEED_Y


    # ========================================================
    # ÇİZİM
    # ========================================================

    screen.fill((15, 15, 20))


    # Orta çizgi
    for y in range(0, HEIGHT, 30):
        pygame.draw.rect(
            screen,
            (60, 60, 70),
            (WIDTH // 2 - 2, y, 4, 15)
        )


    # Paddle'lar
    pygame.draw.rect(
        screen,
        (80, 220, 255),
        paddle1_rect
    )

    pygame.draw.rect(
        screen,
        (255, 100, 120),
        paddle2_rect
    )


    # Top
    pygame.draw.rect(
        screen,
        (255, 255, 255),
        ball_rect
    )


    # Skor
    score_text = font.render(
        f"{score1}        {score2}",
        True,
        (220, 220, 220)
    )

    screen.blit(
        score_text,
        (
            WIDTH // 2 - score_text.get_width() // 2,
            20
        )
    )


    # Debug ADC
    debug = font.render(
        f"P1: {player1_adc}    P2: {player2_adc}",
        True,
        (130, 130, 130)
    )

    screen.blit(debug, (20, 20))


    pygame.display.flip()


# ============================================================
# KAPAT
# ============================================================

serial_running = False

pygame.quit()

