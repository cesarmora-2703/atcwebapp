// ============================================
// MÓDULO DE FORMULARIOS DE CLIENTES
// ============================================
// Maneja la lógica de creación y edición de clientes
// Este módulo depende de locations.js para la cascada de ubicaciones

/**
 * Clase para manejar formularios de clientes
 */
class CustomerFormManager {
    constructor(config) {
        this.mode = config.mode; // 'create' o 'edit'
        this.formId = config.formId;
        this.customerId = config.customerId || null;
        this.form = document.getElementById(this.formId);
    }

    /**
     * Inicializa el módulo de formularios
     */
    async init() {
        if (!this.form) {
            console.warn('⚠️ Formulario de cliente no encontrado');
            return;
        }

        // Si es modo edición, cargar datos del cliente
        if (this.mode === 'edit' && this.customerId) {
            await this.loadCustomerData();
        }

        // Configurar event listener del formulario
        this.setupFormSubmit();
    }

    /**
     * Carga los datos del cliente para edición
     */
    async loadCustomerData() {
        try {
            const response = await fetch(`/customers/api/customers/detail/${this.customerId}/`);

            if (response.ok) {
                const customer = await response.json();
                this.fillForm(customer);
            } else {
                const data = await response.json();
                this.showError(data.error || 'No se pudo cargar la información del cliente.');
            }
        } catch (error) {
            console.error('Error loading customer:', error);
            this.showError('Ocurrió un error al cargar los datos.');
        }
    }

    /**
     * Llena el formulario con datos del cliente
     * @param {Object} customer - Datos del cliente
     */
    fillForm(customer) {
        // Información básica
        document.getElementById('id_type').value = customer.id_type;
        document.getElementById('id_number').value = customer.id_number;
        document.getElementById('first_name').value = customer.first_name || '';
        document.getElementById('last_name').value = customer.last_name || '';
        document.getElementById('company_name').value = customer.company_name || '';

        // Contacto
        document.getElementById('customer_email').value = customer.customer_email;
        document.getElementById('billing_email').value = customer.billing_email || '';
        document.getElementById('website').value = customer.website || '';
        document.getElementById('phone_1').value = customer.phone_1;
        document.getElementById('phone_2').value = customer.phone_2 || '';

        // Ubicación
        document.getElementById('address').value = customer.location.address;
        document.getElementById('neighborhood').value = customer.location.neighborhood || '';
        document.getElementById('locality').value = customer.location.locality || '';
        document.getElementById('postal_zone').value = customer.location.postal_zone || '';

        // Pre-cargar ubicaciones usando el LocationsManager
        if (window.locationsManager) {
            window.locationsManager.preloadData({
                country_id: customer.country_id,
                department_id: customer.department_id,
                city_id: customer.city_id
            });
        }
    }

    /**
     * Configura el event listener para el envío del formulario
     */
    setupFormSubmit() {
        this.form.addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleSubmit();
        });
    }

    /**
     * Maneja el envío del formulario
     */
    async handleSubmit() {
        const formData = new FormData(this.form);

        // Construir el objeto de datos
        const data = {
            id_type: formData.get('id_type'),
            id_number: formData.get('id_number'),
            first_name: formData.get('first_name'),
            last_name: formData.get('last_name'),
            company_name: formData.get('company_name'),
            customer_email: formData.get('customer_email'),
            billing_email: formData.get('billing_email') || formData.get('customer_email'),
            phone_1: formData.get('phone_1'),
            phone_2: formData.get('phone_2'),
            website: formData.get('website'),
            country_id: formData.get('country_id'),
            location: {
                address: formData.get('address'),
                city: formData.get('city'),
                neighborhood: formData.get('neighborhood'),
                locality: formData.get('locality'),
                postal_zone: formData.get('postal_zone')
            }
        };

        // Determinar URL según el modo
        let url;
        if (this.mode === 'create') {
            url = window.APP_CONFIG?.urls?.createCustomer || '/customers/api/customers/create/';
        } else {
            url = `/customers/api/customers/update/${this.customerId}/`;
        }

        // Obtener URL de redirección
        const redirectUrl = window.APP_CONFIG?.urls?.customerList || '/customers/';

        // Usar la función global postData
        if (typeof postData === 'function') {
            postData(url, data, 'formError', redirectUrl);
        } else {
            console.error('postData function not found');
        }
    }

    /**
     * Muestra un mensaje de error
     * @param {string} message - Mensaje de error
     */
    showError(message) {
        const errorDiv = document.getElementById('formError');
        if (errorDiv) {
            errorDiv.textContent = message;
            errorDiv.classList.remove('hidden');
        }
    }
}

// ============================================
// INICIALIZACIÓN
// ============================================

/**
 * Función de inicialización expuesta globalmente
 * Llamada desde app.js cuando el DOM está listo
 */
window.initCustomerForm = function () {
    // Verificar si existe configuración de página
    if (!window.PAGE_CONFIG) {
        return; // No hay configuración, no inicializar
    }

    const formManager = new CustomerFormManager(window.PAGE_CONFIG);
    formManager.init();

    if (window.APP_CONFIG?.debug) {
        console.log('✅ Customer form module initialized', window.PAGE_CONFIG);
    }
};
