from machine import Pin, PWM, ADC, I2C
import time
import rp2
from array import array

FREQ          = (100, 1000, 10000)          # Hz
DUTY_CYCLE    = (0, 25.0, 50.0, 75.0, 100.0)        # Hz
UPDATE_MS     = 250          # taxa de atualização display/medição (ms)

SAMPLE_RATE   = 1_000_000    # amostragem do sinal (Hz)
WINDOW_MS     = 3            # janela de captura (~3 ms)
EMA_ALPHA     = 0.25         # suavização do PROBE (0..1)

DEBOUNCE_MS   = 180  

duty_mode = True

btnA = Pin(5, Pin.IN, Pin.PULL_UP)
btnB = Pin(6, Pin.IN, Pin.PULL_UP)
LEDG = Pin(11, Pin.OUT)
LEDB = Pin(12, Pin.OUT)
pwm = PWM(Pin(13))
pwm.freq(100)
pwm.duty_u16(32000)
i = 0
j = 0
lastA = btnA.value()
lastB = btnB.value()
lastA_ts = time.ticks_ms()
lastB_ts = time.ticks_ms()
LEDG.value(0)
LEDB.value(0)

# ===================== Laço principal =================
while True:
    now = time.ticks_ms()
    a = btnA.value()
    if a == 0 and lastA == 1 and time.ticks_diff(now, lastA_ts) > DEBOUNCE_MS:
        if duty_mode:
            j += 1
            pwm.duty_u16(int(65535 * (DUTY_CYCLE[j%5]/100.0)))
        else:
            i += 1
            pwm.freq(FREQ[i%3])
        lastA_ts = time.ticks_ms()
    b = btnB.value()
    if b == 0 and lastB == 1 and time.ticks_diff(now, lastB_ts) > DEBOUNCE_MS:
        duty_mode = not duty_mode
        lastB_ts = time.ticks_ms()
    lastA = a
    lastB = b

    time.sleep_ms(2)