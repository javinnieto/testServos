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
    0: {'name': 'boca', 'model': 'REV411097', 'range': [60, 120]},
    1: {'name': 'cuello_roll_izq', 'model': 'REV411097', 'range': [30, 150]},
    2: {'name': 'cuello_roll_der', 'model': 'REV411097', 'range': [30, 150]},
    3: {'name': 'cuello_pitch', 'model': 'HS805BB', 'range': [45, 135]},
    4: {'name': 'cuello_yaw', 'model': 'HS805BB', 'range': [30, 150]},
    5: {'name': 'ojo_izq_horizontal', 'model': 'S0009M', 'range': [45, 135]},
    6: {'name': 'ojo_der_horizontal', 'model': 'S0009M', 'range': [45, 135]},
    7: {'name': 'ojo_izq_vertical', 'model': 'S0009M', 'range': [60, 120]},
    8: {'name': 'ojo_der_vertical', 'model': 'S0009M', 'range': [60, 120]},
    9: {'name': 'parpado_superior', 'model': 'S0009M', 'range': [70, 110]},
    10: {'name': 'parpado_inferior', 'model': 'S0009M', 'range': [70, 110]},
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
        
        self.current_angles = {ch: 90 for ch in SERVO_MAP.keys()}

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
                # El orden según servos.md: S0009M (5-10) -> REV411097 (0-2) -> HS805BB (3-4)
                for ch in [5,6,7,8,9,10, 0,1,2, 3,4]:
                    print(f"Centrando canal {ch} ({SERVO_MAP[ch]['name']})...")
                    sc.move_to(ch, 90)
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
