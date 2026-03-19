# Setup de la Raspberry Pi — InMoov CI/CD

Estos pasos se hacen **una sola vez** en la Pi. Después de esto, cada `git push` a `main` despliega automáticamente.

---

## 1. Clonar el repositorio

```bash
cd ~
git clone https://github.com/TU_USUARIO/testServos.git
cd testServos
```

---

## 2. Instalar dependencias Python

```bash
sudo pip3 install flask flask-cors smbus2 Adafruit_PCA9685 --break-system-packages
```

---

## 3. Registrar el servicio systemd

```bash
# Copiar el archivo de servicio
sudo cp ~/testServos/inmoov-servos.service /etc/systemd/system/

# Editar el usuario si no es "pi"
sudo nano /etc/systemd/system/inmoov-servos.service
# → Cambiar User=pi y las rutas /home/pi/ por tu usuario real

# Activar e iniciar
sudo systemctl daemon-reload
sudo systemctl enable inmoov-servos
sudo systemctl start inmoov-servos

# Verificar que arrancó
sudo systemctl status inmoov-servos
```

---

## 4. Permitir restart sin contraseña (necesario para el runner)

El runner de GitHub Actions necesita poder reiniciar el servicio sin que le pida `sudo` password.

```bash
sudo visudo
```

Agregar al final del archivo (reemplazá `pi` con tu usuario):

```
pi ALL=(ALL) NOPASSWD: /bin/systemctl restart inmoov-servos, /bin/systemctl is-active inmoov-servos, /bin/journalctl -u inmoov-servos -n 20
```

---

## 5. Instalar el self-hosted runner de GitHub Actions

1. Ir a tu repo en GitHub → **Settings** → **Actions** → **Runners** → **New self-hosted runner**
2. Elegir: Linux / ARM64 (si es Pi 4/5) o ARM (si es Pi 3)
3. Ejecutar los comandos que te da GitHub en la Pi (son algo así):

```bash
mkdir ~/actions-runner && cd ~/actions-runner
# GitHub te da la URL y el token exactos, usá los de la web
curl -o actions-runner-linux-arm64-2.x.x.tar.gz -L https://github.com/actions/runner/releases/...
tar xzf ./actions-runner-linux-arm64-2.x.x.tar.gz
./config.sh --url https://github.com/TU_USUARIO/testServos --token TU_TOKEN
```

4. Instalar el runner como servicio (para que corra siempre, incluso tras reiniciar):

```bash
sudo ./svc.sh install
sudo ./svc.sh start
```

5. Verificar que el runner está online:

```bash
sudo ./svc.sh status
# También se ve en GitHub: Settings → Actions → Runners → debe aparecer como "Idle"
```

---

## 6. Verificar el pipeline

Hacer un push cualquiera a `main` y entrar a **Actions** en GitHub. Deberías ver:

```
🐍 Python Syntax Check  →  ✅ (corre en GitHub)
🤖 Deploy → Raspberry Pi  →  ✅ (corre en la Pi)
```

---

## Troubleshooting

| Síntoma                             | Causa probable                         | Solución                                 |
| ----------------------------------- | -------------------------------------- | ---------------------------------------- |
| Runner no aparece en GitHub         | Runner no corriendo                    | `sudo ~/actions-runner/svc.sh status`    |
| Deploy falla en `systemctl restart` | Falta la regla en sudoers              | Revisar paso 4                           |
| Servicio no arranca                 | Error en `app.py`                      | `sudo journalctl -u inmoov-servos -n 30` |
| `git pull` falla                    | Cambios locales sin commitear en la Pi | `git stash` o `git checkout .` en la Pi  |
