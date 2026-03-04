document.addEventListener('DOMContentLoaded', () => {
    const grid = document.getElementById('servo-grid');
    const neutralBtn = document.getElementById('neutral-btn');
    const globalSpeedSlider = document.getElementById('global-speed');
    const speedValDisplay = document.getElementById('speed-val');
    
    const groupASlider = document.getElementById('group-a-slider');
    const groupBSlider = document.getElementById('group-b-slider');

    let groups = { 'A': new Set(), 'B': new Set() };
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
                        <input type="range" id="servo-${servo.id}" min="${servo.min}" max="${servo.max}" value="${servo.current}">
                        <div class="val-display">
                            <span>Range: ${servo.min}° - ${servo.max}°</span>
                            <span id="label-${servo.id}">${servo.current}°</span>
                        </div>
                    </div>
                    <div class="group-selectors">
                        <button class="group-btn" data-group="A" data-id="${servo.id}">Link A</button>
                        <button class="group-btn" data-group="B" data-id="${servo.id}">Link B</button>
                    </div>
                `;
                
                const slider = card.querySelector('input');
                slider.addEventListener('input', () => {
                    const val = slider.value;
                    document.getElementById(`label-${servo.id}`).innerText = `${val}°`;
                    queueMove('individual', { channel: servo.id, angle: parseInt(val) });
                });

                // Lógica de vinculación a grupos
                card.querySelectorAll('.group-btn').forEach(btn => {
                    btn.addEventListener('click', () => {
                        const groupType = btn.dataset.group;
                        const id = parseInt(btn.dataset.id);
                        
                        if (groups[groupType].has(id)) {
                            groups[groupType].delete(id);
                            btn.classList.remove(groupType === 'A' ? 'active-a' : 'active-b');
                        } else {
                            groups[groupType].add(id);
                            btn.classList.add(groupType === 'A' ? 'active-a' : 'active-b');
                        }
                    });
                });

                grid.appendChild(card);
            });
        });

    // Lógica de sliders de grupo
    [groupASlider, groupBSlider].forEach(slider => {
        slider.addEventListener('input', () => {
            const groupType = slider.id.includes('a') ? 'A' : 'B';
            const val = slider.value;
            slider.nextElementSibling.querySelector('span').innerText = `${val}°`;
            
            if (groups[groupType].size > 0) {
                queueMove('group', { 
                    channels: Array.from(groups[groupType]), 
                    angle: parseInt(val) 
                });
            }
        });
    });

    const queueMove = (type, data) => {
        const speed = globalSpeedSlider.value;
        const requestData = { 
            ...data, 
            speed: parseInt(speed),
            _type: type // Para identificar el endpoint
        };

        if (isRequestPending) {
            pendingRequest = requestData;
            return;
        }

        sendMove(requestData);
    };

    const sendMove = (data) => {
        isRequestPending = true;
        const endpoint = data._type === 'group' ? '/api/move_group' : '/api/move';
        
        fetch(endpoint, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(data)
        })
        .finally(() => {
            isRequestPending = false;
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
