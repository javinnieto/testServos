import time
import sys
import Adafruit_PCA9685

# --- CONFIGURACIÓN SEGÚN SERVOS.MD ---
SERVO_SPECS = {
    'REV411097': {
        'pwm_min': 500, 'pwm_max': 2500, 
        'delay': 0.20, 
        'max_speed': 350  # 170ms/60° -> ~352°/s
    },
    'HS805BB': {
        'pwm_min': 900, 'pwm_max': 2100, 
        'delay': 0.25, 
        'max_speed': 310  # 190ms/60° -> ~315°/s
    },
    'S0009M': {
        'pwm_min': 500, 'pwm_max': 2500, 
        'delay': 0.30, 
        'max_speed': 450  # 120ms/60° -> ~500°/s
    }
}

SERVO_MAP = {
    # PIN 5 - BOCA: 40=abierta, 90=cerrada. Sin centro modificado (usa límite superior)
    5:  {'name': 'boca',             'model': 'REV411097', 'range': [40, 90],   'center': 90},

    # PIN 6 - OJO 1: 40=mirar su derecha, 120=mirar izquierda. Centro: 80
    6:  {'name': 'ojo_izq_horizontal','model': 'S0009M',   'range': [40, 120],  'center': 80},

    # PIN 7 - OJO 2: 70=arriba, 90=abajo. Centro: 80
    7:  {'name': 'ojo_der_horizontal','model': 'S0009M',   'range': [70, 90],   'center': 80},

    # PIN 8 - OJO 3 (párpado superior): 40=abierto, 85=cerrado. Sin centro modificado
    8:  {'name': 'parpado_superior',  'model': 'S0009M',   'range': [40, 85],   'center': 40},

    # PIN 9 - OJO 4 (párpado inferior): 40=abierto, 85=cerrado. Sin centro modificado
    9:  {'name': 'parpado_inferior',  'model': 'S0009M',   'range': [40, 85],   'center': 40},

    # PIN 10 - OJO 5: 105=arriba, 95=abajo. Centro: 95
    10: {'name': 'ojo_izq_vertical',  'model': 'S0009M',   'range': [85, 105],  'center': 95},

    # PIN 11 - OJO 6: 40=mirar su derecha, 120=mirar izquierda. Centro: 80
    11: {'name': 'ojo_der_vertical',  'model': 'S0009M',   'range': [40, 120],  'center': 80},

    # PIN 12 - ROLL 1 (cuello derecho): 40=abajo, 120=arriba. Centro: 90
    12: {'name': 'cuello_roll_der',   'model': 'REV411097', 'range': [40, 120],  'center': 90},

    # PIN 13 - PITCH: 50=mirar izquierda, 150=mirar derecha. Centro: 100
    13: {'name': 'cuello_pitch',      'model': 'HS805BB',  'range': [50, 150],  'center': 100},

    # PIN 14 - YAW: sin límites definidos en CSV, se conservan rangos previos
    14: {'name': 'cuello_yaw',        'model': 'HS805BB',  'range': [35, 160],  'center': 90},

    # PIN 15 - ROLL 2 (cuello izquierdo): 40=abajo, 120=arriba. Centro: 90
    15: {'name': 'cuello_roll_izq',   'model': 'REV411097', 'range': [40, 120],  'center': 90},
}

class ServoController:
    def __init__(self, busnum=1, freq=50):
        self.pwm = None
        self.hardware_available = False
        try:
            self.pwm = Adafruit_PCA9685.PCA9685(busnum=busnum)
            self.freq = freq
            self.pwm.set_pwm_freq(self.freq)
            self.hardware_available = True
            print("PCA9685 inicializado correctamente")
        except Exception as e:
            print(f"Advertencia: No se pudo inicializar PCA9685: {e}")
            print("Operando en modo simulación (sin hardware)")
            self.freq = freq
            self.hardware_available = False
        
        self.current_angles = {ch: SERVO_MAP[ch].get('center', 90) for ch in SERVO_MAP.keys()}

    def angle_to_ticks(self, angle, model):
        spec = SERVO_SPECS[model]
        pulse_range = spec['pwm_max'] - spec['pwm_min']
        pulse_us = spec['pwm_min'] + (pulse_range * angle / 180.0)
        cycle_us = 1000000.0 / self.freq
        return int((pulse_us / cycle_us) * 4096)

    def move_to(self, channel, target_angle, speed=0):
        """
        Mueve un servo a un ángulo. 
        Si speed > 0, realiza un barrido (velocity control). 
        Speed es grados por segundo aproximadamente.
        """
        if channel not in SERVO_MAP:
            print(f"Canal {channel} no mapeado.")
            return

        servo = SERVO_MAP[channel]
        spec = SERVO_SPECS[servo['model']]
        
        # Validación de rango angular
        if not (servo['range'][0] <= target_angle <= servo['range'][1]):
            print(f"Ángulo {target_angle} fuera de rango seguro para {servo['name']}")
            return

        # Validación de velocidad máxima
        if speed > spec['max_speed']:
            print(f"ADVERTENCIA: Velocidad {speed}°/s excede el máximo del fabricante ({spec['max_speed']}°/s). Limitando...")
            speed = spec['max_speed']

        start_angle = self.current_angles[channel]
        
        if speed <= 0:
            # Movimiento instantáneo
            if self.hardware_available:
                ticks = self.angle_to_ticks(target_angle, servo['model'])
                self.pwm.set_pwm(channel, 0, ticks)
                time.sleep(SERVO_SPECS[servo['model']]['delay'])
            else:
                # Simulación: solo mostrar el movimiento
                pass
            self.current_angles[channel] = target_angle
        else:
            # Control de velocidad (interpolación)
            step = 1 if target_angle > start_angle else -1
            distance = abs(target_angle - start_angle)
            if distance == 0: return
            
            # Calculamos delay entre grados basado en la velocidad (grados/seg)
            delay = 1.0 / speed 
            
            current = start_angle
            while current != target_angle:
                current += step
                if self.hardware_available:
                    ticks = self.angle_to_ticks(current, servo['model'])
                    self.pwm.set_pwm(channel, 0, ticks)
                time.sleep(delay)
            
            self.current_angles[channel] = target_angle
    def move_group(self, channels, target_angle, speed=0):
        """
        Mueve múltiples servos al mismo ángulo simultáneamente.
        """
        valid_channels = [ch for ch in channels if ch in SERVO_MAP]
        if not valid_channels:
            return

        # Filtrar por rango de seguridad para cada servo
        target_servos = []
        for ch in valid_channels:
            s_map = SERVO_MAP[ch]
            if s_map['range'][0] <= target_angle <= s_map['range'][1]:
                target_servos.append(ch)
            else:
                print(f"Ángulo {target_angle} fuera de rango para {s_map['name']}. Omitiendo.")

        if not target_servos:
            return

        if speed <= 0:
            # Movimiento instantáneo sincronizado (lo más rápido posible)
            for ch in target_servos:
                s_map = SERVO_MAP[ch]
                if self.hardware_available:
                    ticks = self.angle_to_ticks(target_angle, s_map['model'])
                    self.pwm.set_pwm(ch, 0, ticks)
                self.current_angles[ch] = target_angle
            
            # Espera única basada en el delay más largo de los involucrados
            max_delay = max([SERVO_SPECS[SERVO_MAP[ch]['model']]['delay'] for ch in target_servos])
            if self.hardware_available:
                time.sleep(max_delay)
        else:
            # Movimiento con velocidad (Sweep paralelo)
            target_speed = speed
            # Limitar a la velocidad máxima del servo más lento del grupo
            min_allowed_speed = min([SERVO_SPECS[SERVO_MAP[ch]['model']]['max_speed'] for ch in target_servos])
            if target_speed > min_allowed_speed:
                target_speed = min_allowed_speed

            # Preparar estados iniciales
            angles_state = {ch: self.current_angles[ch] for ch in target_servos}
            finished = False
            delay = 1.0 / target_speed

            while not finished:
                finished = True
                for ch in target_servos:
                    current = angles_state[ch]
                    if current != target_angle:
                        step = 1 if target_angle > current else -1
                        angles_state[ch] += step
                        finished = False
                        
                        if self.hardware_available:
                            ticks = self.angle_to_ticks(angles_state[ch], SERVO_MAP[ch]['model'])
                            self.pwm.set_pwm(ch, 0, ticks)
                        self.current_angles[ch] = angles_state[ch]
                
                if not finished:
                    time.sleep(delay)

    def set_global_freq(self, new_freq):
        print(f"\n[ADVERTENCIA] Cambiando frecuencia global a {new_freq}Hz.")
        print("Esto afecta a TODOS los servos conectados.")
        self.freq = new_freq
        if self.hardware_available:
            self.pwm.set_pwm_freq(self.freq)

def menu():
    sc = ServoController()
    
    while True:
        print("\n--- CONTROL DE SERVOS INMOOV (PCA9685) ---")
        print("1. Testear Servo Individual (Canal 3 por defecto)")
        print("2. Testear Movimiento con Velocidad (Barrido)")
        print("3. Cambiar Frecuencia Global (PELIGRO)")
        print("4. Inicializar Todo a Neutral (Secuencial)")
        print("5. Salir")
        
        choice = input("\nSeleccione una opción: ")
        
        try:
            if choice == '1':
                ch = int(input("Canal (3): ") or 3)
                ang = int(input("Ángulo: "))
                sc.move_to(ch, ang)
            
            elif choice == '2':
                ch = int(input("Canal (3): ") or 3)
                ang = int(input("Ángulo destino: "))
                vel = int(input("Velocidad (grados/seg, ej: 20): "))
                sc.move_to(ch, ang, speed=vel)
                
            elif choice == '3':
                print("!!! PRECAUCIÓN: Asegúrese de que los servos HS805BB NO estén alimentados.")
                confirm = input("¿Confirmar cambio de frecuencia? (s/n): ")
                if confirm.lower() == 's':
                    f = int(input("Nueva frecuencia (Pines microservos aguantan hasta 333): "))
                    sc.set_global_freq(f)
            
            elif choice == '4':
                print("Inicializando secuencialmente (Micro -> Medios -> Grandes)...")
                # Orden según servos.md: S0009M primero, luego REV411097, después HS805BB
                order = ['S0009M', 'REV411097', 'HS805BB']
                for model in order:
                    channels = [ch for ch, v in SERVO_MAP.items() if v['model'] == model]
                    for ch in sorted(channels):
                        center_angle = SERVO_MAP[ch]['center']
                        print(f"Centrando canal {ch} ({SERVO_MAP[ch]['name']}) a {center_angle}°...")
                        sc.move_to(ch, center_angle)
                print("Todo a neutral.")

            elif choice == '5':
                break
        except Exception as e:
            print(f"Error en ejecución: {e}")

if __name__ == "__main__":
    try:
        menu()
    except KeyboardInterrupt:
        print("\nPrograma finalizado por el usuario.")
