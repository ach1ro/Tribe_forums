document.addEventListener('DOMContentLoaded', () => {
    const tagInput = document.getElementById('user_tag');
    const tagStatus = document.getElementById('tag-status');
    const submitBtn = document.querySelector('button[type="submit"]');

    if (tagInput) {
        tagInput.addEventListener('input', async () => {
            let val = tagInput.value;

            // 1. Форматирование: убираем пробелы, ставим #
            val = val.replace(/\s/g, '');
            if (!val.startsWith('#')) {
                val = '#' + val.replace(/#/g, '');
            }
            val = '#' + val.slice(1).replace(/#/g, '');
            tagInput.value = val;

            const textPart = val.slice(1); // текст после #

            // Если пусто (только #)
            if (textPart.length === 0) {
                tagStatus.textContent = "";
                tagInput.classList.remove('border-red-500', 'border-green-500/30');
                if (submitBtn) submitBtn.disabled = true;
                return;
            }

            // 2. ПРОВЕРКА ДЛИНЫ (минимум 3 символа после #)
            if (textPart.length < 3) {
                tagStatus.textContent = "✕ Минимум 3 символа";
                tagStatus.className = "absolute right-4 top-4 text-xs text-red-500 font-medium";
                tagInput.classList.add('border-red-500');
                tagInput.classList.remove('border-green-500/30');
                if (submitBtn) submitBtn.disabled = true;
                return; // Дальше не идем, fetch не вызываем
            }

            // 3. ПРОВЕРКА УНИКАЛЬНОСТИ
            try {
                // Пока ждем ответа, можно показать статус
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
                console.error("Ошибка проверки тега:", error);
            }
        });
    }

    // --- Логика Счетчика Био (оставляем как была) ---
    const bioTextarea = document.querySelector('textarea[name="bio"]');
    if (bioTextarea) {
        let counter = document.getElementById('bio-counter');
        if (!counter) {
            counter = document.createElement('div');
            counter.id = 'bio-counter';
            counter.className = 'text-right text-xs mt-1 text-gray-500 transition-colors';
            bioTextarea.parentNode.appendChild(counter);
        }

        const updateCounter = () => {
            const current = bioTextarea.value.length;
            const max = 200;
            counter.textContent = `${current} / ${max}`;
            if (current >= max) {
                counter.className = 'text-right text-xs mt-1 text-red-500';
            } else if (current > max * 0.8) {
                counter.className = 'text-right text-xs mt-1 text-yellow-500';
            } else {
                counter.className = 'text-right text-xs mt-1 text-gray-500';
            }
        };
        bioTextarea.addEventListener('input', updateCounter);
        updateCounter();
    }
});



// --- Логика предпросмотра аватара в профиле---


const avatarInput = document.querySelector('input[name="avatar"]');
const container = document.getElementById('avatar-container');

if (avatarInput && container) {
    avatarInput.addEventListener('change', function() {
        const file = this.files[0];
        if (file) {
            const reader = new FileReader();

            reader.onload = function(e) {
                // Очищаем контейнер и вставляем новое изображение
                container.innerHTML = `<img src="${e.target.result}" class="w-full h-full object-cover">`;
            }

            reader.readAsDataURL(file);
        }
    });
}

