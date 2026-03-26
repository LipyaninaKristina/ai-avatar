import streamlit as st
from gradio_client import Client, file
import time
import os
import base64

# ==========================================
# 1. НАЛАШТУВАННЯ
# ==========================================
# ВАЖЛИВО: Сюди треба вставляти посилання з Colab!
COLAB_URL = "https://xxxxxx.gradio.live" 

# Налаштування сторінки
st.set_page_config(page_title="AI Аватар", page_icon="🤖", layout="centered")

# Створюємо пустий файл для зразка голосу, якщо ви забули його завантажити на GitHub
# (щоб програма не видавала помилку при відправці запиту)
if not os.path.exists("voice_sample.wav"):
    with open("voice_sample.wav", "wb") as f:
        f.write(b"")

# ==========================================
# 2. ДИЗАЙН (CSS для пульсації картинки)
# ==========================================
st.markdown("""
<style>
    .avatar-static {
        border-radius: 50%;
        width: 300px;
        height: 300px;
        object-fit: cover;
        box-shadow: 0 4px 15px rgba(0,0,0,0.5);
        margin: 0 auto;
        display: block;
        transition: all 0.3s ease;
    }
    .avatar-talking {
        border-radius: 50%;
        width: 300px;
        height: 300px;
        object-fit: cover;
        box-shadow: 0 0 40px #00FFAA;
        margin: 0 auto;
        display: block;
        animation: pulse 0.5s infinite alternate;
    }
    @keyframes pulse {
        0% { transform: scale(1); }
        100% { transform: scale(1.05); }
    }
    /* Ховаємо стандартний аудіоплеєр, щоб не псував дизайн */
    audio {
        width: 100%;
        margin-top: 20px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🎙️ AI Аватар")
st.write("Натисніть на мікрофон нижче, щоб задати питання!")

# ==========================================
# 3. ІНТЕРФЕЙС ТА ЛОГІКА
# ==========================================

# Зберігаємо історію розмов
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Контейнер для Аватара (Фотографії)
avatar_container = st.empty()

# Перевіряємо, чи є фото. Якщо немає - показуємо помилку
if not os.path.exists("avatar.jpg"):
    st.error("❌ Не знайдено файл 'avatar.jpg'! Будь ласка, завантажте ваше фото на GitHub.")
    st.stop()

# Відображаємо статичне фото на початку
with open("avatar.jpg", "rb") as img_file:
    b64_img = base64.b64encode(img_file.read()).decode()
    avatar_container.markdown(f'<img src="data:image/jpeg;base64,{b64_img}" class="avatar-static">', unsafe_allow_html=True)

st.markdown("---")

# Віджет мікрофона
audio_bytes = st.audio_input("Ваше голосове повідомлення:")

if audio_bytes:
    # 1. Зберігаємо аудіо користувача у файл
    with open("user_mic.wav", "wb") as f:
        f.write(audio_bytes)
    
    st.info("⏳ Відправляю запит у мозок (Colab)... Зачекайте кілька секунд.")
    
    try:
        # 2. Підключення до Colab
        client = Client(COLAB_URL)
        
        # Викликаємо API
        result = client.predict(
            file("user_mic.wav"),
            file("voice_sample.wav"), 
            file("avatar.jpg"),       
            api_name="/predict"
        )
        
        text_reply = result[0]
        bot_audio_path = result[1]

        # Додаємо в історію
        st.session_state.chat_history.append({"user": "🎤 Голосове повідомлення", "bot": text_reply})

        # 3. АНІМАЦІЯ РОЗМОВИ
        # Міняємо клас картинки на "avatar-talking" (вона почне світитись і пульсувати)
        avatar_container.markdown(f'<img src="data:image/jpeg;base64,{b64_img}" class="avatar-talking">', unsafe_allow_html=True)
        
        # 4. Виводимо текст і плеєр з відповіддю
        st.success(f"🤖 Аватар: {text_reply}")
        st.audio(bot_audio_path, format="audio/wav", autoplay=True) 
        
        # Даємо час програти аудіо (5 секунд), перш ніж вимкнути анімацію
        time.sleep(5) 
        
        # Повертаємо статичну картинку
        avatar_container.markdown(f'<img src="data:image/jpeg;base64,{b64_img}" class="avatar-static">', unsafe_allow_html=True)
        st.rerun() 

    except Exception as e:
        st.error(f"❌ Помилка з'єднання з Colab! Перевірте, чи працює Colab і чи правильне посилання COLAB_URL. Деталі: {e}")

# Вивід історії розмови
if st.session_state.chat_history:
    with st.expander("Історія розмови", expanded=False):
        for chat in st.session_state.chat_history:
            st.markdown(f"**Ви:** {chat['user']}")
            st.markdown(f"**Аватар:** {chat['bot']}")
            st.markdown("---")
