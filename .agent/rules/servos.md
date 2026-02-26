---
trigger: always_on
---

# Rules para Testing de Servos InMoov

## Contexto del Proyecto
- Proyecto: InMoov MODIFICADO (solo cuello y cabeza)
- Modificación realizada: Servos con cables aislados electromagnéticamente (soldados)
- Hardware de control: Raspberry Pi + PCA9685
- Fase actual: Testing post-soldadura
- Objetivos principales:
  1. Verificar integridad de las soldaduras
  2. Detectar fugas electromagnéticas
  3. Calibrar rangos de movimiento de cada servo
  4. Generar configuración validada para uso en producción

## Especificaciones Técnicas

### Inventario de Servos
- Total: 11 servos
  - 3x REV-41-1097 (1 boca, 2 roll cuello)
  - 2x HS-805BB (1 pitch cuello, 1 yaw cuello)
  - 6x Surpass S0009M (4 ojos, 2 párpados)

### Características por Modelo
- **REV-41-1097**: 3.2 kg-cm @ 6V, consumo max 600mA, velocidad 170ms/60°
- **HS-805BB**: 24.7 kg-cm @ 6V, consumo max 3000mA, velocidad 170ms/60°, **requiere alimentación separada**
- **Surpass S0009M**: 1.5 kg-cm @ 4.8V, consumo max 350mA, velocidad 120ms/60°, microservos delicados

### Hardware de Control
- Controlador: PCA9685 (16 canales PWM)
- Frecuencia PWM: 50Hz (estándar para servos)
- Plataforma: Raspberry Pi
- Modificación crítica: Cables con blindaje electromagnético soldados

### Configuración por Tipo de Servo

SERVO_SPECS = {
    'REV411097': {
        'type': 'boca_roll',
        'pwm_min': 500,
        'pwm_max': 2500,
        'current_max_ma': 2000,
        'voltage': 5.0,
        'speed_60deg_ms': 130,
        'test_load': 'light'  # 3.2 kg-cm torque
    },
    'HS805BB': {
        'type': 'pitch_yaw',
        'pwm_min': 900,
        'pwm_max': 2100,
        'current_max_ma': don't know,
        'voltage': 5.0,
        'speed_60deg_ms': 190,
        'test_load': 'heavy',  # 24.7 kg-cm torque

    },
    'S0009M': {
        'type': 'ojos_parpados',
        'pwm_min': 500,
        'pwm_max': 2500,
        'current_max_ma': 350,
        'voltage': 5,
        'speed_60deg_ms': 120,
        'test_load': 'minimal'  # microservo delicado 1.1kg-cm torque
    }
}

### Mapeo de Canales PCA9685

SERVO_MAP = {
    # Boca
    0: {'name': 'boca', 'model': 'REV411097', 'range': [60, 120]},
    
    # Cuello Roll (2 servos)
    1: {'name': 'cuello_roll_izq', 'model': 'REV411097', 'range': [30, 150]},
    2: {'name': 'cuello_roll_der', 'model': 'REV411097', 'range': [30, 150]},
    
    # Cuello Pitch y Yaw (servos grandes)
    3: {'name': 'cuello_pitch', 'model': 'HS805BB', 'range': [45, 135]},
    4: {'name': 'cuello_yaw', 'model': 'HS805BB', 'range': [30, 150]},
    
    # Ojos
    5: {'name': 'ojo_izq_horizontal', 'model': 'S0009M', 'range': [45, 135]},
    6: {'name': 'ojo_der_horizontal', 'model': 'S0009M', 'range': [45, 135]},
    7: {'name': 'ojo_izq_vertical', 'model': 'S0009M', 'range': [60, 120]},
    8: {'name': 'ojo_der_vertical', 'model': 'S0009M', 'range': [60, 120]},
    
    # Párpados 
    9: {'name': 'parpado_superior', 'model': 'S0009M', 'range': [70, 110]},
    10: {'name': 'parpado_inferior', 'model': 'S0009M', 'range': [70, 110]},
}

## Principios de Operación

### Seguridad Obligatoria
- Siempre inicializar servos en posición neutral antes de cualquier test
- Incluir emergency stop que centre todos los servos inmediatamente

### Tiempos y Secuencias
- Delays mínimos entre comandos: 300ms para S0009M, 200ms para REV411097, 250ms para HS805BB
- Orden de inicialización: S0009M → REV411097 → HS805BB (con 3-4 seg entre grupos)
- Nunca comandar movimientos simultáneos a múltiples HS-805BB

### Restricciones de Movimiento
- NO testear múltiples HS-805BB simultáneamente
- NO exceder rangos mecánicos especificados en SERVO_MAP
- NO hacer movimientos bruscos en microservos S0009M

## Estándares de Implementación

### Código
- Manejo de excepciones obligatorio en todas las operaciones I2C
- Nomenclatura de variables: `servo_{articulacion}_{lado}` (ej: `servo_ojo_izq`)
- Incluir docstrings en todas las funciones