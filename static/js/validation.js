document.addEventListener('DOMContentLoaded', () => {
    const passwordInput = document.querySelector('input[name="password"]');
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
            msg.textContent = "● Пароль надежен";
            msg.style.color = "#22c55e"; // Зеленый
            passwordInput.classList.replace('border-gray-700', 'border-green-500');
            passwordInput.classList.replace('border-red-500', 'border-green-500');
        } else {
            msg.textContent = "● Минимум 8 символов, заглавная буква и цифра";
            msg.style.color = "#ef4444"; // Красный
            passwordInput.classList.replace('border-gray-700', 'border-red-500');
            passwordInput.classList.replace('border-green-500', 'border-red-500');
        }
    });
});