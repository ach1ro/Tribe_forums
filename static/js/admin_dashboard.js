// Логика удаления форума
let forumToDelete = null;

function openDeleteModal(id, name) {
    forumToDelete = id;
    document.getElementById('modalForumName').textContent = name;
    document.getElementById('deleteModal').classList.remove('hidden');
}

function closeModal() {
    document.getElementById('deleteModal').classList.add('hidden');
    forumToDelete = null;
}

document.getElementById('confirmDeleteBtn').onclick = async () => {
    if (!forumToDelete) return;
    try {
        const response = await fetch(`/admin/forums/${forumToDelete}`, { method: 'DELETE' });
        if (response.ok) {
            window.location.reload();
        } else {
            const data = await response.json();
            alert(data.detail || "Ошибка при удалении форума");
        }
    } catch (error) {
        alert("Не удалось связаться с сервером");
    }
};

// Логика блокировки/разблокировки пользователя
async function toggleUserStatus(userId) {
    try {
        const res = await fetch(`/admin/users/${userId}/toggle-status`, { method: 'POST' });
        if (res.ok) {
            window.location.reload();
        } else {
            const data = await res.json();
            alert(data.detail || "Ошибка при изменении статуса");
        }
    } catch (error) {
        alert("Не удалось связаться с сервером");
    }
}

// Логика изменения роли пользователя
async function changeUserRole(userId, newRole) {
    try {
        const formData = new FormData();
        formData.append('role', newRole);

        const res = await fetch(`/admin/users/${userId}/change-role`, {
            method: 'POST',
            body: formData
        });

        if (res.ok) {
            window.location.reload();
        } else {
            const data = await res.json();
            alert(data.detail || "Ошибка при изменении роли");
            window.location.reload();
        }
    } catch (error) {
        alert("Не удалось связаться с сервером");
        window.location.reload();
    }
}

document.addEventListener('DOMContentLoaded', () => {
    // --- Поиск по форумам ---
    const forumSearchInput = document.getElementById('forumSearch');
    if (forumSearchInput) {
        forumSearchInput.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase().trim();
            const rows = document.querySelectorAll('.forum-row');
            const noMatchRow = document.getElementById('noForumsMatchRow');
            let hasVisibleRows = false;

            rows.forEach(row => {
                const title = row.querySelector('.forum-title')?.textContent.toLowerCase() || '';
                const category = row.querySelector('.forum-category')?.textContent.toLowerCase() || '';

                if (title.includes(searchTerm) || category.includes(searchTerm)) {
                    row.style.display = '';
                    hasVisibleRows = true;
                } else {
                    row.style.display = 'none';
                }
            });

            if (noMatchRow) {
                noMatchRow.style.display = hasVisibleRows || rows.length === 0 ? 'none' : '';
            }
        });
    }

    // --- Поиск по пользователям ---
    const userSearchInput = document.getElementById('userSearch');
    if (userSearchInput) {
        userSearchInput.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase().trim();
            const rows = document.querySelectorAll('.user-row');
            const noMatchRow = document.getElementById('noUsersMatchRow');
            let hasVisibleRows = false;

            rows.forEach(row => {
                const name = row.querySelector('.user-name')?.textContent.toLowerCase() || '';
                const tag = row.querySelector('.user-tag')?.textContent.toLowerCase() || '';
                const email = row.querySelector('.user-email')?.textContent.toLowerCase() || '';

                if (name.includes(searchTerm) || tag.includes(searchTerm) || email.includes(searchTerm)) {
                    row.style.display = '';
                    hasVisibleRows = true;
                } else {
                    row.style.display = 'none';
                }
            });

            if (noMatchRow) {
                noMatchRow.style.display = hasVisibleRows || rows.length === 0 ? 'none' : '';
            }
        });
    }
});