document.addEventListener('DOMContentLoaded', () => {
    const resendBtn = document.getElementById('resend-btn');
    const timerText = document.getElementById('timer-text');
    const secondsSpan = document.getElementById('seconds');
    let timeLeft = 60;
    let timerId = null;

    function startTimer() {
        // Блокируем кнопку и показываем текст таймера
        resendBtn.disabled = true;
        resendBtn.classList.add('opacity-50', 'cursor-not-allowed');
        timerText.classList.remove('hidden');

        timerId = setInterval(() => {
            timeLeft--;
            secondsSpan.textContent = timeLeft;

            if (timeLeft <= 0) {
                stopTimer();
            }
        }, 1000);
    }

    function stopTimer() {
        clearInterval(timerId);
        resendBtn.disabled = false;
        resendBtn.classList.remove('opacity-50', 'cursor-not-allowed');
        timerText.classList.add('hidden');
        timeLeft = 60;
    }

    // Запуск таймера при загрузке страницы
    startTimer();
});