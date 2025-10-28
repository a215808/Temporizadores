from machine import Pin, I2C, Timer
import time

# ===================== Parâmetros =====================
UPDATE_MS     = 250          # taxa de atualização display/medição (ms)
DEBOUNCE_MS   = 180          # debounce para o botão

# ===================== Botões =========================
btnA = Pin(5, Pin.IN, Pin.PULL_UP)
btnB = Pin(6, Pin.IN, Pin.PULL_UP)
btnC = Pin(10, Pin.IN, Pin.PULL_UP)
LEDR = Pin(13, Pin.OUT)
LEDG = Pin(11, Pin.OUT)
LEDB = Pin(12, Pin.OUT)
LED_atual = 13
estado_led = True
last_estado_led = False
color = 11


lastC = btnC.value()
lastB = btnB.value()
lastA = btnA.value()
lastC_ts = time.ticks_ms()
lastB_ts = lastC_ts
lastA_ts = lastC_ts

# ===================== OLED I2C1 (GPIO2=SDA, GPIO3=SCL)
use_oled = False
oled = None
width, height = 128, 64


def try_init_oled():
    global use_oled, oled, width, height
    try:
        i2c = I2C(1, scl=Pin(3), sda=Pin(2), freq=400000)  # BitDogLab v7
        try:
            import ssd1306
            oled = ssd1306.SSD1306_I2C(128, 64, i2c, addr=0x3C)
            width, height = 128, 64
            use_oled = True
            return
        except:
            pass
        try:
            import sh1107
            oled = sh1107.SH1107_I2C(128, 128, i2c, addr=0x3C)
            width, height = 128, 128
            use_oled = True
            return
        except:
            pass
    except:
        pass

try_init_oled()

def oled_show(delay, note_txt=""):
    if not use_oled:
        return
    try:
        oled.fill(0)
        oled.text("Delay [ms]: {:>6} Hz".format(int(delay)), 0, 32)
        if note_txt:
            y = 56 if height == 64 else 80
            oled.text(note_txt, 0, y)
    except:
        pass


def callback_timer(t):
    global estado_led
    estado_led = not estado_led


timer = Timer()
timer.init(period=1000, mode=Timer.PERIODIC, callback=callback_timer)

# ===================== Laço principal =================
while True:
    # ---- Leitura do botão C (HOLD toggle) com debounce ----
    oled_show(1.0)
    now = time.ticks_ms()
    c = btnC.value()
    if lastC == 1 and c == 0 and time.ticks_diff(now, lastC_ts) > DEBOUNCE_MS:
        color = 11
        lastC_ts = time.ticks_ms()
    lastC = c
    b = btnB.value()
    if lastB == 1 and b == 0 and time.ticks_diff(now, lastB_ts) > DEBOUNCE_MS:
        color = 12
        lastB_ts = time.ticks_ms()
    lastB = b
    a = btnA.value()
    if lastA == 1 and a == 0 and time.ticks_diff(now, lastA_ts) > DEBOUNCE_MS:
        color = 13
        lastA_ts = time.ticks_ms()
    lastA = a
    if color == 11:
        LEDG.value(estado_led)
        LEDB.value(0)
        LEDR.value(0)
    elif color == 12:
        LEDB.value(estado_led)
        LEDG.value(0)
        LEDR.value(0)
    else:
        LEDR.value(estado_led)
        LEDG.value(0)
        LEDB.value(0)

    time.sleep_ms(2)