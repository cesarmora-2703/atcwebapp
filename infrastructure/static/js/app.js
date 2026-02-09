// ============================================
// CLEAN ARCHITECTURE APP - MASTER JS FILE
// ============================================
// Este archivo contiene funciones globales y utilidades compartidas
// por toda la aplicación. Se carga en base.html y está disponible
// en todas las páginas.

// ============================================
// UTILIDADES GLOBALES
// ============================================

/**
 * Obtiene el valor de una cookie por nombre
 * @param {string} name - Nombre de la cookie
 * @returns {string|null} Valor de la cookie o null si no existe
 */
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

/**
 * Envía datos POST a una URL con manejo de errores y estados de UI
 * @param {string} url - URL destino
 * @param {Object} data - Datos a enviar (se convertirán a JSON)
 * @param {string} errorElementId - ID del elemento donde mostrar errores
 * @param {string} successRedirect - URL a la que redirigir en caso de éxito
 */
async function postData(url, data, errorElementId, successRedirect) {
    const btn = document.querySelector('button[type="submit"]');
    const loader = document.querySelector('.loader');
    const errorDiv = document.getElementById(errorElementId);

    // UI States - Deshabilitar botón y mostrar loader
    if (btn) btn.disabled = true;
    if (loader) loader.style.display = 'inline-block';
    if (errorDiv) {
        errorDiv.classList.add('hidden');
        errorDiv.innerText = '';
    }

    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify(data),
            redirect: 'manual'
        });

        let result = {};
        const contentType = response.headers.get("content-type");

        if (contentType && contentType.includes("application/json")) {
            try {
                result = await response.json();
            } catch (e) {
                console.error("Error parsing JSON response:", e);
                result = { error: "Formato de respuesta inválido" };
            }
        } else {
            // No es JSON (posible 500 HTML o 403 Forbidden de ratelimit)
            result = { error: `Error del servidor (${response.status})` };
            if (response.status === 403) {
                result.error = "Demasiados intentos. Por favor espera un momento.";
            }
        }

        if (response.ok) {
            if (successRedirect) {
                window.location.href = successRedirect;
            } else {
                alert(result.message || 'Success!');
                const loginUrl = window.APP_CONFIG?.urls?.login || '/accounts/login/';
                if (url.includes('register')) {
                    window.location.href = loginUrl;
                }
            }
        } else {
            const errorMessage = result.error || 'Algo salió mal';
            if (errorDiv) {
                errorDiv.innerText = errorMessage;
                errorDiv.classList.remove('hidden');
            } else {
                alert(errorMessage);
            }
        }
    } catch (error) {
        console.error("Network or script error:", error);
        const errorMessage = 'Error de conexión';
        if (errorDiv) {
            errorDiv.innerText = errorMessage;
            errorDiv.classList.remove('hidden');
        } else {
            alert(errorMessage);
        }
    } finally {
        if (btn) btn.disabled = false;
        if (loader) loader.style.display = 'none';
    }
}

// ============================================
// COMPONENTES GLOBALES
// ============================================

/**
 * Inicializa el menú móvil (hamburger menu)
 * Maneja el toggle del menú y el cambio de iconos
 */
function initMobileMenu() {
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    const mobileMenu = document.getElementById('mobile-menu');

    if (mobileMenuBtn && mobileMenu) {
        mobileMenuBtn.addEventListener('click', () => {
            const isExpanded = mobileMenuBtn.getAttribute('aria-expanded') === 'true';
            mobileMenuBtn.setAttribute('aria-expanded', !isExpanded);

            // Toggle menú visibility
            mobileMenu.classList.toggle('hidden');

            // Toggle Icons (Hamburger <-> Close)
            const hamburgerIcon = mobileMenuBtn.querySelector('.hamburger-icon');
            const closeIcon = mobileMenuBtn.querySelector('.close-icon');

            if (hamburgerIcon && closeIcon) {
                hamburgerIcon.classList.toggle('hidden');
                closeIcon.classList.toggle('hidden');
            }
        });
    }
}

/**
 * Maneja el proceso de logout
 * Envía petición POST al endpoint de logout y redirige al login
 */
async function handleLogout() {
    try {
        // Obtener URLs desde APP_CONFIG
        const logoutUrl = window.APP_CONFIG?.urls?.logout || '/accounts/api/logout/';
        const loginUrl = window.APP_CONFIG?.urls?.login || '/accounts/login/';

        await fetch(logoutUrl, {
            method: 'POST',
            headers: { 'X-CSRFToken': getCookie('csrftoken') }
        });
        window.location.href = loginUrl;
    } catch (error) {
        console.error('Logout failed', error);
        alert('Error cerrando sesión');
    }
}

/**
 * Inicializa los botones de logout (desktop y móvil)
 */
function initLogout() {
    // Lógica de Logout Global (Desktop)
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', handleLogout);
    }

    // Lógica de Logout Móvil
    const mobileLogoutBtn = document.getElementById('mobileLogoutBtn');
    if (mobileLogoutBtn) {
        mobileLogoutBtn.addEventListener('click', handleLogout);
    }
}

// ============================================
// INICIALIZACIÓN
// ============================================

/**
 * Inicialización principal de la aplicación
 * Se ejecuta cuando el DOM está completamente cargado
 */
document.addEventListener('DOMContentLoaded', async () => {
    // Inicializar componentes globales
    initMobileMenu();
    initLogout();

    // Llamar inicializadores de módulos si existen
    // Estos se definen en archivos específicos de cada feature

    // IMPORTANTE: Primero inicializar ubicaciones, ya que otros módulos pueden depender de ellas
    if (typeof window.initLocations === 'function') {
        await window.initLocations();
    }

    if (typeof window.initCustomerForm === 'function') {
        window.initCustomerForm();
    }

    if (typeof window.initAuth === 'function') {
        window.initAuth();
    }
    if (typeof window.initCustomerList === 'function') {
        window.initCustomerList();
    }
    if (typeof window.initCustomerDetail === 'function') {
        window.initCustomerDetail();
    }

    // Log de confirmación (solo en desarrollo)
    if (window.APP_CONFIG?.debug) {
        console.log('✅ App.js initialized');
        console.log('📦 APP_CONFIG:', window.APP_CONFIG);
    }
});
