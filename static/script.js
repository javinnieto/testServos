document.addEventListener('DOMContentLoaded', () => {
    const grid = document.getElementById('servo-grid');
    const neutralBtn = document.getElementById('neutral-btn');
    const globalSpeedSlider = document.getElementById('global-speed');
    const speedValDisplay = document.getElementById('speed-val');

    let isRequestPending = false;
    let pendingRequest = null;

    // Cargar la configuración de los servos
    fetch('/api/servos')
        .then(res => res.json())
        .then(data => {
            data.forEach(servo => {
                const card = document.createElement('div');
                card.className = 'card';
                card.innerHTML = `
                    <h3>${servo.name}</h3>
                    <span class="model-tag">${servo.model}</span>
                    <div class="slider-container">
                        <input type="range" 
                               id="servo-${servo.id}" 
                               min="${servo.min}" 
                               max="${servo.max}" 
                               value="${servo.current}">
                        <div class="val-display">
                            <span>Range: ${servo.min}° - ${servo.max}°</span>
                            <span id="label-${servo.id}">${servo.current}°</span>
                        </div>
                    </div>
                `;
                
                const slider = card.querySelector('input');

                // Event listener para el movimiento EN TIEMPO REAL optimizado
                slider.addEventListener('input', () => {
                    const val = slider.value;
                    document.getElementById(`label-${servo.id}`).innerText = `${val}°`;
                    
                    // Enviar movimiento con control de congestión
                    queueMove(servo.id, val);
                });

                grid.appendChild(card);
            });
        });

    const queueMove = (id, angle) => {
        const speed = globalSpeedSlider.value;
        const requestData = {
            channel: id,
            angle: parseInt(angle),
            speed: parseInt(speed)
        };

        // Si ya hay una petición en vuelo, guardamos la última para cuando termine
        if (isRequestPending) {
            pendingRequest = requestData;
            return;
        }

        sendMove(requestData);
    };

    const sendMove = (data) => {
        isRequestPending = true;
        fetch('/api/move', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(data)
        })
        .finally(() => {
            isRequestPending = false;
            // Si hubo una petición en espera mientras esta volaba, la ejecutamos ahora
            if (pendingRequest) {
                const next = pendingRequest;
                pendingRequest = null;
                sendMove(next);
            }
        });
    };

    neutralBtn.addEventListener('click', () => {
        fetch('/api/neutral', {method: 'POST'})
            .then(() => location.reload());
    });

    globalSpeedSlider.addEventListener('input', () => {
        const val = globalSpeedSlider.value;
        speedValDisplay.innerText = val == 0 ? 'Instant' : `${val}°/s`;
    });
});
