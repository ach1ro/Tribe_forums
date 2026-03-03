/**
 * Функция для вступления или выхода из племени
 * @param {number} forumId - ID форума
 * @param {string} action - 'follow' или 'unfollow'
 */
async function toggleFollow(forumId, action) {
    // Находим кнопку, чтобы временно отключить её (защита от спам-кликов)
    const btn = event.currentTarget;
    const originalText = btn.innerText;

    try {
        btn.disabled = true;

        const response = await fetch(`/forum/${forumId}/${action}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        // Если сервер вернул 401 (Unauthorized), отправляем на логин
        if (response.status === 401) {
            window.location.href = '/auth/login';
            return;
        }

        const data = await response.json();

        if (response.ok) {
            // Перезагружаем страницу, чтобы обновить состояние кнопок и счетчик участников
            // (В будущем здесь можно менять DOM динамически без перезагрузки)
            window.location.reload();
        } else {
            alert(data.detail || "Произошла ошибка");
            btn.disabled = false;
        }
    } catch (error) {
        console.error("Ошибка запроса:", error);
        alert("Не удалось связаться с сервером");
        btn.disabled = false;
    }
}