#!/usr/bin/env python3
"""
Script de diagnóstico para verificar la conexión PCA9685 por I2C
"""
import sys
import os

def check_i2c_devices():
    """Verifica los buses I2C disponibles"""
    print("="*60)
    print("1. Buscando buses I2C disponibles...")
    print("="*60)
    
    i2c_devices = []
    for i in range(10):
        device_path = f"/dev/i2c-{i}"
        if os.path.exists(device_path):
            i2c_devices.append(i)
            print(f"   ✓ Bus I2C-{i} encontrado: {device_path}")
    
    if not i2c_devices:
        print("   ✗ No se encontraron buses I2C. Verifica:")
        print("     - Que el kernel tenga habilitado I2C")
        print("     - Los permisos en /dev/i2c-*")
        return False
    
    print(f"\n   Buses disponibles: {i2c_devices}\n")
    return True

def check_i2cdetect():
    """Intenta usar i2cdetect para escanear dispositivos"""
    print("="*60)
    print("2. Escaneando dispositivos I2C (i2cdetect)...")
    print("="*60)
    
    try:
        import subprocess
        result = subprocess.run(['which', 'i2cdetect'], capture_output=True)
        if result.returncode != 0:
            print("   ✗ i2cdetect no instalado. Instalando...")
            subprocess.run(['apt-get', 'install', '-y', 'i2c-tools'], check=False)
        
        print("\n   Escaneando bus 1:")
        result = subprocess.run(['i2cdetect', '-y', '1'], capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print(f"   Nota: {result.stderr}")
        
        return True
    except Exception as e:
        print(f"   ✗ Error al ejecutar i2cdetect: {e}")
        return False

def check_pca9685_address():
    """Verifica la dirección de la PCA9685"""
    print("="*60)
    print("3. Verificando dirección PCA9685...")
    print("="*60)
    
    print("   Dirección I2C estándar de PCA9685: 0x40 (64 en decimal)")
    print("   Posibles direcciones (con puentes de configuración): 0x40-0x7F")
    print()
    
    try:
        import smbus2
        
        # Intentar conectar al bus 1
        try:
            bus = smbus2.SMBus(1)
            print("   ✓ Bus SMBus 1 accesible")
            
            # Escanear dirección estándar 0x40
            try:
                data = bus.read_byte(0x40)
                print(f"   ✓ PCA9685 detectada en dirección 0x40")
                print(f"     Datos leídos: {hex(data)}")
                return True
            except Exception as e:
                print(f"   ✗ No se encontró en 0x40: {e}")
                
                # Escanear todas las direcciones posibles
                print("\n   Escaneando todas las direcciones I2C:")
                found_devices = []
                for addr in range(0x40, 0x80):
                    try:
                        data = bus.read_byte(addr)
                        found_devices.append((addr, hex(addr)))
                        print(f"     ✓ Dispositivo en {hex(addr)}")
                    except:
                        pass
                
                if not found_devices:
                    print("     ✗ No se encontraron dispositivos I2C en el rango 0x40-0x7F")
                
            bus.close()
        except FileNotFoundError:
            print("   ✗ Bus I2C no accesible. Verifica permisos:")
            print("     sudo chmod 666 /dev/i2c-1")
            return False
            
    except ImportError:
        print("   ⚠ smbus2 no instalado. Instalando...")
        try:
            import subprocess
            subprocess.run(['pip', 'install', 'smbus2'], check=False)
            print("   Reintenta después de instalar smbus2")
        except:
            pass
        return False

def check_adafruit_library():
    """Verifica si la librería Adafruit está instalada"""
    print("="*60)
    print("4. Verificando librería Adafruit_PCA9685...")
    print("="*60)
    
    try:
        import Adafruit_PCA9685
        print("   ✓ Adafruit_PCA9685 importada correctamente")
        
        # Intentar crear instancia
        try:
            pwm = Adafruit_PCA9685.PCA9685(busnum=1)
            print("   ✓ PCA9685 inicializado exitosamente")
            print("   Hardware está correctamente conectado")
            return True
        except Exception as e:
            print(f"   ✗ Error inicializando PCA9685: {e}")
            print(f"     Detalles: {type(e).__name__}")
            return False
            
    except ImportError as e:
        print(f"   ✗ No se puede importar Adafruit_PCA9685: {e}")
        return False

def main():
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "DIAGNÓSTICO DE CONEXIÓN PCA9685".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "="*58 + "╝")
    print()
    
    results = {
        "Buses I2C": check_i2c_devices(),
        "i2cdetect": check_i2cdetect(),
        "Dirección PCA9685": check_pca9685_address(),
        "Librería Adafruit": check_adafruit_library(),
    }
    
    print("\n" + "="*60)
    print("RESUMEN")
    print("="*60)
    for test, result in results.items():
        status = "✓" if result else "✗"
        print(f"   {status} {test}")
    
    print("\nSOLUCIONES:")
    print("   1. Verifica las conexiones I2C (SDA y SCL)")
    print("   2. Comprueba que la PCA9685 tiene alimentación")
    print("   3. Usa i2cdetect para ver direcciones disponibles")
    print("   4. Verifica los puentes de configuración en la PCA9685")
    print("   5. Intenta cambiar busnum a 0 si estás en Raspberry Pi antiguo")
    print()

if __name__ == "__main__":
    main()
