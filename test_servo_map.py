from servos import SERVO_MAP, ServoController

print("--- Inicializando Controlador de Servos ---")
sc = ServoController()

print("\n--- Centros Aplicados ---")
for ch, info in SERVO_MAP.items():
    center = info.get('center', 90)
    print(f"Canal {ch} ({info['name']}): Centro: {center}° | Asignado actualmente: {sc.current_angles[ch]}°")

print("\n✓ Prueba de sintaxis y estado inicial correcta.")
