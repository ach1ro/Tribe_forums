document.addEventListener('DOMContentLoaded', () => {
    const resendBtn = document.getElementById('resend-btn');
    const emailInput = document.getElementById('reset-email');
    const formContainer = emailInput.closest('div').parentNode; // Контейнер формы для вставки ошибки

    // Функция для отрисовки "красивой" ошибки как в Jinja2
    function showBannerError(message, type = 'error') {
        // Удаляем старые сообщения, если они есть
        const oldMsg = document.getElementById('dynamic-msg');
        if (oldMsg) oldMsg.remove();

        const msgDiv = document.createElement('div');
        msgDiv.id = 'dynamic-msg';

        // Стили из твоего register.html
        if (type === 'error') {
            msgDiv.className = "mb-4 p-3 bg-red-900/30 border border-red-500/50 text-red-400 text-sm rounded-xl text-center transition-all";
        } else {
            msgDiv.className = "mb-4 p-3 bg-green-900/30 border border-green-500/50 text-green-400 text-sm rounded-xl text-center transition-all";
        }

        msgDiv.textContent = message;
        // Вставляем перед первым элементом формы (над Email)
        formContainer.prepend(msgDiv);
    }

    if (resendBtn) {
        resendBtn.addEventListener('click', async () => {
            const email = emailInput.value;
            const formData = new FormData();
            formData.append('email', email);

            try {
                const response = await fetch('/auth/resend', {
                    method: 'POST',
                    body: formData
                });

                const data = await response.json();

                if (response.ok) {
                    showBannerError(data.msg, 'success');
                    // Тут можно запустить твой таймер startTimer();
                } else {
                    // Вызываем ошибку в том же стиле, что и серверная
                    showBannerError(data.error || "Произошла ошибка", 'error');
                }
            } catch (error) {
                showBannerError("Не удалось связаться с сервером", 'error');
            }
        });
    }
});