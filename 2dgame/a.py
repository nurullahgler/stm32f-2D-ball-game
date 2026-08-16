import serial
import serial.tools.list_ports
import pygame
import threading
import math

BAUDRATE = 9600

WIDTH = 1000
HEIGHT = 600
FPS = 60

ADC_MIN = 0
ADC_MAX = 4095

PADDLE_WIDTH = 18
PADDLE_HEIGHT = 110
PADDLE_MARGIN = 30

BALL_SIZE = 16
BALL_SPEED_X = 6
BALL_SPEED_Y = 4

MAX_PADDLE_SPEED = 14

PHI = (1 + math.sqrt(5)) / 2
SMOOTH_GAIN = 1 / (PHI ** 3)

HEADER = 0xAA

player1_adc = 2048
player2_adc = 2048

serial_running = True


def find_serial_port():
    ports = list(serial.tools.list_ports.comports())

    if not ports:
        print("No serial port found.")
        return None

    print("Available serial ports:")

    for port in ports:
        print(f"  {port.device} - {port.description}")

    selected_port = ports[0].device

    print(f"\nUsing serial port: {selected_port}")

    return selected_port


def serial_reader():
    global player1_adc, player2_adc
    global serial_running

    serial_port = find_serial_port()

    if serial_port is None:
        serial_running = False
        return

    try:
        ser = serial.Serial(
            serial_port,
            BAUDRATE,
            timeout=0.1
        )

        print(f"UART connected: {serial_port} @ {BAUDRATE}")

    except Exception as e:
        print("Could not open UART:")
        print(e)
        serial_running = False
        return

    buffer = bytearray()

    while serial_running:
        data = ser.read(64)

        if data:
            buffer.extend(data)

        while True:
            try:
                index = buffer.index(HEADER)
            except ValueError:
                buffer.clear()
                break

            if index > 0:
                del buffer[:index]

            if len(buffer) < 5:
                break

            p1_lsb = buffer[1]
            p1_msb = buffer[2]

            p2_lsb = buffer[3]
            p2_msb = buffer[4]

            p1 = p1_lsb | (p1_msb << 8)
            p2 = p2_lsb | (p2_msb << 8)

            p1 = max(0, min(4095, p1))
            p2 = max(0, min(4095, p2))

            player1_adc = p1
            player2_adc = p2

            del buffer[:5]

    ser.close()


def adc_to_screen_y(adc):
    adc = max(ADC_MIN, min(ADC_MAX, adc))

    normalized = adc / ADC_MAX

    return HEIGHT - normalized * HEIGHT


def move_paddle(current_y, target_y, dt):
    error = target_y - current_y

    if abs(error) < 1:
        return current_y

    speed = abs(error) * SMOOTH_GAIN

    speed = max(speed, 1.5)
    speed = min(speed, MAX_PADDLE_SPEED)

    if error > 0:
        current_y += speed
    else:
        current_y -= speed

    half = PADDLE_HEIGHT / 2

    current_y = max(
        half,
        min(HEIGHT - half, current_y)
    )

    return current_y


pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("UART Joystick Pong")

clock = pygame.time.Clock()

font = pygame.font.SysFont(None, 28)

paddle1_y = HEIGHT / 2
paddle2_y = HEIGHT / 2

ball_x = WIDTH / 2
ball_y = HEIGHT / 2

ball_vx = BALL_SPEED_X
ball_vy = BALL_SPEED_Y

score1 = 0
score2 = 0

uart_thread = threading.Thread(
    target=serial_reader,
    daemon=True
)

uart_thread.start()

running = True

while running:

    dt = clock.tick(FPS) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    target1_y = adc_to_screen_y(player1_adc)
    target2_y = adc_to_screen_y(player2_adc)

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

    ball_x += ball_vx
    ball_y += ball_vy

    if ball_y - BALL_SIZE / 2 <= 0:
        ball_y = BALL_SIZE / 2
        ball_vy *= -1

    if ball_y + BALL_SIZE / 2 >= HEIGHT:
        ball_y = HEIGHT - BALL_SIZE / 2
        ball_vy *= -1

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

    if ball_rect.colliderect(paddle1_rect) and ball_vx < 0:

        ball_x = paddle1_rect.right + BALL_SIZE / 2
        ball_vx *= -1

        offset = (
            ball_y - paddle1_y
        ) / (PADDLE_HEIGHT / 2)

        ball_vy = offset * 6

    if ball_rect.colliderect(paddle2_rect) and ball_vx > 0:

        ball_x = paddle2_rect.left - BALL_SIZE / 2
        ball_vx *= -1

        offset = (
            ball_y - paddle2_y
        ) / (PADDLE_HEIGHT / 2)

        ball_vy = offset * 6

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

    screen.fill((15, 15, 20))

    for y in range(0, HEIGHT, 30):
        pygame.draw.rect(
            screen,
            (60, 60, 70),
            (WIDTH // 2 - 2, y, 4, 15)
        )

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

    pygame.draw.rect(
        screen,
        (255, 255, 255),
        ball_rect
    )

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

    debug = font.render(
        f"P1: {player1_adc}    P2: {player2_adc}",
        True,
        (130, 130, 130)
    )

    screen.blit(debug, (20, 20))

    pygame.display.flip()

serial_running = False

pygame.quit()
