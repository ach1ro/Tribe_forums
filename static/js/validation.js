document.addEventListener('DOMContentLoaded', () => {
    // Ищем поле пароля (либо стандартное, либо для сброса)
    const passwordInput = document.querySelector('input[name="password"]') ||
                          document.querySelector('input[name="new_password"]');

    if (!passwordInput) return;

    const form = passwordInput.closest('form');
    const submitBtn = form.querySelector('button[type="submit"]');

    // Создаем элемент для текста подсказки, если его нет
    let msg = document.getElementById('pw-hint');
    if (!msg) {
        msg = document.createElement('p');
        msg.id = 'pw-hint';
        msg.className = 'mt-2 text-[11px] transition-all duration-300';
        passwordInput.parentNode.appendChild(msg);
    }

    passwordInput.addEventListener('input', () => {
        const val = passwordInput.value;
        const hasUpperCase = /[A-Z]/.test(val);
        const hasNumber = /[0-9]/.test(val);
        const isLongEnough = val.length >= 8;

        const isValid = hasUpperCase && hasNumber && isLongEnough;

        if (val.length === 0) {
            msg.textContent = "";
            passwordInput.classList.remove('border-green-500', 'border-red-500');
            return;
        }

        if (isValid) {
            msg.textContent = "● Пароль соответствует требованиям";
            msg.style.color = "#22c55e"; // Зеленый
            passwordInput.classList.remove('border-red-500');
            passwordInput.classList.add('border-green-500');
            if (submitBtn) submitBtn.disabled = false;
        } else {
            msg.textContent = "● Минимум 8 символов, 1 заглавная буква и 1 цифра";
            msg.style.color = "#ef4444"; // Красный
            passwordInput.classList.remove('border-green-500');
            passwordInput.classList.add('border-red-500');
            // Опционально: блокируем кнопку, если пароль не подходит
            if (submitBtn) submitBtn.disabled = true;
        }
    });
});