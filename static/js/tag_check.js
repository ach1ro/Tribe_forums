document.addEventListener('DOMContentLoaded', () => {
    const tagInput = document.getElementById('user_tag');
    const tagStatus = document.getElementById('tag-status');
    const submitBtn = document.querySelector('button[type="submit"]');

    if (!tagInput) return;

    tagInput.addEventListener('input', async () => {
        let val = tagInput.value;

        // 1. Форматируем ввод (убираем пробелы, ставим #)
        val = val.replace(/\s/g, ''); // Удалить пробелы
        if (!val.startsWith('#')) {
            val = '#' + val.replace(/#/g, '');
        }
        val = '#' + val.slice(1).replace(/#/g, ''); // Только одна решетка в начале
        tagInput.value = val;

        // 2. Считаем длину ТЕКСТА (без учета решетки)
        const textPart = val.slice(1);
        const textLength = textPart.length;

        // Если введена только решетка — очищаем статус
        if (textLength === 0) {
            tagStatus.textContent = "";
            tagStatus.className = "absolute right-4 top-4 text-xs";
            tagInput.classList.remove('border-red-500', 'border-green-500/30');
            return;
        }

        // 3. ПРОВЕРКА ДЛИНЫ (минимум 3 символа ПОСЛЕ #)
        if (textLength < 3) {
            tagStatus.textContent = "✕ Минимум 3 символа";
            tagStatus.className = "absolute right-4 top-4 text-xs text-red-500 font-medium";
            tagInput.classList.add('border-red-500');
            tagInput.classList.remove('border-green-500/30');
            if (submitBtn) submitBtn.disabled = true;
            return; // ВАЖНО: дальше код (запрос к серверу) не пойдет
        }

        // 4. ПРОВЕРКА УНИКАЛЬНОСТИ (только если длина ок)
        try {
            tagStatus.textContent = "Проверка...";
            tagStatus.className = "absolute right-4 top-4 text-xs text-gray-500";

            const response = await fetch(`/auth/check-tag?tag=${encodeURIComponent(val)}`);
            const data = await response.json();

            if (data.available) {
                tagStatus.textContent = "✓ Свободен";
                tagStatus.className = "absolute right-4 top-4 text-xs text-green-500 font-medium";
                tagInput.classList.remove('border-red-500');
                tagInput.classList.add('border-green-500/30');
                if (submitBtn) submitBtn.disabled = false;
            } else {
                tagStatus.textContent = "✕ Занят";
                tagStatus.className = "absolute right-4 top-4 text-xs text-red-500 font-medium";
                tagInput.classList.remove('border-green-500/30');
                tagInput.classList.add('border-red-500');
                if (submitBtn) submitBtn.disabled = true;
            }
        } catch (error) {
            console.error("Ошибка:", error);
            tagStatus.textContent = "Ошибка связи";
        }
    });
});
