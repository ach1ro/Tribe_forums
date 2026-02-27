document.addEventListener('DOMContentLoaded', () => {
    const codeInput = document.getElementById('verification-code');

    if (codeInput) {
        codeInput.addEventListener('input', (e) => {
            // 1. Оставляем только цифры с помощью регулярного выражения
            let value = e.target.value.replace(/\D/g, '');

            // 2. Ограничиваем длину (на случай вставки длинного текста)
            if (value.length > 6) {
                value = value.slice(0, 6);
            }

            // 3. Возвращаем чистый результат в поле
            e.target.value = value;
        });

        // Блокируем вставку (paste) не-цифр
        codeInput.addEventListener('paste', (e) => {
            const pasteData = e.clipboardData.getData('text');
            if (!/^\d+$/.test(pasteData)) {
                // Если вставляют не только цифры — можно либо очистить,
                // либо дать скрипту выше (input) все исправить автоматически.
            }
        });
    }
});