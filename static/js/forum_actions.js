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

// --- Логика авто-расширения и счетчика для постов на форуме ---
document.addEventListener('DOMContentLoaded', () => {
    const postTextarea = document.getElementById('post-textarea');
    const postCounter = document.getElementById('post-counter');

    if (postTextarea && postCounter) {
        const updatePostTextarea = () => {
            // 1. Авто-расширение
            postTextarea.style.height = 'auto';
            postTextarea.style.height = postTextarea.scrollHeight + 'px';

            // 2. Счетчик
            const current = postTextarea.value.length;
            const max = parseInt(postTextarea.getAttribute('maxlength')) || 4000;
            postCounter.textContent = `${current} / ${max}`;

            // Цветовая индикация
            if (current >= max) {
                postCounter.className = 'absolute bottom-3 right-4 text-xs font-medium text-red-500 transition-colors';
            } else if (current > max * 0.9) {
                postCounter.className = 'absolute bottom-3 right-4 text-xs font-medium text-yellow-500 transition-colors';
            } else {
                postCounter.className = 'absolute bottom-3 right-4 text-xs font-medium text-gray-500 transition-colors';
            }
        };

        // Вешаем слушатель на ввод текста
        postTextarea.addEventListener('input', updatePostTextarea);

        // Вызываем один раз при загрузке (если страница перезагрузилась и текст остался)
        updatePostTextarea();
    }
});

// --- Логика авто-расширения и счетчика для КОММЕНТАРИЕВ ---
document.addEventListener('DOMContentLoaded', () => {
    const commentTextarea = document.getElementById('comment-textarea');
    const commentCounter = document.getElementById('comment-counter');

    if (commentTextarea && commentCounter) {
        const updateCommentTextarea = () => {
            // 1. Авто-расширение
            commentTextarea.style.height = 'auto';
            commentTextarea.style.height = commentTextarea.scrollHeight + 'px';

            // 2. Счетчик
            const current = commentTextarea.value.length;
            const max = parseInt(commentTextarea.getAttribute('maxlength')) || 4000;
            commentCounter.textContent = `${current} / ${max}`;

            // Цветовая индикация
            if (current >= max) {
                commentCounter.className = 'absolute bottom-3 right-4 text-xs font-medium text-red-500 transition-colors';
            } else if (current > max * 0.9) {
                commentCounter.className = 'absolute bottom-3 right-4 text-xs font-medium text-yellow-500 transition-colors';
            } else {
                commentCounter.className = 'absolute bottom-3 right-4 text-xs font-medium text-gray-500 transition-colors';
            }
        };

        // Вешаем слушатель на ввод текста
        commentTextarea.addEventListener('input', updateCommentTextarea);

        // Вызываем один раз при загрузке
        updateCommentTextarea();
    }
});