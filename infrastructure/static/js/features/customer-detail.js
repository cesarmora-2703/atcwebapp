// ============================================
// MÓDULO DE DETALLE DE CLIENTE
// ============================================
// Maneja la visualización del detalle de un cliente

/**
 * Clase para manejar el detalle de cliente
 */
class CustomerDetailManager {
    constructor(customerId) {
        this.customerId = customerId;
        this.isStaff = window.PAGE_CONFIG?.isStaff || false;
    }

    /**
     * Inicializa el módulo
     */
    async init() {
        await this.loadCustomerDetail();
    }

    /**
     * Carga los detalles del cliente desde la API
     */
    async loadCustomerDetail() {
        try {
            const response = await fetch(`/customers/api/customers/detail/${this.customerId}/`);
            if (!response.ok) throw new Error('No se pudo cargar la información');

            const data = await response.json();
            this.renderDetail(data);

            if (this.isStaff) {
                document.getElementById('adminActions').classList.remove('hidden');
                document.getElementById('editLink').href = `/customers/edit/${this.customerId}/`;
            }
        } catch (error) {
            console.error(error);
            document.getElementById('detailContent').innerHTML = `<div class="p-6 text-red-500 text-center">${error.message}</div>`;
        }
    }

    /**
     * Renderiza el detalle del cliente
     * @param {Object} c - Datos del cliente
     */
    renderDetail(c) {
        document.getElementById('customerTitle').textContent = c.company_name || `${c.first_name} ${c.last_name}`;

        const content = `
            <!-- Sección: Información Básica -->
            <section class="border border-gray-200 rounded-lg p-6 bg-white shadow-sm">
                <div class="mb-4">
                    <h3 class="text-lg leading-6 font-medium text-gray-900">Información Básica</h3>
                    <p class="mt-1 text-sm text-gray-500">Datos de identificación y nombres.</p>
                </div>
                <div class="grid grid-cols-1 gap-y-6 gap-x-4 sm:grid-cols-6 border-t border-gray-100 pt-4">
                    <div class="sm:col-span-2">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Tipo ID</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.id_type}</p>
                    </div>
                    <div class="sm:col-span-4">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Número de ID</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.id_number}</p>
                    </div>
                    <div class="sm:col-span-2">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Nombres</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.first_name || 'N/A'}</p>
                    </div>
                    <div class="sm:col-span-4">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Apellidos</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.last_name || 'N/A'}</p>
                    </div>
                    <div class="sm:col-span-6">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Razón Social</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.company_name || 'N/A'}</p>
                    </div>
                </div>
            </section>

            <!-- Sección: Contacto -->
            <section class="border border-gray-200 rounded-lg p-6 bg-white shadow-sm">
                <div class="mb-4">
                    <h3 class="text-lg leading-6 font-medium text-gray-900">Información de Contacto</h3>
                </div>
                <div class="grid grid-cols-1 gap-y-6 gap-x-4 sm:grid-cols-6 border-t border-gray-100 pt-4">
                    <div class="sm:col-span-3">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Email Contacto</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.customer_email}</p>
                    </div>
                    <div class="sm:col-span-3">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Email Facturacion</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.billing_email || c.customer_email}</p>
                    </div>
                    <div class="sm:col-span-3">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Sitio Web</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.website ? `<a href="${c.website}" class="text-blue-600 hover:underline" target="_blank">${c.website}</a>` : 'N/A'}</p>
                    </div>
                    <div class="sm:col-span-3">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Teléfono Principal</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.phone_1}</p>
                    </div>
                    <div class="sm:col-span-3">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Teléfono Secundario</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.phone_2 || 'N/A'}</p>
                    </div>
                </div>
            </section>

            <!-- Sección: Ubicación -->
            <section class="border border-gray-200 rounded-lg p-6 bg-white shadow-sm">
                <div class="mb-4">
                    <h3 class="text-lg leading-6 font-medium text-gray-900">Ubicación</h3>
                </div>
                <div class="grid grid-cols-1 gap-y-6 gap-x-4 sm:grid-cols-6 border-t border-gray-100 pt-4">
                    <div class="sm:col-span-2">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">País</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.country_id}</p>
                    </div>
                    <div class="sm:col-span-4">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Ciudad / Departamento</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.location.city}, ${c.location.department}</p>
                    </div>
                    <div class="sm:col-span-6">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Dirección</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.location.address}</p>
                    </div>
                    <div class="sm:col-span-2">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Barrio</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.location.neighborhood || 'N/A'}</p>
                    </div>
                    <div class="sm:col-span-2">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Localidad</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.location.locality || 'N/A'}</p>
                    </div>
                    <div class="sm:col-span-2">
                        <label class="block text-xs font-semibold text-gray-500 uppercase tracking-wider">Código Postal</label>
                        <p class="mt-1 text-sm text-gray-900 font-medium">${c.location.postal_zone || 'N/A'}</p>
                    </div>
                </div>
            </section>

            <!-- Auditoría -->
            <div class="border-t border-gray-200 pt-4 flex justify-between text-[10px] text-gray-400 font-mono">
                <span>CREADO: ${new Date(c.created_at).toLocaleString()}</span>
                <span>MODIFICADO: ${new Date(c.modified_at).toLocaleString()}</span>
            </div>
        `;

        document.getElementById('detailContent').innerHTML = content;
    }
}

// ============================================
// INICIALIZACIÓN
// ============================================

/**
 * Función de inicialización expuesta globalmente
 */
window.initCustomerDetail = async function () {
    if (!window.PAGE_CONFIG?.customerId) {
        console.error('Customer ID not provided');
        return;
    }

    const detailManager = new CustomerDetailManager(window.PAGE_CONFIG.customerId);
    await detailManager.init();

    if (window.APP_CONFIG?.debug) {
        console.log('✅ Customer detail module initialized');
    }
};
