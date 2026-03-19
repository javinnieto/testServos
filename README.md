# testServos — InMoov Head & Neck Servo Controller

Control de servos para el proyecto **InMoov (cabeza y cuello)** sobre Raspberry Pi + PCA9685.  
Los cables de los servos tienen blindaje electromagnético soldado.

## Hardware

| Componente     | Detalle                                |
| -------------- | -------------------------------------- |
| Controlador    | PCA9685 (16 canales PWM, I2C)          |
| Plataforma     | Raspberry Pi                           |
| Frecuencia PWM | 50 Hz                                  |
| Servos         | 11 unidades (ver tabla en `servos.py`) |

## Estructura del Proyecto

```
testServos/
├── servos.py             # Núcleo: SERVO_MAP, SERVO_SPECS, ServoController. Menú CLI.
├── app.py                # Servidor Flask con API REST para control desde la web
├── templates/
│   └── index.html        # Dashboard web (UI)
├── static/
│   ├── script.js         # Lógica de frontend: sliders, grupos, requests a la API
│   └── style.css         # Estilos del dashboard
├── test_i2c.py           # Diagnóstico de conexión I2C / PCA9685 (paso 1 de setup)
├── test_pca_advanced.py  # Diagnóstico avanzado: reset de bus + reintentos (paso 2)
├── test_servo_map.py     # Verifica que el SERVO_MAP carga y los centros son correctos
└── SERVOS_adaptacion.csv # Fuente de verdad: límites, centros y nombres de cada servo
```

## Cómo Usar

### 1. Activar el entorno virtual

```bash
source .venv/bin/activate
```

### 2. Verificar hardware (primera vez o tras reconectar)

```bash
python test_i2c.py           # Diagnóstico I2C básico
python test_pca_advanced.py  # Diagnóstico con reseteo de bus
```

### 3. Verificar configuración de servos

```bash
python test_servo_map.py     # Muestra centros y rangos cargados
```

### 4. Lanzar el dashboard web

```bash
python app.py                # Corre en http://localhost:5000
```

### 5. Control por CLI (sin web)

```bash
python servos.py             # Menú interactivo en terminal
```

## Servos Configurados

| PIN | Nombre             | Modelo    | Rango     | Centro |
| --- | ------------------ | --------- | --------- | ------ |
| 5   | boca               | REV411097 | [40, 90]  | 90°    |
| 6   | ojo_izq_horizontal | S0009M    | [40, 120] | 80°    |
| 7   | ojo_der_horizontal | S0009M    | [70, 90]  | 80°    |
| 8   | parpado_superior   | S0009M    | [40, 85]  | 40°    |
| 9   | parpado_inferior   | S0009M    | [40, 85]  | 40°    |
| 10  | ojo_izq_vertical   | S0009M    | [85, 105] | 95°    |
| 11  | ojo_der_vertical   | S0009M    | [40, 120] | 80°    |
| 12  | cuello_roll_der    | REV411097 | [40, 120] | 90°    |
| 13  | cuello_pitch       | HS805BB   | [50, 150] | 100°   |
| 14  | cuello_yaw         | HS805BB   | [35, 160] | 90°    |
| 15  | cuello_roll_izq    | REV411097 | [40, 120] | 90°    |
