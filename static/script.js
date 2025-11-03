// script.js

// --- DOM Элементы ---
// Экраны
const authContainer = document.getElementById('auth-container');
const appContainer = document.getElementById('app-container');

// Формы аутентификации
const loginForm = document.getElementById('login-form');
const registerForm = document.getElementById('register-form');
const loginBtn = document.getElementById('login-btn');
const registerBtn = document.getElementById('register-btn');
const authError = document.getElementById('auth-error');

// Сайдбар
const myProfileAvatar = document.getElementById('my-profile-avatar');
const myProfileUsername = document.getElementById('my-profile-username');
const userList = document.getElementById('user-list');
const editProfileBtn = document.getElementById('edit-profile-btn');
const logoutBtn = document.getElementById('logout-btn');

// Область чата
const messagesList = document.getElementById('messages-list');
const messageForm = document.getElementById('message-form');
const messageInput = document.getElementById('message-input');

// Модальное окно
const profileModal = document.getElementById('profile-modal');
const modalCloseBtn = document.getElementById('modal-close-btn');
const profileEditForm = document.getElementById('profile-edit-form');
const profileUsernameInput = document.getElementById('profile-username');
const profileFirstNameInput = document.getElementById('profile-first-name');
const profileLastNameInput = document.getElementById('profile-last-name');
const profileBirthdayInput = document.getElementById('profile-birthday');
const profileModalAvatar = document.getElementById('profile-modal-avatar');
const avatarUploadInput = document.getElementById('avatar-upload');


// --- Глобальное состояние ---
let currentUser = null;
let socket = null;

// --- Инициализация ---
document.addEventListener('DOMContentLoaded', () => {
    const token = localStorage.getItem('accessToken');
    if (token) {
        initApp(token); // Если есть токен, сразу запускаем приложение
    }
});


// --- Логика аутентификации ---
async function handleLogin(event) {
    const username = document.getElementById('login-username').value;
    const password = document.getElementById('login-password').value;

    if (!username || !password) {
        authError.textContent = "Пожалуйста, введите имя и пароль.";
        return;
    }

    const formData = new URLSearchParams({ username, password });

    try {
        const response = await fetch('/api/v1/users/login', {
            method: 'POST',
            body: formData,
        });
        if (!response.ok) throw new Error('Неверное имя пользователя или пароль.');

        const data = await response.json();
        const token = data.access_token;
        localStorage.setItem('accessToken', token);
        initApp(token);
    } catch (error) {
        authError.textContent = error.message;
    }
}

async function handleRegister(event) {
    const username = document.getElementById('register-username').value;
    const password = document.getElementById('register-password').value;

    if (!username || !password) {
        authError.textContent = "Пожалуйста, заполните все поля для регистрации.";
        return; // Прерываем выполнение функции
    }

    try {
        const response = await fetch('/api/v1/users/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password }),
        });
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Ошибка регистрации.');
        }
        alert('Регистрация успешна! Теперь вы можете войти.');
        authError.textContent = '';
    } catch (error) {
        authError.textContent = error.message;
    }
}

// --- Основная логика приложения ---
async function initApp(token) {
    showApp();

    // 1. Получаем данные о себе и всех пользователях параллельно
    const [meResponse, usersResponse, messagesResponse] = await Promise.all([
        fetch('/api/v1/users/me', { headers: { 'Authorization': `Bearer ${token}` } }),
        fetch('/api/v1/users/get', { headers: { 'Authorization': `Bearer ${token}` } }),
        fetch('/api/v1/messages/get', { headers: { 'Authorization': `Bearer ${token}` } })
    ]);

    if (!meResponse.ok) { // Если токен невалидный, выходим
        logout();
        return;
    }

    currentUser = await meResponse.json();
    const users = await usersResponse.json();
    const messages = await messagesResponse.json();

    // 2. Рендерим интерфейс
    renderMyProfile(currentUser);
    renderUserList(users);

    messagesList.innerHTML = ''; // Очищаем старые сообщения
    messages.forEach(renderMessage); // Рендерим историю
    scrollToBottom();

    // 3. Подключаемся к WebSocket
    connectWebSocket(token);
}

function logout() {
    localStorage.removeItem('accessToken');
    if (socket) socket.close();
    currentUser = null;
    window.location.reload();
}

// --- Логика WebSocket ---
function connectWebSocket(token) {
    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${wsProtocol}//${window.location.host}/api/v1/chats/ws?token=${token}`;

    socket = new WebSocket(wsUrl);

    socket.onmessage = (event) => {
        const message = JSON.parse(event.data);
        renderMessage(message);
        scrollToBottom();
    };

    socket.onclose = () => console.log("WebSocket соединение закрыто.");
    socket.onerror = (error) => console.error("Ошибка WebSocket:", error);
}

// --- Функции рендеринга UI ---
function showApp() {
    authContainer.classList.add('hidden');
    appContainer.classList.remove('hidden');
}

function renderMyProfile(user) {
    const displayName = (user.first_name || user.last_name)
        ? `${user.first_name || ''} ${user.last_name || ''}`.trim()
        : user.username;

    myProfileUsername.textContent = displayName;
    myProfileAvatar.src = user.avatar_url || 'placeholder.png';
}

function renderUserList(users) {
    userList.innerHTML = ''; // Очищаем список
    users.forEach(user => {
        if (currentUser && user.id === currentUser.id) {
            return;
        }
        const userElement = document.createElement('div');
        userElement.classList.add('user-item');
        const avatarUrl = user.avatar_url || 'placeholder.png';
        userElement.innerHTML = `
            <img src="${avatarUrl}" alt="${user.username}'s Avatar" class="avatar">
            <span class="user-item-name">${user.username}</span>
        `;
        userList.appendChild(userElement);
    });
}

function renderMessage(message) {
    const messageWrapper = document.createElement('div');
    messageWrapper.classList.add('message');

    const isOwnMessage = message.user.id === currentUser.id;
    messageWrapper.classList.add(isOwnMessage ? 'own' : 'other');

    const avatarUrl = message.user.avatar_url || 'placeholder.png';

    // --- ФОРМАТИРУЕМ ВРЕМЯ ---
    // Создаем объект Date из строки, которую прислал сервер
    const messageDate = new Date(message.created_at);
    // Форматируем его в локальное время, показывая только часы и минуты
    const messageTime = messageDate.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    // -------------------------

    // Обновляем innerHTML, добавляя блок с временем
    messageWrapper.innerHTML = `
        <img src="${avatarUrl}" alt="Avatar" class="message-avatar">
        <div class="message-content">
            <div class="message-author">${message.user.username}</div>
            <div class="message-text">${message.text}</div>
            <div class="message-time">${messageTime}</div>
        </div>
    `;

    messagesList.appendChild(messageWrapper);
}

function scrollToBottom() {
    messagesList.scrollTop = messagesList.scrollHeight;
}

// --- Логика модального окна профиля ---
function openProfileModal() {
    // Заполняем форму текущими данными пользователя
    profileUsernameInput.value = currentUser.username;
    profileFirstNameInput.value = currentUser.first_name || '';
    profileLastNameInput.value = currentUser.last_name || '';
    // Форматируем дату для input[type=date] (YYYY-MM-DD)
    profileBirthdayInput.value = currentUser.birthday ? currentUser.birthday.split('T')[0] : '';
    profileModalAvatar.src = currentUser.avatar_url || 'placeholder.png';

    profileModal.classList.remove('hidden');
    // Триггерим анимацию появления
    setTimeout(() => profileModal.classList.add('visible'), 10);
}

function closeProfileModal() {
    profileModal.classList.remove('visible');
    // Прячем элемент после завершения анимации
    setTimeout(() => profileModal.classList.add('hidden'), 300);
}

async function handleProfileUpdate(event) {
    event.preventDefault();
    const token = localStorage.getItem('accessToken');
    const file = avatarUploadInput.files[0];
    let avatarId = currentUser.avatar_id;
    let newAvatarUrl = currentUser.avatar_url;

    try {
        // Шаг 1: Если выбран новый файл, загружаем его
        if (file) {
            const formData = new FormData();
            formData.append('file', file);

            const uploadResponse = await fetch('/api/v1/files/upload', {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${token}` },
                body: formData
            });
            if (!uploadResponse.ok) throw new Error('Ошибка загрузки аватара.');
            const fileData = await uploadResponse.json();
            avatarId = fileData.id;
            newAvatarUrl = fileData.file_url;
        }

        // Шаг 2: Обновляем данные профиля, включая все новые поля
        const profileData = {
            first_name: profileFirstNameInput.value,
            last_name: profileLastNameInput.value,
            birthday: profileBirthdayInput.value ? new Date(profileBirthdayInput.value).toISOString() : null,
            avatar_id: avatarId
        };

        const updateResponse = await fetch('/api/v1/users/me', {
            method: 'PUT',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(profileData)
        });
        if (!updateResponse.ok) throw new Error('Ошибка обновления профиля.');

        const updatedUserFromServer = await updateResponse.json();
        currentUser = { ...updatedUserFromServer, avatar_url: newAvatarUrl };

        renderMyProfile(currentUser); // Обновляем сайдбар
        closeProfileModal();

    } catch (error) {
        alert(error.message);
    }
}


// --- Обработчики событий ---
loginBtn.addEventListener('click', handleLogin);
registerBtn.addEventListener('click', handleRegister);
logoutBtn.addEventListener('click', logout);
messageForm.addEventListener('submit', (event) => {
    event.preventDefault();
    const messageText = messageInput.value.trim();
    if (messageText && socket && socket.readyState === WebSocket.OPEN) {
        socket.send(messageText);
        messageInput.value = '';
    }
});
avatarUploadInput.addEventListener('change', () => {
    const file = avatarUploadInput.files[0];
    if (file) {
        // Используем FileReader для чтения файла и отображения превью
        const reader = new FileReader();
        reader.onload = (e) => {
            profileModalAvatar.src = e.target.result;
        };
        reader.readAsDataURL(file);
    }
});

editProfileBtn.addEventListener('click', openProfileModal);
modalCloseBtn.addEventListener('click', closeProfileModal);
profileEditForm.addEventListener('submit', handleProfileUpdate);