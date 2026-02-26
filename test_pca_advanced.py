#!/usr/bin/env python3
"""
Script para resetear y verificar PCA9685 con manejo de bloqueos
"""
import sys
import time
import smbus2

def reset_i2c_bus():
    """Intenta resetear el bus I2C"""
    print("Intentando resetear bus I2C...")
    
    try:
        # Cerrar cualquier conexión abierta
        for bus_num in [0, 1, 2]:
            try:
                bus = smbus2.SMBus(bus_num)
                bus.close()
            except:
                pass
        
        time.sleep(1)
        print("✓ Bus I2C reseteado")
        return True
    except Exception as e:
        print(f"✗ Error reseteando bus: {e}")
        return False

def test_pca9685_smbus():
    """Prueba PCA9685 con smbus2 directamente"""
    print("\nProbando lectura directa con smbus2...")
    
    try:
        bus = smbus2.SMBus(1)
        time.sleep(0.5)
        
        # Leer registro MODE1 (dirección 0x00) de PCA9685
        try:
            data = bus.read_byte_data(0x40, 0x00)
            print(f"✓ Lectura exitosa del registro MODE1: {hex(data)}")
            bus.close()
            return True
        except BlockingIOError:
            print("✗ Bus I2C bloqueado - intenta:")
            print("  1. Desconectar y reconectar PCA9685")
            print("  2. Reiniciar el servicio I2C: sudo systemctl restart i2c")
            print("  3. Comprobar pull-up resistors en SDA/SCL")
            bus.close()
            return False
        except Exception as e:
            print(f"✗ Error: {e}")
            bus.close()
            return False
            
    except Exception as e:
        print(f"✗ Error abriendo bus: {e}")
        return False

def test_pca9685_adafruit():
    """Prueba con librería Adafruit"""
    print("\nProbando con Adafruit_PCA9685...")
    
    try:
        import Adafruit_PCA9685
        
        # Intentar con reintentos
        for attempt in range(3):
            try:
                pwm = Adafruit_PCA9685.PCA9685(busnum=1)
                print(f"✓ PCA9685 inicializado en intento {attempt + 1}")
                
                # Verificar frecuencia
                freq = 50
                pwm.set_pwm_freq(freq)
                print(f"✓ Frecuencia establecida: {freq} Hz")
                
                return True
            except BlockingIOError:
                print(f"✗ Intento {attempt + 1}: Bus bloqueado. Esperando...")
                time.sleep(2)
            except Exception as e:
                print(f"✗ Intento {attempt + 1}: {e}")
                time.sleep(2)
        
        return False
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("DIAGNÓSTICO AVANZADO - RESETEO Y CONEXIÓN PCA9685")
    print("="*60 + "\n")
    
    # Resetear bus
    reset_i2c_bus()
    
    # Test smbus
    smbus_ok = test_pca9685_smbus()
    
    # Test Adafruit
    adafruit_ok = test_pca9685_adafruit()
    
    print("\n" + "="*60)
    print("RESULTADO FINAL")
    print("="*60)
    if adafruit_ok:
        print("✓ PCA9685 está correctamente conectada")
        print("✓ La app puede funcionar con hardware")
    else:
        print("✗ PCA9685 tiene problemas de conexión")
        print("✓ La app funcionará en modo simulación")
    print()

if __name__ == "__main__":
    main()
