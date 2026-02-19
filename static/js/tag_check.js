document.addEventListener('DOMContentLoaded', () => {
    const tagInput = document.getElementById('user_tag');
    const tagStatus = document.getElementById('tag-status');

    if (!tagInput) return;

    tagInput.addEventListener('input', async () => {
        let val = tagInput.value;

        // Начинаем проверку, если введено хотя бы 2 символа
        if (val.length < 2) {
            tagStatus.textContent = "";
            return;
        }

        try {
            const response = await fetch(`/auth/check-tag?tag=${encodeURIComponent(val)}`);
            const data = await response.json();

            if (data.available) {
                tagStatus.textContent = "✓ Свободен";
                tagStatus.className = "absolute right-4 top-4 text-xs text-green-500 font-medium";
                tagInput.classList.remove('border-red-500');
                tagInput.classList.add('border-green-500/30');
            } else {
                tagStatus.textContent = "✕ Занят";
                tagStatus.className = "absolute right-4 top-4 text-xs text-red-500 font-medium";
                tagInput.classList.remove('border-green-500/30');
                tagInput.classList.add('border-red-500');
            }
        } catch (error) {
            console.error("Ошибка проверки тега:", error);
        }
    });
});