// ============================================
// MÓDULO DE AUTENTICACIÓN
// ============================================
// Maneja toda la lógica de autenticación: login, registro, recuperación de contraseña
// Este módulo se carga en páginas de autenticación

/**
 * Clase para manejar formularios de autenticación
 */
class AuthManager {
    constructor() {
        this.forms = {
            login: document.getElementById('loginForm'),
            register: document.getElementById('registerForm'),
            forgotPassword: document.getElementById('forgotPasswordForm'),
            resetConfirm: document.getElementById('resetConfirmForm')
        };
    }

    /**
     * Inicializa el módulo de autenticación
     */
    init() {
        // Inicializar según el formulario presente en la página
        if (this.forms.login) {
            this.initLogin();
        }
        if (this.forms.register) {
            this.initRegister();
        }
        if (this.forms.forgotPassword) {
            this.initForgotPassword();
        }
        if (this.forms.resetConfirm) {
            this.initResetConfirm();
        }
    }

    // ============================================
    // LOGIN
    // ============================================

    /**
     * Inicializa el formulario de login
     */
    initLogin() {
        this.forms.login.addEventListener('submit', (e) => {
            e.preventDefault();
            const formData = new FormData(this.forms.login);
            const data = Object.fromEntries(formData.entries());

            // Obtener URLs desde APP_CONFIG
            const loginUrl = window.APP_CONFIG?.urls?.apiLogin || '/api/login/';
            const dashboardUrl = window.APP_CONFIG?.urls?.dashboard || '/dashboard/';

            postData(loginUrl, data, 'loginError', dashboardUrl);
        });
    }

    // ============================================
    // REGISTRO
    // ============================================

    /**
     * Inicializa el formulario de registro
     */
    initRegister() {
        // Setup password toggles
        this.setupPasswordToggle('password', 'togglePassword', 'eyeIcon', 'eyeSlashIcon');
        this.setupPasswordToggle('confirmPassword', 'toggleConfirmPassword', 'eyeIconConfirm', 'eyeSlashIconConfirm');

        // Password validation en tiempo real
        const passwordInput = document.getElementById('password');
        const confirmPasswordInput = document.getElementById('confirmPassword');

        if (passwordInput && confirmPasswordInput) {
            passwordInput.addEventListener('input', () => this.validatePasswords());
            confirmPasswordInput.addEventListener('input', () => this.validatePasswords());
        }

        // Form submission
        this.forms.register.addEventListener('submit', (e) => {
            e.preventDefault();

            // Validar que las contraseñas coincidan
            if (!this.validatePasswords()) {
                return;
            }

            const data = Object.fromEntries(new FormData(this.forms.register).entries());
            // Remover confirmPassword ya que no se necesita en la API
            delete data.confirmPassword;

            // Obtener URLs desde APP_CONFIG
            const registerUrl = window.APP_CONFIG?.urls?.apiRegister || '/api/register/';
            const loginUrl = window.APP_CONFIG?.urls?.login || '/accounts/login/';

            postData(registerUrl, data, 'registerError', loginUrl);
        });
    }

    /**
     * Configura el toggle de visibilidad de contraseña
     * @param {string} inputId - ID del input de contraseña
     * @param {string} toggleBtnId - ID del botón toggle
     * @param {string} eyeIconId - ID del icono de ojo
     * @param {string} eyeSlashIconId - ID del icono de ojo tachado
     */
    setupPasswordToggle(inputId, toggleBtnId, eyeIconId, eyeSlashIconId) {
        const input = document.getElementById(inputId);
        const toggleBtn = document.getElementById(toggleBtnId);
        const eyeIcon = document.getElementById(eyeIconId);
        const eyeSlashIcon = document.getElementById(eyeSlashIconId);

        if (!input || !toggleBtn || !eyeIcon || !eyeSlashIcon) {
            return;
        }

        toggleBtn.addEventListener('click', function () {
            if (input.type === 'password') {
                input.type = 'text';
                eyeIcon.classList.add('hidden');
                eyeSlashIcon.classList.remove('hidden');
            } else {
                input.type = 'password';
                eyeIcon.classList.remove('hidden');
                eyeSlashIcon.classList.add('hidden');
            }
        });
    }

    /**
     * Valida que las contraseñas coincidan
     * @returns {boolean} true si coinciden, false si no
     */
    validatePasswords() {
        const password = document.getElementById('password')?.value || '';
        const confirmPassword = document.getElementById('confirmPassword')?.value || '';
        const errorElement = document.getElementById('passwordMatchError');

        if (!errorElement) return true;

        if (password !== confirmPassword && confirmPassword !== '') {
            errorElement.classList.remove('hidden');
            return false;
        } else {
            errorElement.classList.add('hidden');
            return true;
        }
    }

    // ============================================
    // RECUPERACIÓN DE CONTRASEÑA
    // ============================================

    /**
     * Inicializa el formulario de recuperación de contraseña
     */
    initForgotPassword() {
        this.forms.forgotPassword.addEventListener('submit', (e) => {
            e.preventDefault();
            const data = Object.fromEntries(new FormData(this.forms.forgotPassword).entries());

            // Obtener URLs desde APP_CONFIG
            const resetUrl = window.APP_CONFIG?.urls?.apiPasswordReset || '/api/password-reset/';
            const loginUrl = window.APP_CONFIG?.urls?.login || '/accounts/login/';

            postData(resetUrl, data, 'forgotError', loginUrl);
        });
    }

    /**
     * Inicializa el formulario de confirmación de reset de contraseña
     */
    initResetConfirm() {
        this.forms.resetConfirm.addEventListener('submit', (e) => {
            e.preventDefault();
            const formData = new FormData(this.forms.resetConfirm);
            const data = Object.fromEntries(formData.entries());

            // Validar que las contraseñas coincidan
            if (data.new_password !== data.confirm_password) {
                const errorDiv = document.getElementById('resetError');
                if (errorDiv) {
                    errorDiv.textContent = 'Las contraseñas no coinciden.';
                    errorDiv.classList.remove('hidden');
                }
                return;
            }

            // Obtener uid y token de la URL
            const urlParams = new URLSearchParams(window.location.search);
            data.uid = urlParams.get('uid');
            data.token = urlParams.get('token');

            if (!data.uid || !data.token) {
                const errorDiv = document.getElementById('resetError');
                if (errorDiv) {
                    errorDiv.textContent = 'Enlace de restablecimiento inválido o incompleto.';
                    errorDiv.classList.remove('hidden');
                }
                return;
            }

            // Obtener URLs desde APP_CONFIG
            const resetConfirmUrl = window.APP_CONFIG?.urls?.apiResetConfirm || '/api/reset-confirm/';
            const loginUrl = window.APP_CONFIG?.urls?.login || '/accounts/login/';

            postData(resetConfirmUrl, data, 'resetError', loginUrl);
        });
    }
}

// ============================================
// INICIALIZACIÓN
// ============================================

/**
 * Función de inicialización expuesta globalmente
 * Llamada desde app.js cuando el DOM está listo
 */
window.initAuth = function () {
    const authManager = new AuthManager();
    authManager.init();

    if (window.APP_CONFIG?.debug) {
        console.log('✅ Auth module initialized');
    }
};
